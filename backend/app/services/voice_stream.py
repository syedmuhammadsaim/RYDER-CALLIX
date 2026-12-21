"""Streaming voice helpers for the realtime voice assistant.

- StreamingSTT: Deepgram live speech-to-text (nova-3) over WebSocket.
- StreamingTTS: Deepgram Flux TTS (speak v2) over WebSocket, streaming linear16 PCM.

Both use the async Deepgram SDK and keep one connection alive per session so
follow-up replies stay low-latency.
"""

import asyncio
import contextlib
import logging
import time

logger = logging.getLogger("ryder.voice")


class StreamingSTT:
    def __init__(self, client, language: str, on_message, on_error=None):
        self.client = client
        self.language = language if language in ("en", "ur", "hi", "multi") else "hi"
        self.on_message = on_message
        self.on_error = on_error
        self._stack = None
        self._conn = None
        self._task = None
        self._keepalive_task = None
        self._send_lock = asyncio.Lock()
        self._last_activity = time.monotonic()
        self._closed = False

    async def start(self):
        # Deepgram live STT (nova-3). 16 kHz mono linear16 PCM from the browser.
        self._stack = contextlib.AsyncExitStack()
        self._conn = await self._stack.enter_async_context(
            self.client.listen.v1.connect(
                model="nova-3",
                language=self.language,
                encoding="linear16",
                sample_rate=16000,
                interim_results=True,
                smart_format=True,
                vad_events=True,
                utterance_end_ms=1000,
                endpointing=300,
            )
        )
        self._last_activity = time.monotonic()
        self._task = asyncio.create_task(self._read_loop())
        self._keepalive_task = asyncio.create_task(self._keepalive_loop())

    async def _read_loop(self):
        try:
            async for message in self._conn:
                try:
                    await self.on_message(message)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    logger.exception("STT message handler failed")
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            logger.warning("Deepgram STT stream ended: %s", exc)
            if self.on_error and not self._closed:
                try:
                    await self.on_error(exc)
                except Exception:
                    logger.exception("STT error handler failed")
        finally:
            self._closed = True

    async def _keepalive_loop(self):
        # Deepgram closes an idle live stream after ~10s. Send KeepAlive when no
        # audio has been forwarded (for example while the AI is speaking or the
        # user has muted the microphone).
        try:
            while not self._closed:
                await asyncio.sleep(4)
                if self._closed or self._conn is None:
                    break
                if time.monotonic() - self._last_activity >= 4:
                    async with self._send_lock:
                        if self._conn is not None and not self._closed:
                            await self._conn.send_keep_alive()
                            self._last_activity = time.monotonic()
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            logger.debug("STT keepalive stopped: %s", exc)

    async def send(self, data: bytes):
        if not data or self._closed or self._conn is None:
            return
        try:
            async with self._send_lock:
                if self._conn is None or self._closed:
                    return
                await self._conn.send_media(data)
                self._last_activity = time.monotonic()
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.warning("STT send failed: %s", exc)

    async def close(self):
        ka = self._keepalive_task
        self._keepalive_task = None
        if ka and not ka.done():
            ka.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await ka
        task = self._task
        self._task = None
        if task and not task.done():
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
        self._closed = True
        conn = self._conn
        self._conn = None
        if conn is not None:
            with contextlib.suppress(Exception):
                await conn.send_close_stream()
        stack = self._stack
        self._stack = None
        if stack is not None:
            with contextlib.suppress(Exception):
                await stack.aclose()


class StreamingTTS:
    def __init__(self, client):
        self.client = client
        self._stack = None
        self._conn = None
        self._model = None
        self._gen = None

    async def _ensure(self, model: str):
        if self._conn is not None and self._model == model:
            return
        await self.close()
        self._stack = contextlib.AsyncExitStack()
        self._conn = await self._stack.enter_async_context(
            self.client.speak.v2.connect(
                model=model,
                encoding="linear16",
                sample_rate=16000,
            )
        )
        self._model = model

    async def stream(self, model: str, text: str):
        """Yield raw linear16 PCM (16 kHz mono) chunks for `text`."""
        if not model.startswith("flux"):
            # Aura-2 voices (natural male and female) come from the REST speak API.
            # Stream the audio as it is generated so replies still start fast.
            # A dropped request is retried once, but only when no audio was sent yet.
            for attempt in (1, 2):
                produced = False
                gen = self.client.speak.v1.audio.generate(
                    text=text,
                    model=model,
                    encoding="linear16",
                    sample_rate=16000,
                    container="none",
                )
                self._gen = gen
                try:
                    async for chunk in gen:
                        if chunk:
                            produced = True
                            yield chunk
                    return
                except asyncio.CancelledError:
                    raise
                except Exception as exc:
                    if produced or attempt == 2:
                        raise
                    logger.warning("TTS request failed, retrying once: %s", exc)
                    await asyncio.sleep(0.3)
                finally:
                    self._gen = None
            return
        await self._ensure(model)
        from deepgram.speak.v2.types import SpeakV2Speak

        await self._conn.send_speak(SpeakV2Speak(type="Speak", text=text))
        await self._conn.send_flush()
        while True:
            message = await self._conn.recv()
            if isinstance(message, bytes):
                yield message
                continue
            msg_type = getattr(message, "type", "")
            if msg_type == "SpeechMetadata":
                break
            if msg_type == "Error":
                raise RuntimeError(str(message)[:300])
            # Connected / SpeechStarted / Flushed / Warning -> keep reading.
            # Audio chunks arrive between Flushed and SpeechMetadata.

    async def _stop_generator(self):
        gen = self._gen
        self._gen = None
        if gen is not None:
            with contextlib.suppress(Exception):
                await gen.aclose()

    async def interrupt(self):
        await self._stop_generator()
        if self._conn is not None:
            with contextlib.suppress(Exception):
                await self._conn.send_interrupt()

    async def close(self):
        await self._stop_generator()
        conn = self._conn
        self._conn = None
        self._model = None
        if conn is not None:
            with contextlib.suppress(Exception):
                await conn.send_close()
        stack = self._stack
        self._stack = None
        if stack is not None:
            with contextlib.suppress(Exception):
                await stack.aclose()
