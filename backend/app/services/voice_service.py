import os
import io
import json
import re
from app.config import settings

def get_deepgram_client():
    key = settings.DEEPGRAM_API_KEY
    if not key:
        return None
    from deepgram import DeepgramClient
    return DeepgramClient(api_key=key)

def transcribe_audio(audio_bytes: bytes, language: str = "en") -> str:
    client = get_deepgram_client()
    if client is None or not audio_bytes:
        return ""
    try:
        resp = client.listen.v1.media.transcribe_file(
            request=audio_bytes,
            model="nova-2",
            language=language if language in ("en", "es", "fr", "de", "hi", "ur") else "en",
            smart_format=True,
            punctuate=True,
        )
        alt = resp.results.channels[0].alternatives[0]
        return (alt.transcript or "").strip()
    except Exception as e:
        return f"[STT error: {e}]"

def synthesize_speech(text: str, voice: str = "female") -> bytes:
    client = get_deepgram_client()
    if client is None or not text:
        return b""
    model = "aura-asteria-en" if voice != "male" else "aura-orion-en"
    try:
        stream = client.speak.v1.audio.generate(text=text, model=model, encoding="mp3")
        out = io.BytesIO()
        for chunk in stream:
            out.write(chunk)
        return out.getvalue()
    except Exception as e:
        return b""

def gemini_reply(system_prompt: str, history: list, user_text: str) -> str:
    key = settings.GEMINI_API_KEY
    if not key:
        return "AI service is not configured. Please add GEMINI_API_KEY."
    try:
        from google import genai
        client = genai.Client(api_key=key)
        # Build conversation text
        convo = system_prompt + "\n\nConversation so far:\n"
        for h in history:
            convo += f"{h['role'].capitalize()}: {h['text']}\n"
        convo += f"User: {user_text}\nAssistant:"
        resp = client.models.generate_content(model=settings.GEMINI_MODEL, contents=convo)
        return (resp.text or "").strip()
    except Exception as e:
        return f"[Gemini error: {e}]"

def build_system_prompt(business, ai_config, faqs) -> str:
    faq_text = "\n".join([f"Q: {f.question}\nA: {f.answer}" for f in faqs]) if faqs else "No FAQs configured."
    return (
        f"You are the AI voice agent for {business.name}. {business.description}\n"
        f"Personality: {ai_config.personality}\n"
        f"Language: {ai_config.language}\n"
        f"Greeting: {ai_config.greeting}\n"
        f"Business info: {ai_config.business_info}\n"
        f"Custom instructions: {ai_config.custom_instructions}\n"
        f"Escalation rules: {ai_config.escalation_rules}\n"
        f"FAQs:\n{faq_text}\n"
        "Rules: Respond naturally and politely. Keep answers concise for voice. "
        "Never invent business policies or customer info. "
        "If you cannot resolve, say you will escalate to a human representative. "
        "Do not claim to be human."
    )


# ---------------------------------------------------------------------------
# Realtime voice assistant helpers (streaming STT / TTS)
# ---------------------------------------------------------------------------

# Deepgram Flux TTS voices (v2/speak). Verified with the project's API key.
VOICE_MODELS = {
    ("female", "en"): "flux-sienna-en",
    ("male", "en"): "flux-jordan-en",
    ("female", "ur"): "flux-ambreen-ur",
    ("male", "ur"): "flux-usman-ur",
}


def get_async_deepgram_client():
    """Return an AsyncDeepgramClient, or None when no API key is configured."""
    key = settings.DEEPGRAM_API_KEY
    if not key:
        return None
    from deepgram import AsyncDeepgramClient
    return AsyncDeepgramClient(api_key=key)


def normalize_gender(voice: str | None) -> str:
    v = (voice or "female").strip().lower()
    if v in ("male", "man", "m", "boy", "orion", "jordan", "usman"):
        return "male"
    return "female"


def tts_model_for(gender: str, lang: str) -> str:
    g = normalize_gender(gender)
    l = "ur" if str(lang).lower().startswith("ur") else "en"
    return VOICE_MODELS.get((g, l), "flux-sienna-en")


def stt_language_for(mode: str | None) -> str:
    m = (mode or "auto").strip().lower()
    if m in ("en", "english"):
        return "en"
    if m in ("ur", "urdu", "roman", "roman_urdu", "roman-urdu"):
        return "ur"
    return "multi"


def has_urdu_script(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text or ""))


