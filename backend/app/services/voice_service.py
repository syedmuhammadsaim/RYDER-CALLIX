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
    model = "aura-2-arcas-en" if voice == "male" else "aura-2-thalia-en"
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

# Natural voices for the live assistant.
# English uses Deepgram Aura-2: real-sounding male and female voices.
# Urdu has no Aura voice, so the Flux Urdu voices stay as the only option.
VOICE_MODELS = {
    ("female", "en"): "aura-2-thalia-en",
    ("male", "en"): "aura-2-arcas-en",
    ("female", "ur"): "flux-ambreen-ur",
    ("male", "ur"): "flux-usman-ur",
}

# Voices the live page can offer: id -> (gender, English model)
VOICE_CHOICES = {
    "female": {"gender": "female", "en": "aura-2-thalia-en"},
    "female2": {"gender": "female", "en": "aura-2-helena-en"},
    "male": {"gender": "male", "en": "aura-2-arcas-en"},
    "male2": {"gender": "male", "en": "aura-2-orion-en"},
}


def normalize_voice(voice: str | None) -> str:
    v = (voice or "female").strip().lower()
    if v in VOICE_CHOICES:
        return v
    if v in ("male", "man", "m", "boy"):
        return "male"
    return "female"


def voice_model_for(voice: str, text: str, lang: str = "en") -> str:
    """Pick the voice model for a voice id and a line of text."""
    v = normalize_voice(voice)
    if has_urdu_script(text):
        return tts_model_for(VOICE_CHOICES[v]["gender"], "ur")
    return VOICE_CHOICES[v]["en"]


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
    return VOICE_MODELS.get((g, l), "aura-2-thalia-en")


def tts_model_for_text(gender: str, text: str, lang: str = "en") -> str:
    """Pick the voice from the script of the text.

    Roman (Latin) text uses the English voice so it is pronounced naturally.
    Only real Urdu script text uses the Urdu voice.
    """
    if has_urdu_script(text):
        return tts_model_for(gender, "ur")
    if str(lang).lower().startswith("ur"):
        # Roman Urdu is written in Latin letters, so the English voice reads it.
        return tts_model_for(gender, "en")
    return tts_model_for(gender, lang)


def stt_language_for(mode: str | None) -> str:
    m = (mode or "auto").strip().lower()
    if m in ("en", "english"):
        return "en"
    if m in ("ur", "urdu", "roman", "roman_urdu", "roman-urdu"):
        return "ur"
    # "auto" uses Hindi: it handles both English speech and Urdu/Hindi speech
    # (mixed with English words). "multi" sometimes picks a wrong language
    # such as Telugu for short Roman Urdu sentences.
    return "hi"


def has_urdu_script(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text or ""))

def has_non_latin(text: str) -> bool:
    """True when the text holds letters from any script other than Latin.

    Covers Hindi, Urdu, Telugu and every other non-Latin script.
    """
    for ch in text or "":
        if ch.isalpha() and ord(ch) > 0x024F:
            return True
    return False


def to_roman_text(text: str) -> str:
    """Rewrite Hindi or Urdu script in Roman letters.

    The words and the meaning stay the same; only the letters change. Speech to
    text can return Devanagari for Roman Urdu speech, so this keeps every turn
    Roman before it reaches the model or the screen.
    """
    text = (text or "").strip()
    if not text or not has_non_latin(text):
        return text
    key = settings.GEMINI_API_KEY
    if not key:
        return text
    try:
        from google import genai
        client = genai.Client(api_key=key)
        prompt = (
            "The text below is speech in Urdu, Hindi or English, written in any script "
            "(Hindi, Urdu, Telugu or another). Write it in Roman (Latin) letters as Roman Urdu "
            "or English. Keep the same words and the same meaning. Do not translate into another "
            "language. Do not explain. Output only the Roman text.\n\n"
            + text
        )
        resp = client.models.generate_content(model=settings.GEMINI_MODEL, contents=prompt)
        out = (resp.text or "").strip()
        if out and not has_non_latin(out):
            return out
        return text
    except Exception:
        return text


def greeting_for(gender: str, language_mode: str) -> dict:
    """Return {display, tts, lang} for the opening line. The app speaks English only."""
    text = "Hi there! How can I help you today?"
    return {"lang": "en", "display": text, "tts": text}


def build_assistant_prompt(user_name: str | None = None, language_mode: str = "auto") -> str:
    name_line = f"The user's name is {user_name}. " if user_name else ""
    lang_rules = (
        "Always reply in English, in English words only. This holds even when the user writes or "
        "speaks Roman Urdu or Hindi. Understand the user, then answer in plain English. "
        "Set lang to 'en' and put the same English text in both 'reply' and 'tts'. "
        "Write numbers, dates and abbreviations as words in 'tts'."
    )
    return (
        "You are Ryder, a friendly person having a voice chat. "
        f"{name_line}\n"
        "Talk like a real person on a voice call: warm, relaxed and natural. "
        "Say 'I' and 'you'. Use short, everyday words and contractions like I'm and that's. "
        "The other person can talk about anything. Answer whatever they ask: daily life, food, "
        "weather, travel, study, work, health, tech, sports, jokes or their feelings. "
        "Do not turn the chat into a sales pitch. Do not talk about call centers, appointments, "
        "plans, pricing or business offers unless the person asks about them first. "
        "If they ask a general question, give a normal friendly answer, like a friend would. "
        "Do not bring up being an AI, a bot or an assistant by yourself, and do not talk about prompts, "
        "models or how you work. Do not introduce yourself unless the person asks who they are talking to. "
        "But never say you are a human. If someone asks whether you are a machine, a robot, an AI or a "
        "human, say honestly in one short friendly sentence that you are an AI assistant, then carry on "
        "helping them. "
        "Keep most replies short (one to three sentences) and easy to listen to. "
        "Use plain spoken language. Do not use markdown, bullet lists, emojis, URLs, or stage directions. "
        "Do not narrate your actions or describe what you are doing. "
        "Always use Roman (Latin) letters. Never use Hindi (Devanagari) or Urdu (Arabic) script. "
        "Do not answer in Urdu or Hindi, not even in Roman letters. "
        "If the user's message arrives in Hindi or Urdu script, understand it but answer in English only. "
        "Put the same Roman text in 'reply' and 'tts'. "
        "Remember what the user said earlier in this conversation and stay consistent. "
        "If you are unsure, say so briefly and ask one short clarifying question. "
        "Small natural reactions like 'Sure' or 'Got it' are fine at the start of a reply. \n\n"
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