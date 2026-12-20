import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db, SessionLocal
from app.auth import get_current_user
from jose import jwt
from app.config import settings
from app.models import User, Business, AIConfig, FAQ, Call, Transcript
from app.routers.business import get_or_create_business
from app.services.voice_service import transcribe_audio, synthesize_speech, gemini_reply, build_system_prompt
from datetime import datetime

router = APIRouter()

def get_user_from_token(token: str, db: Session):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            return None
        return db.query(User).filter(User.id == int(user_id)).first()
    except Exception:
        return None

@router.websocket("/ws")
async def voice_ws(websocket: WebSocket, token: str = Query(default="")):
    await websocket.accept()
    db = SessionLocal()
    try:
        user = get_user_from_token(token, db)
        if not user:
            await websocket.send_json({"type": "error", "message": "Unauthorized"})
            await websocket.close()
            return
        business = get_or_create_business(db, user)
        cfg = db.query(AIConfig).filter(AIConfig.business_id == business.id).first()
        if not cfg:
            cfg = AIConfig(business_id=business.id)
            db.add(cfg)
            db.commit()
            db.refresh(cfg)
        faqs = db.query(FAQ).filter(FAQ.business_id == business.id).all()
        system_prompt = build_system_prompt(business, cfg, faqs)

        call = None
        history = []
        audio_buffer = bytearray()

        await websocket.send_json({"type": "status", "state": "ready"})

        while True:
            msg = await websocket.receive()
            if "text" in msg and msg["text"] is not None:
                try:
                    data = json.loads(msg["text"])
                except Exception:
                    data = {"type": msg["text"]}
                t = data.get("type")
                if t == "start":
                    cname = data.get("customer_name", "Browser Caller")
                    call = Call(business_id=business.id, customer_name=cname, status="in_progress")
                    db.add(call)
                    db.commit()
                    db.refresh(call)
                    await websocket.send_json({"type": "call_created", "call_id": call.id})
                    # greeting
                    greeting = cfg.greeting
                    history.append({"role": "assistant", "text": greeting})
                    if call:
                        tr = Transcript(call_id=call.id, role="assistant", text=greeting)
                        db.add(tr)
                        db.commit()
                    audio = synthesize_speech(greeting, cfg.voice)
                    await websocket.send_json({"type": "transcript", "role": "assistant", "text": greeting})
                    if audio:
                        await websocket.send_bytes(audio)
                elif t == "end_utterance":
                    if not audio_buffer:
                        await websocket.send_json({"type": "status", "state": "listening"})
                        continue
                    await websocket.send_json({"type": "status", "state": "processing"})
                    audio_bytes = bytes(audio_buffer)
                    audio_buffer.clear()
                    lang = "en"
                    if cfg.language and "urdu" in cfg.language.lower():
                        lang = "ur"
                    user_text = transcribe_audio(audio_bytes, lang)
                    if not user_text:
                        await websocket.send_json({"type": "status", "state": "listening"})
                        continue
                    await websocket.send_json({"type": "transcript", "role": "user", "text": user_text})
                    if call:
                        tr = Transcript(call_id=call.id, role="user", text=user_text)
                        db.add(tr)
                        db.commit()
                    history.append({"role": "user", "text": user_text})

                    # check escalation keywords
                    lower = user_text.lower()
                    escalate = False
                    if any(w in lower for w in ["human", "agent", "representative", "manager", "complaint"]):
                        escalate = True

                    reply = gemini_reply(system_prompt, history, user_text)
                    if escalate and "escalat" not in reply.lower():
                        reply = reply + " I will connect you with a human representative shortly."
                    history.append({"role": "assistant", "text": reply})
                    if call:
                        tr = Transcript(call_id=call.id, role="assistant", text=reply)
                        db.add(tr)
                        db.commit()
                    await websocket.send_json({"type": "transcript", "role": "assistant", "text": reply})
                    audio = synthesize_speech(reply, cfg.voice)
                    await websocket.send_json({"type": "status", "state": "speaking"})
                    if audio:
                        await websocket.send_bytes(audio)
                    await websocket.send_json({"type": "status", "state": "listening"})
                    if escalate and call:
                        call.escalated = True
                        call.status = "escalated"
                        from app.models import Escalation
                        esc = Escalation(business_id=business.id, call_id=call.id, summary=reply, customer_name=call.customer_name)
                        db.add(esc)
                        db.commit()
                elif t == "end_call":
                    if call:
                        call.status = "completed" if not call.escalated else call.escalated and call.status
                        call.ended_at = datetime.utcnow()
                        if call.started_at:
                            call.duration_seconds = (call.ended_at - call.started_at).total_seconds()
                        # summary from history
                        summary = " | ".join([h['text'][:80] for h in history[-4:]])
                        call.summary = summary
                        db.commit()
                    await websocket.send_json({"type": "status", "state": "ended"})
                    break
            elif "bytes" in msg and msg["bytes"] is not None:
                audio_buffer.extend(msg["bytes"])
    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
    finally:
        db.close()