def greeting_for(gender: str, language_mode: str) -> dict:
    """Return {display, tts, lang} for the opening line."""
    if str(language_mode).lower().startswith("ur"):
        if normalize_gender(gender) == "male":
            return {
                "lang": "ur",
                "display": "Assalam-o-Alaikum! Main aap ki kaise madad kar sakta hoon?",
                "tts": "السلام علیکم! میں آپ کی کیسے مدد کر سکتا ہوں؟",
            }
        return {
            "lang": "ur",
            "display": "Assalam-o-Alaikum! Main aap ki kaise madad kar sakti hoon?",
            "tts": "السلام علیکم! میں آپ کی کیسے مدد کر سکتی ہوں؟",
        }
    text = "Hi! I'm RYDER-CALLIX. How can I help you today?"
    return {"lang": "en", "display": text, "tts": text}


def build_assistant_prompt(user_name: str | None = None, language_mode: str = "auto") -> str:
    name_line = f"The user's name is {user_name}. " if user_name else ""
    mode = (language_mode or "auto").strip().lower()
    if mode in ("en", "english"):
        lang_rules = (
            "Always reply in English. Set lang to 'en' and put the same English text in both "
            "'reply' and 'tts'."
        )
    elif mode in ("ur", "urdu", "roman", "roman_urdu", "roman-urdu"):
        lang_rules = (
            "Always reply in Roman Urdu (Urdu written with Latin letters). Set lang to 'ur'. "
            "Put the Roman Urdu text in 'reply', and put the same reply written in Urdu script "
            "(Arabic letters) in 'tts' so the Urdu voice pronounces it naturally. "
            "Write numbers, dates and abbreviations as words in 'tts'."
        )
    else:
        lang_rules = (
            "Match the user's language. If the user speaks or writes English, reply in English with "
            "lang 'en' (reply and tts both English). If the user uses Urdu or Roman Urdu, set lang to 'ur', "
            "write 'reply' in Roman Urdu (Latin letters), and write 'tts' in Urdu script (Arabic letters). "
            "For Urdu, write numbers, dates and abbreviations as words in 'tts'. "
            "If the user mixes English and Roman Urdu, reply naturally in the same mix."
        )
    return (
        "You are RYDER-CALLIX, a warm, natural real-time voice assistant. "
        f"{name_line}\n"
        "Speak like a thoughtful human in a live voice conversation. "
        "Keep most replies short (one to three sentences) and easy to listen to. "
        "Use plain spoken language. Do not use markdown, bullet lists, emojis, URLs, or stage directions. "
        "Do not narrate your actions or describe what you are doing. "
        "Remember what the user said earlier in this conversation and stay consistent. "
        "If you are unsure, say so briefly and ask one short clarifying question. "
        "Never pretend to be a human. \n\n"
        f"LANGUAGE RULES: {lang_rules}\n\n"
        'Return ONLY a valid JSON object with this exact shape: '
        '{"lang": "en" or "ur", "reply": "...", "tts": "..."}. '
        "No extra text outside the JSON."
    )


def _parse_reply_json(raw: str) -> dict:
    raw = (raw or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    data = None
    try:
        data = json.loads(raw)
    except Exception:
        m = re.search(r"\{.*\}", raw, re.S)
        if m:
            try:
                data = json.loads(m.group(0))
            except Exception:
                data = None
    if not isinstance(data, dict):
        return {"lang": "en", "reply": raw, "tts": raw}
    reply = str(data.get("reply") or data.get("text") or raw).strip()
    tts = str(data.get("tts") or reply).strip()
    lang = str(data.get("lang") or "").lower()
    if lang not in ("en", "ur"):
        lang = "ur" if has_urdu_script(reply) or has_urdu_script(tts) else "en"
    return {"lang": lang, "reply": reply, "tts": tts}


def gemini_voice_reply(system_prompt: str, history: list, user_text: str, language_mode: str = "auto") -> dict:
    """Ask Gemini for a spoken reply. Returns {lang, reply, tts}."""
    key = settings.GEMINI_API_KEY
    if not key:
        msg = "AI service is not configured. Please add GEMINI_API_KEY."
        return {"lang": "en", "reply": msg, "tts": msg}
    try:
        from google import genai
        from google.genai import types as genai_types
        client = genai.Client(api_key=key)
        convo = system_prompt + "\n\nConversation so far:\n"
        for h in history[-20:]:
            convo += f"{h['role'].capitalize()}: {h['text']}\n"
        convo += f"User: {user_text}\nAssistant:"
        try:
            resp = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=convo,
                config=genai_types.GenerateContentConfig(response_mime_type="application/json"),
            )
        except Exception:
            # Fall back to plain generation if structured output is not supported.
            resp = client.models.generate_content(model=settings.GEMINI_MODEL, contents=convo)
        raw = (resp.text or "").strip()
        out = _parse_reply_json(raw)
        if not out.get("reply"):
            out = {"lang": "en", "reply": "Sorry, I didn't catch that. Could you say it again?", "tts": "Sorry, I didn't catch that. Could you say it again?"}
        return out
    except Exception as e:
        msg = f"Sorry, I had trouble answering just now. {str(e)[:120]}"
        return {"lang": "en", "reply": msg, "tts": msg}