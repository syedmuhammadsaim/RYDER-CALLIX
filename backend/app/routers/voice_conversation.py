"""Realtime continuous voice conversation over WebSocket.

Protocol (client -> server):
  JSON {"type":"start","voice":"female|male","language":"auto|en|ur","history":[...]}
  binary: raw linear16 PCM, 16 kHz mono, little-endian
  JSON {"type":"text","text":"..."}          text chat input
  JSON {"type":"interrupt"}                  barge-in: stop AI speech now
  JSON {"type":"end_call"}                   end the conversation

Server -> client:
  JSON {"type":"ready"}
  JSON {"type":"session_started","stt_language":"...","call_id":...}
  JSON {"type":"status","state":"processing|speaking|listening|ended"}
  JSON {"type":"transcript","role":"user|assistant","text":"...","final":true|false}
  JSON {"type":"interrupt"}                  stop local audio playback
  JSON {"type":"error","message":"..."}
  binary: raw linear16 PCM, 16 kHz mono, little-endian (AI voice)
"""

import asyncio
import contextlib
import json
import logging
import time
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from app.database import SessionLocal
from app.models import User, AIConfig, Call, Transcript
from app.routers.business import get_or_create_business
from app.routers.voice import get_user_from_token
from app.services.voice_service import (
    get_async_deepgram_client,
    to_roman_text,
    has_non_latin,
    tts_model_for,
    tts_model_for_text,
    voice_model_for,
    normalize_voice,
    VOICE_CHOICES,
    stt_language_for,
    normalize_gender,
    greeting_for,
    build_assistant_prompt,
    gemini_voice_reply,
)
from app.services.voice_stream import StreamingSTT, StreamingTTS

try:
    from deepgram.listen.v1.types import ListenV1Results, ListenV1UtteranceEnd
except Exception:  # pragma: no cover - only when deepgram SDK is missing
    ListenV1Results = ()
    ListenV1UtteranceEnd = ()

logger = logging.getLogger("ryder.voice")

router = APIRouter()


