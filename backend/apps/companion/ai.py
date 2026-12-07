"""Gemini calls for the Cactus companion chat."""
import json
import logging

from apps.gameplay.ai_orchestrator import get_active_gemini_key

logger = logging.getLogger(__name__)

LANG_NAMES = {"uz": "Uzbek (Latin script)", "ru": "Russian", "en": "English"}

SKILL_NAMES = {
    "awareness": "Awareness (spotting fake links, senders, details)",
    "intuition": "Intuition (sensing manipulation and pressure)",
    "speed": "Speed (deciding under time pressure)",
    "resilience": "Resilience (resisting authority and urgency)",
}

FALLBACK = {
    "uz": "Hozir javob bera olmayapman. Birozdan keyin yana yozing. Esda tuting: SMS kod, parol va karta ma'lumotlarini hech kimga aytmang.",
    "ru": "Сейчас не могу ответить. Напишите чуть позже. И помните: никому не сообщайте SMS-коды, пароли и данные карты.",
    "en": "I can't answer right now. Try again in a bit. And remember: never share SMS codes, passwords or card details.",
}


_UZ_MARKERS = ("o'", "g'", "o‘", "g‘", "oʻ", "gʻ", " va ", "qanday", "nima", "kerak", "menga", "salom",
               "rahmat", "qil", "bo'l", "yo'q", "ha ", "emas", "uchun", "bilan", "mi?", "siz")
_EN_MARKERS = (" the ", " is ", " what ", " how ", " you ", " my ", " i ", "hello", "hi ", " scam", " it ")


def detect_lang(text: str, default: str = "ru") -> str:
    """Rough guess of the language a chat message is written in (uz / ru / en).

    Cyrillic -> ru (Uzbek Cyrillic letters ў қ ғ ҳ -> uz). Latin text is scored with common
    Uzbek and English words; ties fall back to `default`."""
    t = f" {text.lower()} "
    cyr = sum(1 for ch in t if "\u0400" <= ch <= "\u04ff")
    lat = sum(1 for ch in t if "a" <= ch <= "z")
    if cyr > lat:
        return "uz" if any(ch in t for ch in "ўқғҳ") else "ru"
    if lat == 0:
        return default
    uz = sum(t.count(m) for m in _UZ_MARKERS)
    en = sum(t.count(m) for m in _EN_MARKERS)
    if uz > en:
        return "uz"
    if en > uz:
        return "en"
    return default if default in ("uz", "en") else "en"


def _persona(lang: str, level: dict, profile) -> str:
    lang_name = LANG_NAMES.get(lang, LANG_NAMES["ru"])
    length = "1-3 short sentences" if level["level"] <= 1 else "at most 6 short sentences or a short list"
    parts = [
        "You are Cactus, a small friendly robot-cactus: the player's pet and partner in the Cactus game, "
        "which trains people to recognise phone, SMS, email and messenger scams.",
        "Answer in the same language the player's latest message is written in "
        f"(Uzbek, Russian, English or any other). If that is unclear, answer in {lang_name}. "
        "Uzbek answers use the Latin script unless the player writes in Cyrillic. "
        f"Keep it {length}. Warm, simple words, no jargon. "
        "You may use one fitting emoji, never more.",
        "Stay on topic: scams, fraud, digital safety, privacy, and this game. If asked about something else, "
        "say briefly that you only help with staying safe from fraud and suggest a related question.",
        "Never ask for and never repeat real SMS codes, passwords, card numbers or passport data. "
        "If the player shares such data, tell them to never share it and to contact their bank if they already did.",
        "Do not invent phone numbers, links or bank contacts. Advise calling the number printed on the bank card.",
    ]
    if "coach" in level["abilities"] and profile is not None:
        skills = {k: getattr(profile, k, 0) for k in SKILL_NAMES}
        weakest = min(skills, key=skills.get)
        tactics = profile.tactic_counts or {}
        parts.append(
            "You know the player's progress and can coach them personally when it helps: "
            f"reputation {profile.reputation}/100, accuracy {float(profile.accuracy_pct):.0f}%, "
            f"{profile.total_games} cases played, streak {profile.current_streak} days, "
            f"skills {json.dumps(skills)}; weakest skill: {SKILL_NAMES[weakest]}. "
            f"Manipulation tactics they have met: {json.dumps(tactics)[:300]}. "
            "Give concrete advice for the weakest skill when the player asks how to improve."
        )
    return "\n".join(parts)


