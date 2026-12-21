import { useState, useRef, useEffect } from "react";
import { wsUrl, getToken } from "../api";
import Logo from "../components/Logo";

const VAD_STEP_MS = 32; // worklet posts 512 samples at 16 kHz (~32 ms)
const BARGE_RMS = 0.025; // voice level that counts as the person talking over the AI
const BARGE_HOLD_MS = 160; // short speech burst needed to interrupt the AI
const DROP_AUDIO_MS = 400; // ignore AI audio that is already in flight after a stop

// Voices the backend can speak with.
const VOICES = [
  { id: "female", name: "Thalia", kind: "Woman" },
  { id: "female2", name: "Helena", kind: "Woman" },
  { id: "male", name: "Arcas", kind: "Man" },
  { id: "male2", name: "Orion", kind: "Man" },
];

function statusLabel(phase, muted, connected, active) {
  if (phase === "connecting") return active && connected === false ? "Reconnecting…" : "Connecting…";
  if (phase === "listening") return muted ? "Muted — unmute to speak" : "Listening…";
  if (phase === "processing") return "Thinking…";
  if (phase === "speaking") return "Speaking…";
  if (phase === "error") return "Something went wrong";
  return "Ready to talk";
}

export default function LiveDemo() {
  const [phase, setPhaseState] = useState("idle");
  const [active, setActive] = useState(false);
  const [connected, setConnected] = useState(false);
  const [muted, setMuted] = useState(false);
  const [voice, setVoiceState] = useState("female");
  const [messages, setMessages] = useState([]);
  const [interim, setInterim] = useState("");
  const [error, setError] = useState("");

  // Refs keep long-lived async callbacks (WebSocket / worklet) up to date.
  const wsRef = useRef(null);
  const audioCtxRef = useRef(null);
  const mediaStreamRef = useRef(null);
  const sourceNodeRef = useRef(null);
  const workletNodeRef = useRef(null);
  const sinkRef = useRef(null);
  const activeRef = useRef(false);
  const endingRef = useRef(false);
  const phaseRef = useRef("idle");
  const mutedRef = useRef(false);
  const voiceRef = useRef("female");
  const messagesRef = useRef([]);
  const interimRef = useRef("");
  const speakingRef = useRef(false);
  const serverSpeakingRef = useRef(false);
  const nextPlayTimeRef = useRef(0);
  const activeSourcesRef = useRef(new Set());
  const reconnectAttemptsRef = useRef(0);
  const reconnectTimerRef = useRef(null);
  const captureStartedRef = useRef(false);
  const vadSpeechMsRef = useRef(0);
  const bargeLockRef = useRef(false);
  const dropAudioUntilRef = useRef(0);
  const dropAiAudioRef = useRef(false);
  const idRef = useRef(0);
  const transcriptEndRef = useRef(null);

  useEffect(() => {
    transcriptEndRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }, [messages, interim]);

  // ----- small helpers -----------------------------------------------------
  const setPhase = (next) => {
    phaseRef.current = next;
    setPhaseState(next);
  };

  const addMessage = (role, text) => {
    const msg = { id: ++idRef.current, role, text };
    messagesRef.current = [...messagesRef.current, msg];
    setMessages(messagesRef.current);
  };

  // ----- audio -------------------------------------------------------------
  const ensureAudioContext = () => {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    if (!audioCtxRef.current) audioCtxRef.current = new Ctx();
    if (audioCtxRef.current.state === "suspended") {
      audioCtxRef.current.resume().catch(() => {});
    }
    return audioCtxRef.current;
  };

  // Stop the AI answer now, keep listening, and answer the new question.
  const stopSpeaking = () => {
    stopPlayback();
    serverSpeakingRef.current = false;
    dropAiAudioRef.current = true;
    dropAudioUntilRef.current = performance.now() + DROP_AUDIO_MS;
    const ws = wsRef.current;
    if (ws && ws.readyState === WebSocket.OPEN) {
      try { ws.send(JSON.stringify({ type: "interrupt" })); } catch { /* ignore */ }
    }
    if (activeRef.current) setPhase("listening");
  };

  const stopPlayback = () => {
    const sources = activeSourcesRef.current;
    for (const src of sources) {
      try { src.stop(); } catch { /* already stopped */ }
    }
    sources.clear();
    nextPlayTimeRef.current = 0;
    speakingRef.current = false;
  };

  const cleanupAudio = () => {
    try { workletNodeRef.current?.port?.close?.(); } catch { /* ignore */ }
    try { workletNodeRef.current?.disconnect(); } catch { /* ignore */ }
    workletNodeRef.current = null;
    try { sourceNodeRef.current?.disconnect(); } catch { /* ignore */ }
    sourceNodeRef.current = null;
    try { sinkRef.current?.disconnect(); } catch { /* ignore */ }
    sinkRef.current = null;
    stopPlayback();
    const ctx = audioCtxRef.current;
    audioCtxRef.current = null;
    if (ctx) { try { ctx.close(); } catch { /* ignore */ } }
    captureStartedRef.current = false;
  };

  const playChunk = (buffer) => {
    const ctx = audioCtxRef.current;
    if (!ctx || !buffer || !buffer.byteLength) return;
    // Audio from an answer that was already stopped must not play.
    if (dropAiAudioRef.current || performance.now() < dropAudioUntilRef.current) return;
    try {
      const pcm = new Int16Array(buffer);
      if (!pcm.length) return;
      const audioBuffer = ctx.createBuffer(1, pcm.length, 16000);
      const data = audioBuffer.getChannelData(0);
      for (let i = 0; i < pcm.length; i++) data[i] = pcm[i] / 32768;
      const src = ctx.createBufferSource();
      src.buffer = audioBuffer;
      src.connect(ctx.destination);
      const now = ctx.currentTime;
      let startAt = nextPlayTimeRef.current;
      if (!startAt || startAt < now + 0.06) startAt = now + 0.06;
      src.start(startAt);
      nextPlayTimeRef.current = startAt + audioBuffer.duration;
      activeSourcesRef.current.add(src);
      speakingRef.current = true;
      if (activeRef.current && phaseRef.current !== "speaking") setPhase("speaking");
      src.onended = () => {
        activeSourcesRef.current.delete(src);
        if (activeSourcesRef.current.size === 0 && !serverSpeakingRef.current) {
          speakingRef.current = false;
          if (activeRef.current && phaseRef.current === "speaking") setPhase("listening");
        }
      };
    } catch (e) {
      console.warn("Audio playback error", e);
    }
  };

  const startCapture = async () => {
    if (captureStartedRef.current) return;
    const stream = mediaStreamRef.current;
    if (!stream) return;
    if (!window.isSecureContext) throw new Error("Microphone needs HTTPS or localhost.");
    const ctx = audioCtxRef.current || ensureAudioContext();
    if (!ctx) throw new Error("Web Audio is not supported in this browser.");
    if (ctx.state === "suspended") await ctx.resume().catch(() => {});
    if (!ctx.audioWorklet) throw new Error("AudioWorklet is not supported in this browser.");
    await ctx.audioWorklet.addModule("/audio-worklet.js");
    const source = ctx.createMediaStreamSource(stream);
    const worklet = new AudioWorkletNode(ctx, "pcm-capture-processor", {
      processorOptions: { targetSampleRate: 16000 },
    });
    const sink = ctx.createGain();
    sink.gain.value = 0;
    sink.connect(ctx.destination);
    source.connect(worklet);
    worklet.connect(sink);
    sourceNodeRef.current = source;
    workletNodeRef.current = worklet;
    sinkRef.current = sink;
    captureStartedRef.current = true;

    worklet.port.onmessage = (ev) => {
      const payload = ev.data;
      if (!payload || payload.type !== "pcm") return;
      const { pcm, rms } = payload;
      const ws = wsRef.current;
      // While the AI speaks, keep the microphone off the server. The speaker
      // audio would come back through the mic and start a second answer.
      const aiTalking = speakingRef.current || serverSpeakingRef.current;
      if (!mutedRef.current && !aiTalking && ws && ws.readyState === WebSocket.OPEN) {
        try { ws.send(pcm); } catch { /* ignore */ }
      }
      // Local barge-in: user starts speaking while the AI is talking.
      if (speakingRef.current || serverSpeakingRef.current) {
        if (rms > BARGE_RMS) {
          vadSpeechMsRef.current += VAD_STEP_MS;
        } else {
          vadSpeechMsRef.current = Math.max(0, vadSpeechMsRef.current - VAD_STEP_MS / 2);
        }
        if (vadSpeechMsRef.current >= BARGE_HOLD_MS && !bargeLockRef.current) {
          bargeLockRef.current = true;
          vadSpeechMsRef.current = 0;
          stopSpeaking();
          window.setTimeout(() => { bargeLockRef.current = false; }, 600);
        }
      } else {
        vadSpeechMsRef.current = 0;
      }
    };
  };

  // ----- session lifecycle -------------------------------------------------
  const stopStream = () => {
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach((t) => t.stop());
      mediaStreamRef.current = null;
    }
  };

  const endSession = (sendEnd = true) => {
    endingRef.current = true;
    activeRef.current = false;
    if (reconnectTimerRef.current) {
      window.clearTimeout(reconnectTimerRef.current);
      reconnectTimerRef.current = null;
    }
    const ws = wsRef.current;
    wsRef.current = null;
    if (ws) {
      try {
        if (sendEnd && ws.readyState === WebSocket.OPEN) {
          ws.send(JSON.stringify({ type: "end_call" }));
        }
      } catch { /* ignore */ }
      try { ws.close(); } catch { /* ignore */ }
    }
    cleanupAudio();
    stopStream();
    serverSpeakingRef.current = false;
    mutedRef.current = false;
    setMuted(false);
    setConnected(false);
    setInterim("");
    interimRef.current = "";
    setActive(false);
    setPhase("idle");
  };

  const handleServerMessage = (raw) => {
    let data;
    try { data = JSON.parse(raw); } catch { return; }
    if (data.type === "session_started") {
      setConnected(true);
      reconnectAttemptsRef.current = 0;
      setError("");
      if (mediaStreamRef.current && !captureStartedRef.current) {
        startCapture().catch((e) => {
          endSession(false);
          setError(`Microphone setup failed: ${e?.message || e}. Please try again.`);
        });
      }
      return;
    }
    if (data.type === "status") {
      const st = data.state;
      if (st === "processing") {
        serverSpeakingRef.current = false;
        speakingRef.current = false;
        dropAiAudioRef.current = false; // a new answer starts here
        setPhase("processing");
      } else if (st === "speaking") {
        serverSpeakingRef.current = true;
        speakingRef.current = true;
        dropAiAudioRef.current = false;
        setPhase("speaking");
      } else if (st === "listening") {
        serverSpeakingRef.current = false;
        if (activeSourcesRef.current.size === 0) {
          speakingRef.current = false;
          if (activeRef.current) setPhase("listening");
        }
      } else if (st === "ended") {
        endSession(false);
      }
      return;
    }
    if (data.type === "transcript") {
      const role = data.role;
      const text = data.text || "";
      if (role === "user") {
        if (data.final) {
          interimRef.current = "";
          setInterim("");
          if (text) addMessage("user", text);
        } else {
          interimRef.current = text;
          setInterim(text);
        }
      } else if (role === "assistant" && text) {
        interimRef.current = "";
        setInterim("");
        addMessage("assistant", text);
      }
      return;
    }
    if (data.type === "interrupt") {
      stopPlayback();
      serverSpeakingRef.current = false;
      dropAiAudioRef.current = true;
      dropAudioUntilRef.current = performance.now() + DROP_AUDIO_MS;
      if (activeRef.current) setPhase("listening");
      return;
    }
    if (data.type === "error") {
      setError(data.message || "Voice service error");
    }
  };

  const connectSocket = () => {
    if (reconnectTimerRef.current) {
      window.clearTimeout(reconnectTimerRef.current);
      reconnectTimerRef.current = null;
    }
    const token = getToken() || "";
    const url = `${wsUrl}/api/voice/conversation?token=${encodeURIComponent(token)}`;
    let ws;
    try {
      ws = new WebSocket(url);
    } catch (e) {
      setError("Could not connect to the voice service.");
      endSession(false);
      return;
    }
    ws.binaryType = "arraybuffer";
    wsRef.current = ws;

    ws.onopen = () => {
      if (wsRef.current !== ws) return;
      setConnected(true);
      const history = messagesRef.current.slice(-20).map((m) => ({ role: m.role, text: m.text }));
      try {
        ws.send(JSON.stringify({
          type: "start",
          voice: voiceRef.current,
          language: "auto",
          history,
          skip_greeting: history.length > 0,
        }));
      } catch { /* ignore */ }
    };

    ws.onmessage = (ev) => {
      if (wsRef.current !== ws) return;
      if (typeof ev.data === "string") {
        handleServerMessage(ev.data);
      } else {
        playChunk(ev.data);
      }
    };

    ws.onerror = () => {
      if (wsRef.current === ws) setConnected(false);
    };

    ws.onclose = () => {
      if (wsRef.current === ws) wsRef.current = null;
      if (endingRef.current || !activeRef.current) return;
      setConnected(false);
      if (reconnectAttemptsRef.current < 3) {
        reconnectAttemptsRef.current += 1;
        setPhase("connecting");
        setError("Connection lost. Reconnecting…");
        reconnectTimerRef.current = window.setTimeout(() => {
          reconnectTimerRef.current = null;
          if (activeRef.current && !endingRef.current) connectSocket();
        }, 700 * reconnectAttemptsRef.current);
      } else {
        setError("Connection lost. Tap Start Conversation to try again.");
        endSession(false);
      }
    };
  };

  const beginSession = async () => {
    if (activeRef.current) return;
    ensureAudioContext(); // create/resume inside the user gesture (needed on iOS)
    setError("");
    setInterim("");
    interimRef.current = "";
    messagesRef.current = [];
    setMessages([]);
    idRef.current = 0;
    vadSpeechMsRef.current = 0;
    bargeLockRef.current = false;
    nextPlayTimeRef.current = 0;
    serverSpeakingRef.current = false;
    speakingRef.current = false;
    endingRef.current = false;
    activeRef.current = true;
    reconnectAttemptsRef.current = 0;
    setActive(true);
    setPhase("connecting");

    try {
      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error("Microphone is not supported in this browser");
      }
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
          channelCount: 1,
        },
      });
      mediaStreamRef.current = stream;
    } catch (e) {
      activeRef.current = false;
      setActive(false);
      setPhase("idle");
      setError("Microphone permission was denied or is unavailable. Allow microphone access and try again.");
      cleanupAudio();
      return;
    }
    if (!activeRef.current) return;
    connectSocket();
  };

  const chooseVoice = (id) => {
    if (activeRef.current) return;
    voiceRef.current = id;
    setVoiceState(id);
  };

  const toggleMute = () => {
    const next = !mutedRef.current;
    mutedRef.current = next;
    setMuted(next);
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getAudioTracks().forEach((t) => { t.enabled = !next; });
    }
  };

  // Clean up everything if the page unmounts or refreshes.
  useEffect(() => {
    return () => {
      endingRef.current = true;
      activeRef.current = false;
      if (reconnectTimerRef.current) window.clearTimeout(reconnectTimerRef.current);
      const ws = wsRef.current;
      wsRef.current = null;
      if (ws) {
        try {
          if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ type: "end_call" }));
        } catch { /* ignore */ }
        try { ws.close(); } catch { /* ignore */ }
      }
      cleanupAudio();
      stopStream();
      // eslint-disable-next-line react-hooks/exhaustive-deps
    };
  }, []);

  const statusText = statusLabel(phase, muted, connected, active);
  const currentVoice = VOICES.find((v) => v.id === voice) || VOICES[0];
  const orbClass = [
    "voice-orb",
    `phase-${phase}`,
    muted && active ? "muted" : "",
    active ? "active" : "",
  ].filter(Boolean).join(" ");
  const connLabel = connected ? "Connected" : active ? "Connecting" : "Offline";

  return (
    <div className="voice-page">
      <main className="container voice-main">
        <div className="card voice-card">
          <h1 className="voice-title">
            <Logo size={34} />
            <span>RYDER-CALLIX</span>
          </h1>

          <div className="voice-toprow">
            <span className="voice-badges">
              <span className={`voice-conn ${connected ? "on" : ""}`}>
                <i /> {connLabel}
              </span>
              {active && (
                <span className={`voice-mic ${muted ? "off" : "on"}`}>
                  <i /> {muted ? "Mic muted" : "Mic on"}
                </span>
              )}
            </span>
            <span className="voice-mode-chip">
              English answers · {currentVoice.name} ({currentVoice.kind})
            </span>
          </div>

          <div className={orbClass} aria-hidden="true">
            <span className="orb-ring r1" />
            <span className="orb-ring r2" />
            <span className="orb-ring r3" />
            <div className="orb-core">
              <div className="orb-bars">
                <span /><span /><span /><span /><span />
              </div>
            </div>
          </div>

          <div className="voice-state" role="status" aria-live="polite">{statusText}</div>

          <div className="voice-picker">
            <label className="voice-picker-label" htmlFor="voice-select">Voice</label>
            <select
              id="voice-select"
              className="voice-select"
              value={voice}
              disabled={active}
              onChange={(e) => chooseVoice(e.target.value)}
            >
              {VOICES.map((v) => (
                <option key={v.id} value={v.id}>
                  {v.name} — {v.kind}
                </option>
              ))}
            </select>
          </div>

          <div className="voice-controls">
            {!active ? (
              <button className="btn btn-primary voice-start" type="button" onClick={beginSession}>
                Start Conversation
              </button>
            ) : (
              <>
                {(phase === "speaking" || phase === "processing") && (
                  <button className="btn btn-secondary" type="button" onClick={stopSpeaking}>
                    Stop and listen
                  </button>
                )}
                <button
                  className={`btn ${muted ? "btn-mint" : "btn-secondary"}`}
                  type="button"
                  onClick={toggleMute}
                  aria-pressed={muted}
                >
                  {muted ? "Unmute" : "Mute"}
                </button>
                <button className="btn btn-danger" type="button" onClick={() => endSession(true)}>
                  End Conversation
                </button>
              </>
            )}
          </div>

          {error && <div className="voice-error" role="alert">{error}</div>}

          <div className="voice-transcript" aria-live="polite">
            {messages.length === 0 && !interim && (
              <div className="voice-empty">
                {active ? "Start speaking — your words will appear here." : "Press Start Conversation and talk to RYDER-CALLIX."}
              </div>
            )}
            {messages.map((m) => (
              <div key={m.id} className={`voice-bubble ${m.role}`}>
                <span className="voice-who">{m.role === "assistant" ? "RYDER" : "You"}</span>
                <span>{m.text}</span>
              </div>
            ))}
            {interim && (
              <div className="voice-bubble user interim">
                <span className="voice-who">You</span>
                <span>{interim}…</span>
              </div>
            )}
            <div ref={transcriptEndRef} />
          </div>
        </div>
      </main>
    </div>
  );
}