class VoiceConversationSession:
    def __init__(self, websocket: WebSocket, db, user: User | None):
        self.ws = websocket
        self.db = db
        self.user = user
        self.gender = "female"
        self.voice_id = "female"
        self.language_mode = "auto"
        self.call = None
        self.business = None
        self.history: list[dict] = []
        self.pending_text = ""
        self.ai_speaking = False
        self.reply_task: asyncio.Task | None = None
        self.stt: StreamingSTT | None = None
        self.tts: StreamingTTS | None = None
        self.dg = None
        self.ended = False
        self.connected = True
        self.started = False
        self.ignore_stt_until = 0.0
        self._send_lock = asyncio.Lock()
        self.last_user_text = ""
        self.last_reply_end = 0.0

    # ------------------------------------------------------------------ send
    async def send_json(self, payload: dict):
        if not self.connected:
            return
        try:
            async with self._send_lock:
                await self.ws.send_json(payload)
        except Exception:
            self.connected = False

    async def send_bytes(self, data: bytes):
        if not self.connected or not data:
            return
        try:
            async with self._send_lock:
                await self.ws.send_bytes(data)
        except Exception:
            self.connected = False

    # ------------------------------------------------------------------ lifecycle
    async def run(self):
        await self.send_json({"type": "ready"})
        try:
            while not self.ended:
                msg = await self.ws.receive()
                if msg.get("type") == "websocket.disconnect":
                    break
                if msg.get("bytes") is not None:
                    if self.stt is not None:
                        await self.stt.send(msg["bytes"])
                    continue
                raw = msg.get("text")
                if raw is None:
                    continue
                try:
                    data = json.loads(raw)
                except Exception:
                    continue
                mtype = data.get("type")
                if mtype == "start":
                    await self.handle_start(data)
                elif mtype == "text":
                    await self.handle_text(data)
                elif mtype == "interrupt":
                    await self.interrupt_ai()
                elif mtype == "ping":
                    await self.send_json({"type": "pong"})
                elif mtype == "end_call":
                    self.ended = True
                    await self.send_json({"type": "status", "state": "ended"})
                    break
        except WebSocketDisconnect:
            pass
        except Exception as exc:
            logger.exception("Voice conversation error")
            await self.send_json({"type": "error", "message": str(exc)[:300]})
        finally:
            await self.cleanup()

    async def handle_start(self, data: dict):
        if self.started:
            return
        self.started = True
        self.voice_id = normalize_voice(data.get("voice") or self.voice_id)
        self.gender = VOICE_CHOICES[self.voice_id]["gender"]
        self.language_mode = str(data.get("language") or "auto").lower()

        history = data.get("history")
        if isinstance(history, list):
            for item in history[-20:]:
                role = item.get("role") if isinstance(item, dict) else None
                text = str(item.get("text") or "").strip() if isinstance(item, dict) else ""
                if role in ("user", "assistant") and text:
                    self.history.append({"role": role, "text": text[:2000]})

        # Optional persistence for signed-in users (kept from existing data model).
        if self.user is not None:
            try:
                self.business = get_or_create_business(self.db, self.user)
                cfg = (
                    self.db.query(AIConfig)
                    .filter(AIConfig.business_id == self.business.id)
                    .first()
                )
                if cfg is None:
                    cfg = AIConfig(business_id=self.business.id)
                    self.db.add(cfg)
                    self.db.commit()
                    self.db.refresh(cfg)
                self.call = Call(
                    business_id=self.business.id,
                    customer_name=(self.user.full_name or "Voice User"),
                    status="in_progress",
                )
                self.db.add(self.call)
                self.db.commit()
                self.db.refresh(self.call)
            except Exception:
                self.db.rollback()
                logger.exception("Could not create call record")

        self.dg = get_async_deepgram_client()
        stt_language = stt_language_for(self.language_mode)
        if self.dg is None:
            await self.send_json(
                {
                    "type": "error",
                    "message": "Voice service is not configured (DEEPGRAM_API_KEY missing).",
                }
            )
        else:
            self.stt = StreamingSTT(
                self.dg, stt_language, self.on_stt_message, self.on_stt_error
            )
            try:
                await self.stt.start()
            except Exception as exc:
                self.stt = None
                logger.warning("Could not start Deepgram STT: %s", exc)
                await self.send_json(
                    {
                        "type": "error",
                        "message": "Speech recognition is unavailable right now. You can still type.",
                    }
                )
            self.tts = StreamingTTS(self.dg)

        await self.send_json(
            {
                "type": "session_started",
                "stt_language": stt_language,
                "call_id": self.call.id if self.call else None,
                "voice": self.voice_id,
                "language_mode": self.language_mode,
            }
        )
        if bool(data.get("skip_greeting")) or bool(self.history):
            await self.send_json({"type": "status", "state": "listening"})
        else:
            await self.start_greeting()

    async def handle_text(self, data: dict):
        text = str(data.get("text") or "").strip()
        if not text:
            return
        if self.reply_task and not self.reply_task.done():
            await self.interrupt_ai()
        await self.trigger_reply(text)

    # ------------------------------------------------------------------ STT events
    async def on_stt_error(self, exc: Exception):
        await self.send_json(
            {"type": "error", "message": "Speech recognition stream ended. Reconnecting is recommended."}
        )

    async def on_stt_message(self, message):
        if self.ended or self.connected is False:
            return
        # Ignore everything the microphone hears while the AI is talking. This
        # prevents the AI's own voice from being treated as user input. Also
        # ignore a short window right after a barge-in so buffered echo from the
        # speaker does not become a fake user utterance.
        if self.ai_speaking or time.monotonic() < self.ignore_stt_until:
            return
        if isinstance(message, ListenV1Results):
            try:
                alt = message.channel.alternatives[0]
                text = (alt.transcript or "").strip()
            except Exception:
                text = ""
            if not text:
                return
            is_final = bool(getattr(message, "is_final", False))
            if not is_final:
                # Unfinished text stays on screen for a moment, so never show a
                # foreign script there. The final turn is converted to Roman.
                if has_non_latin(text):
                    return
                shown = f"{self.pending_text} {text}".strip() if self.pending_text else text
                await self.send_json(
                    {"type": "transcript", "role": "user", "text": shown, "final": False}
                )
                return
            # Deepgram can emit several final segments for one utterance.
            # Accumulate them and only commit the user turn when the utterance ends.
            self.pending_text = f"{self.pending_text} {text}".strip()
            if getattr(message, "speech_final", False):
                utterance = self.pending_text
                self.pending_text = ""
                if utterance:
                    # Speech to text can return Hindi or Urdu script for Roman
                    # speech. Keep every user turn in Roman letters.
                    utterance = await asyncio.to_thread(to_roman_text, utterance)
                    await self.send_json(
                        {"type": "transcript", "role": "user", "text": utterance, "final": True}
                    )
                    await self.trigger_reply(utterance)
            elif not has_non_latin(self.pending_text):
                await self.send_json(
                    {"type": "transcript", "role": "user", "text": self.pending_text, "final": False}
                )
        elif isinstance(message, ListenV1UtteranceEnd):
            if self.pending_text:
                utterance = self.pending_text
                self.pending_text = ""
                utterance = await asyncio.to_thread(to_roman_text, utterance)
                await self.send_json(
                    {"type": "transcript", "role": "user", "text": utterance, "final": True}
                )
                await self.trigger_reply(utterance)

    # ------------------------------------------------------------------ replies
    async def trigger_reply(self, text: str):
        text = (text or "").strip()
        if not text or self.ended:
            return
        # A speaker tail can arrive as the same sentence right after an answer.
        # Ignore that echo so the AI does not answer twice.
        now = time.monotonic()
        if text.lower() == self.last_user_text and now - self.last_reply_end < 3.0:
            return
        if self.reply_task and not self.reply_task.done():
            await self.interrupt_ai()
        self.reply_task = asyncio.create_task(self.respond(text))

    async def interrupt_ai(self):
        """Stop the current AI reply immediately (barge-in)."""
        task = self.reply_task
        self.reply_task = None
        if task and not task.done():
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await task
        if self.tts is not None:
            with contextlib.suppress(Exception):
                await self.tts.interrupt()
            with contextlib.suppress(Exception):
                await self.tts.close()
        self.ai_speaking = False
        self.pending_text = ""
        self.ignore_stt_until = time.monotonic() + 0.35
        await self.send_json({"type": "interrupt"})
        await self.send_json({"type": "status", "state": "listening"})

    async def respond(self, user_text: str):
        try:
            await self._respond(user_text)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Voice reply failed")
            self.ai_speaking = False
            await self.send_json({"type": "error", "message": "Something went wrong while replying. Please try again."})
            if not self.ended and self.connected:
                await self.send_json({"type": "status", "state": "listening"})

    async def _respond(self, user_text: str):
        self.last_user_text = user_text.strip().lower()
        await self.send_json({"type": "status", "state": "processing"})
        self.history.append({"role": "user", "text": user_text})
        self.persist_transcript("user", user_text)

        prompt = build_assistant_prompt(
            user_name=self.user.full_name if self.user else None,
            language_mode=self.language_mode,
        )
        history_before = self.history[:-1]
        try:
            result = await asyncio.to_thread(
                gemini_voice_reply,
                prompt,
                history_before,
                user_text,
                self.language_mode,
            )
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.exception("Gemini reply failed")
            result = {
                "lang": "en",
                "reply": "Sorry, I had trouble answering. Please try again.",
                "tts": "Sorry, I had trouble answering. Please try again.",
            }
            await self.send_json({"type": "error", "message": str(exc)[:200]})

        reply = str(result.get("reply") or "").strip()
        tts_text = str(result.get("tts") or reply).strip()
        raw_lang = str(result.get("lang") or "").lower()
        if raw_lang in ("en", "ur"):
            lang = raw_lang
        else:
            lang = "ur" if any("\u0600" <= ch <= "\u06ff" for ch in (tts_text + reply)) else "en"
        if not reply:
            reply = "Sorry, I didn't catch that. Could you say it again?"
            tts_text = reply
            lang = "en"

        # Safety net: the model must answer in Roman letters only.
        if has_non_latin(reply) or has_non_latin(tts_text):
            reply = await asyncio.to_thread(to_roman_text, reply)
            tts_text = await asyncio.to_thread(to_roman_text, tts_text)
            lang = "ur" if str(result.get("lang") or "").lower() == "ur" else lang

        self.history.append({"role": "assistant", "text": reply})
        self.persist_transcript("assistant", reply)
        await self.send_json(
            {"type": "transcript", "role": "assistant", "text": reply, "final": True}
        )
        await self.send_json({"type": "status", "state": "speaking"})

        if self.tts is None or not tts_text:
            self.last_reply_end = time.monotonic()
            await self.send_json({"type": "status", "state": "listening"})
            return

        model = voice_model_for(self.voice_id, tts_text, lang)
        self.ai_speaking = True
        try:
            async for chunk in self.tts.stream(model, tts_text):
                await self.send_bytes(chunk)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.warning("TTS streaming error: %s", exc)
            await self.send_json({"type": "error", "message": "Voice output failed. Please try again."})
        finally:
            self.ai_speaking = False
            # Ignore the short echo tail of the speaker right after the answer.
            self.ignore_stt_until = time.monotonic() + 0.4
            self.last_reply_end = time.monotonic()
            self.pending_text = ""

        if not self.ended and self.connected:
            await self.send_json({"type": "status", "state": "listening"})

    async def start_greeting(self):
        greeting = greeting_for(self.gender, self.language_mode)
        display = greeting["display"]
        tts_text = greeting["tts"]
        lang = greeting["lang"]

        self.history.append({"role": "assistant", "text": display})
        self.persist_transcript("assistant", display)
        await self.send_json(
            {"type": "transcript", "role": "assistant", "text": display, "final": True}
        )
        if self.tts is None:
            await self.send_json({"type": "status", "state": "listening"})
            return
        await self.send_json({"type": "status", "state": "speaking"})
        self.ai_speaking = True
        self.reply_task = asyncio.create_task(self._speak_greeting(tts_text, lang))

    async def _speak_greeting(self, tts_text: str, lang: str):
        model = voice_model_for(self.voice_id, tts_text, lang)
        try:
            async for chunk in self.tts.stream(model, tts_text):
                await self.send_bytes(chunk)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.warning("TTS greeting error: %s", exc)
            await self.send_json({"type": "error", "message": "Voice output failed. Please try again."})
        finally:
            self.ai_speaking = False
            self.ignore_stt_until = time.monotonic() + 0.4
            self.pending_text = ""
        if not self.ended and self.connected:
            await self.send_json({"type": "status", "state": "listening"})

    # ------------------------------------------------------------------ persistence
    def persist_transcript(self, role: str, text: str):
        if self.call is None:
            return
        try:
            self.db.add(Transcript(call_id=self.call.id, role=role, text=text))
            self.db.commit()
        except Exception:
            self.db.rollback()

    def finalize_call(self):
        call = self.call
        self.call = None
        if call is None:
            return
        try:
            if call.status == "in_progress":
                call.status = "completed"
            call.ended_at = datetime.utcnow()
            if call.started_at:
                call.duration_seconds = max(
                    0.0, (call.ended_at - call.started_at).total_seconds()
                )
            call.summary = " | ".join(h["text"][:80] for h in self.history[-4:])
            self.db.commit()
        except Exception:
            self.db.rollback()

    async def cleanup(self):
        self.ended = True
        self.connected = False
        task = self.reply_task
        self.reply_task = None
        if task and not task.done():
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await task
        if self.tts is not None:
            with contextlib.suppress(Exception):
                await self.tts.close()
            self.tts = None
        if self.stt is not None:
            with contextlib.suppress(Exception):
                await self.stt.close()
            self.stt = None
        self.finalize_call()
        with contextlib.suppress(Exception):
            self.db.close()


@router.websocket("/conversation")
async def voice_conversation(websocket: WebSocket, token: str = Query(default="")):
    await websocket.accept()
    db = SessionLocal()
    user = get_user_from_token(token, db) if token else None
    session = VoiceConversationSession(websocket, db, user)
    await session.run()
