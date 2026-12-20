import os
import io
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