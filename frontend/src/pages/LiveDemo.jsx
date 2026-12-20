import { useState, useRef, useEffect } from "react";
import { useAuth } from "../auth";
import { wsUrl, getToken } from "../api";

export default function LiveDemo() {
  const { user } = useAuth();
  const [status, setStatus] = useState("idle");
  const [transcript, setTranscript] = useState([]);
  const [callId, setCallId] = useState(null);
  const [recording, setRecording] = useState(false);
  const [error, setError] = useState("");
  const wsRef = useRef(null);
  const mediaRef = useRef(null);
  const recorderRef = useRef(null);
  const chunksRef = useRef([]);
  const audioCtxRef = useRef(null);

  const addLine = (role, text) => setTranscript((t) => [...t, { role, text }]);

  const connect = () => {
    if (wsRef.current) return wsRef.current;
    const token = getToken();
    const url = `${wsUrl}/api/voice/ws?token=${encodeURIComponent(token || "")}`;
    const ws = new WebSocket(url);
    ws.binaryType = "arraybuffer";
    ws.onopen = () => setStatus("connected");
    ws.onmessage = (ev) => {
      if (typeof ev.data === "string") {
        const d = JSON.parse(ev.data);
        if (d.type === "call_created") setCallId(d.call_id);
        else if (d.type === "transcript") addLine(d.role, d.text);
        else if (d.type === "status") setStatus(d.state);
        else if (d.type === "error") setError(d.message);
      } else {
        // audio
        try {
          if (!audioCtxRef.current) audioCtxRef.current = new (window.AudioContext || window.webkitAudioContext)();
          const ctx = audioCtxRef.current;
          const buf = ev.data;
          ctx.decodeAudioData(buf.slice(0), (audioBuffer) => {
            const src = ctx.createBufferSource();
            src.buffer = audioBuffer;
            src.connect(ctx.destination);
            src.start();
          });
        } catch (e) { console.error(e); }
      }
    };
    ws.onclose = () => setStatus("disconnected");
    ws.onerror = () => setError("WebSocket error");
    wsRef.current = ws;
    return ws;
  };

  const startCall = () => {
    setError("");
    setTranscript([]);
    const ws = connect();
    const sendStart = () => ws.send(JSON.stringify({ type: "start", customer_name: "Demo Caller" }));
    if (ws.readyState === WebSocket.OPEN) sendStart();
    else ws.onopen = () => { setStatus("connected"); sendStart(); };
  };

  const endCall = () => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: "end_call" }));
    }
  };

  const startRecording = async () => {
    if (!user) { setError("Please log in to use the live demo."); return; }
    // ensure websocket + call
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      startCall();
      await new Promise((resolve) => {
        const check = () => {
          if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) resolve();
          else setTimeout(check, 50);
        };
        check();
      });
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRef.current = stream;
      const mr = new MediaRecorder(stream, { mimeType: "audio/webm" });
      chunksRef.current = [];
      mr.ondataavailable = (e) => { if (e.data.size > 0) chunksRef.current.push(e.data); };
      mr.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        const buf = await blob.arrayBuffer();
        if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
          wsRef.current.send(buf);
          wsRef.current.send(JSON.stringify({ type: "end_utterance" }));
        }
        stream.getTracks().forEach((t) => t.stop());
        setRecording(false);
      };
      mr.start();
      recorderRef.current = mr;
      setRecording(true);
      setStatus("recording");
    } catch (e) {
      setError("Microphone permission denied or unavailable.");
    }
  };

  const stopRecording = () => {
    if (recorderRef.current && recorderRef.current.state !== "inactive") {
      recorderRef.current.stop();
    }
    setRecording(false);
  };

  const toggleRecording = () => {
    if (recording) stopRecording();
    else startRecording();
  };

  useEffect(() => {
    return () => {
      if (wsRef.current) wsRef.current.close();
    };
  }, []);

  return (
    <section className="section">
      <div className="container">
        <h1 className="section-title">Live Voice Demo</h1>
        <p className="section-sub">Talk to the AI agent from your browser.</p>
        {!user && <div className="card" style={{marginBottom:16}}>Please <a href="/login">log in</a> to use the live demo.</div>}
        {error && <div className="card" style={{marginBottom:16,color:"var(--coral)"}}>{error}</div>}

        <div className="voice-panel">
          <div style={{marginBottom:16}}>Status: <strong>{status}</strong></div>
          <div className="waveform" style={{justifyContent:"center",display:"flex",marginBottom:20}}>
            <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
          </div>
          <div style={{display:"flex",gap:12,justifyContent:"center",flexWrap:"wrap"}}>
            <button className="btn btn-primary" onClick={startCall}>Start Call</button>
            <button className="btn btn-mint" onClick={toggleRecording}>{recording ? "Stop & Send" : "Start Talking"}</button>
            <button className="btn btn-secondary" onClick={endCall}>End Call</button>
          </div>
          <div className="transcript-box">
            {transcript.map((t,i)=>(
              <div key={i} className={`transcript-line ${t.role}`}>{t.role}: {t.text}</div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}