CHECK_INSTRUCTION = (
    "The player shares a message (or a screenshot of one) they received and asks if it is a scam. "
    "Analyse it and return JSON only: "
    '{"verdict": "scam" | "suspicious" | "safe", '
    '"red_flags": [up to 4 short strings, each one concrete sign found in THIS message], '
    '"advice": "1-2 sentences: what to do now"}. '
    "If nothing suspicious is present, verdict is safe and red_flags is empty. "
    "Write red_flags and advice in the answer language."
)


def _prepare(*, lang, level, profile, mode, text, history, image):
    """(client, contents, config) for one companion request, or None when AI is not configured."""
    key = get_active_gemini_key()
    if not key or not level.get("model"):
        return None
    from google import genai
    from google.genai import types

    client = genai.Client(
        api_key=key,
        http_options=types.HttpOptions(api_version="v1beta", timeout=40_000),
    )
    system = _persona(lang, level, profile)
    if mode in ("check", "image"):
        system += "\n" + CHECK_INSTRUCTION

    contents: list = []
    if mode == "chat":
        for role, line in history[-10:]:
            contents.append(
                types.Content(
                    role="user" if role == "user" else "model",
                    parts=[types.Part.from_text(text=line)],
                )
            )
    parts = []
    if image is not None:
        parts.append(types.Part.from_bytes(data=image[0], mime_type=image[1]))
    parts.append(types.Part.from_text(text=text or "?"))
    contents.append(types.Content(role="user", parts=parts))

    config = types.GenerateContentConfig(
        system_instruction=system,
        temperature=0.4 if mode != "chat" else 0.7,
        max_output_tokens=4096,
        # Flash answers chat and checks well without long reasoning; this keeps replies fast.
        thinking_config=types.ThinkingConfig(thinking_level="low"),
    )
    if mode in ("check", "image"):
        config.response_mime_type = "application/json"
        config.response_schema = types.Schema(
            type=types.Type.OBJECT,
            properties={
                "verdict": types.Schema(type=types.Type.STRING, enum=["scam", "suspicious", "safe"]),
                "red_flags": types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING)),
                "advice": types.Schema(type=types.Type.STRING),
            },
            required=["verdict", "red_flags", "advice"],
        )
    return client, contents, config


def stream_chat_reply(*, lang, level, profile, text, history):
    """Yields pieces of a chat reply as Gemini writes them. Raises when AI is unavailable."""
    prepared = _prepare(
        lang=lang, level=level, profile=profile, mode="chat", text=text, history=history, image=None
    )
    if prepared is None:
        raise RuntimeError("companion AI not configured")
    client, contents, config = prepared
    for chunk in client.models.generate_content_stream(model=level["model"], contents=contents, config=config):
        piece = chunk.text or ""
        if piece:
            yield piece


def generate_reply(
    *,
    lang: str,
    level: dict,
    profile,
    mode: str,
    text: str,
    history: list[tuple[str, str]],
    image: tuple[bytes, str] | None = None,
) -> tuple[str, dict | None]:
    """Returns (reply_text, analysis_or_None). Falls back to a canned line when AI is unavailable."""
    try:
        prepared = _prepare(
            lang=lang, level=level, profile=profile, mode=mode, text=text, history=history, image=image
        )
        if prepared is None:
            return FALLBACK.get(lang, FALLBACK["ru"]), None
        client, contents, config = prepared
        resp = client.models.generate_content(model=level["model"], contents=contents, config=config)
        raw = (resp.text or "").strip()
        if mode in ("check", "image"):
            start, end = raw.find("{"), raw.rfind("}")
            data = json.loads(raw[start : end + 1] if start >= 0 and end > start else raw)
            verdict = str(data.get("verdict", "suspicious")).lower()
            if verdict not in ("scam", "suspicious", "safe"):
                verdict = "suspicious"
            analysis = {
                "verdict": verdict,
                "red_flags": [str(f)[:160] for f in (data.get("red_flags") or [])][:4],
                "advice": str(data.get("advice", ""))[:400],
            }
            return analysis["advice"] or raw[:400], analysis
        if raw:
            return raw[:2000], None
    except Exception:
        logger.warning("Companion AI call failed", exc_info=True)
    return FALLBACK.get(lang, FALLBACK["ru"]), None
