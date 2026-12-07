"""
Neural TTS for Cactus phone calls and vishing simulations.
- Tier 1: Gemini TTS (`GEMINI_TTS_MODEL`, default `gemini-3.8-flash-tts`, 24 kHz WAV) whenever GEMINI_API_KEY is set
  (set USE_GEMINI_TTS=false to turn it off). Every caller gets a fixed voice picked from their name, so one
  character always sounds the same and different characters sound different.
- Tier 2: Microsoft Neural `edge-tts` (Uzbek / Russian / English MP3) as the free fallback.
- Disk SHA-256 audio cache (`media/tts_cache/`) for instant repeat playback.
"""
import asyncio
import hashlib
import logging
import os
import threading
import wave
from pathlib import Path

from django.conf import settings

logger = logging.getLogger(__name__)

EDGE_VOICES = {
    "uz_male": "uz-UZ-SardorNeural",
    "uz_female": "uz-UZ-MadinaNeural",
    "ru_male": "ru-RU-DmitryNeural",
    "ru_female": "ru-RU-SvetlanaNeural",
    "en_male": "en-US-AndrewMultilingualNeural",
    "en_female": "en-US-AvaMultilingualNeural",
}


# Gemini prebuilt voices, by gender. A caller's name hashes to one of them.
GEMINI_VOICES = {
    "male": [
        "Puck", "Charon", "Fenrir", "Orus", "Iapetus", "Algenib", "Enceladus", "Umbriel",
        "Algieba", "Rasalgethi", "Alnilam", "Schedar", "Achird", "Zubenelgenubi", "Sadachbia", "Sadaltager",
    ],
    "female": [
        "Kore", "Aoede", "Leda", "Despina", "Zephyr", "Callirrhoe", "Autonoe", "Erinome",
        "Laomedeia", "Achernar", "Gacrux", "Pulcherrima", "Vindemiatrix", "Sulafat",
    ],
}

# Fixed voices for the current cast so no two phone characters share one. Keyed by the first word
# of the name (lowercase); anyone not listed gets a voice from the hash.
SPEAKER_VOICES = {
    "sardor": "Fenrir",
    "akmal": "Puck",
    "noma'lum": "Charon",
    "alisher": "Orus",
    "davron_director": "Algenib",
    "timur": "Iapetus",
    "andreas": "Enceladus",
    "nilufar": "Kore",
    "inspektor": "Leda",
}

_FEMALE_FIRST_NAMES = {
    "nilufar", "madina", "dilnoza", "gulnora", "malika", "zarina", "shahnoza", "nodira", "kamola", "feruza",
    "aziza", "sevara", "dildora", "mohira", "gulnoza", "lola", "nargiza", "umida", "zulfiya", "barno",
    "svetlana", "olga", "natalya", "elena", "anna", "maria", "irina", "tatyana",
}

_TONE = {
    "uz": ("O'zbek tilida, telefonda shoshib, bosim bilan gapirayotgan odamdek o'qi: ",
           "O'zbek tilida, telefonda xotirjam gapirayotgan odamdek o'qi: "),
    "ru": ("Прочитай по-русски, как человек, который торопит собеседника по телефону: ",
           "Прочитай по-русски спокойно, как обычный телефонный разговор: "),
    "en": ("Read this like a person pressuring someone on a phone call: ",
           "Read this calmly, like an ordinary phone call: "),
}


def _stable_hash(value: str) -> int:
    return int(hashlib.sha256(value.encode("utf-8")).hexdigest()[:8], 16)


def guess_speaker_gender(name: str | None) -> str:
    """Best-effort gender from a display name like 'Nilufar Usmanova' or 'Inspektor N. Tarasova'."""
    words = [w.strip(".,()'\"").lower() for w in (name or "").split()]
    for w in words:
        if w in _FEMALE_FIRST_NAMES:
            return "female"
        if len(w) > 4 and w.endswith(("ova", "eva", "ovna", "evna", "skaya")):
            return "female"
    return "male"


def pick_gemini_voice(speaker: str | None, gender: str) -> str:
    words = (speaker or "").strip().lower().split()
    fixed = SPEAKER_VOICES.get(words[0] if words else "")
    if fixed in GEMINI_VOICES.get(gender, []):
        return fixed
    pool = GEMINI_VOICES.get(gender, GEMINI_VOICES["male"])
    return pool[_stable_hash((speaker or "caller").strip().lower()) % len(pool)]


def _pcm_or_wav_to_wav(data: bytes, path: Path) -> None:
    if data[:4] == b"RIFF":  # newer models already return a complete WAV file
        path.write_bytes(data)
        return
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(data)


def _run_coro_sync(coro):
    """Safely run an async coroutine even if called inside an active ASGI thread/loop."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)

    result_box = {"err": None}

    def _runner():
        try:
            asyncio.run(coro)
        except Exception as exc:
            result_box["err"] = exc

    t = threading.Thread(target=_runner, daemon=True)
    t.start()
    t.join(timeout=12.0)
    if result_box["err"]:
        raise result_box["err"]


def synthesize_call_audio(
    text: str,
    *,
    lang: str = "uz",
    gender: str | None = None,
    urgent: bool = True,
    speaker: str | None = None,
) -> str | None:
    """Returns relative URL `/media/tts_cache/<hash>.mp3|.wav` or None if offline.

    `speaker` is the caller's name: it fixes which voice they get. `gender` defaults to a guess from it.
    """
    clean_text = (text or "").strip()
    if not clean_text:
        return None

    cache_dir = Path(settings.MEDIA_ROOT) / "tts_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    if gender not in ("male", "female"):
        gender = guess_speaker_gender(speaker)
    gemini_voice = pick_gemini_voice(speaker, gender)
    gemini_model = os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts").strip()

    digest = hashlib.sha256(
        f"{lang}:{gender}:{gemini_voice}:{int(urgent)}:{clean_text}".encode("utf-8")
    ).hexdigest()[:24]
    mp3_path = cache_dir / f"{digest}.mp3"
    wav_path = cache_dir / f"{digest}.wav"

    if wav_path.exists() and wav_path.stat().st_size > 800:
        return f"{settings.MEDIA_URL}tts_cache/{wav_path.name}"
    if mp3_path.exists() and mp3_path.stat().st_size > 800:
        return f"{settings.MEDIA_URL}tts_cache/{mp3_path.name}"

    # 1. Gemini TTS, on by default when a key is configured
    gemini_key = (os.getenv("GEMINI_API_KEY") or getattr(settings, "GEMINI_API_KEY", "")).strip()
    use_gemini_tts = os.getenv("USE_GEMINI_TTS", "true").lower() in ("1", "true", "yes")
    if gemini_key and use_gemini_tts and not gemini_key.startswith("demo_"):
        try:
            from google import genai
            from google.genai import types

            # speech_config only exists on v1beta; the SDK default (v1) rejects it.
            client = genai.Client(
                api_key=gemini_key,
                http_options=types.HttpOptions(api_version="v1beta", timeout=25_000),
            )
            urgent_prefix, calm_prefix = _TONE.get(lang, _TONE["uz"])
            resp = client.models.generate_content(
                model=gemini_model,
                contents=f"{urgent_prefix if urgent else calm_prefix}{clean_text}",
                config=types.GenerateContentConfig(
                    response_modalities=["AUDIO"],
                    speech_config=types.SpeechConfig(
                        voice_config=types.VoiceConfig(
                            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=gemini_voice)
                        )
                    ),
                ),
            )
            part = resp.candidates[0].content.parts[0]
            audio = getattr(getattr(part, "inline_data", None), "data", None)
            if audio and len(audio) > 1000:
                _pcm_or_wav_to_wav(audio, wav_path)
                return f"{settings.MEDIA_URL}tts_cache/{wav_path.name}"
        except Exception:
            logger.warning("Gemini TTS failed, falling back to Edge TTS", exc_info=True)

    # 2. Primary Fast Neural TTS: Microsoft Edge Neural Voices (Uzbek / Russian / English MP3)
    try:
        import edge_tts

        voice_key = f"{lang if lang in ('uz', 'ru', 'en') else 'uz'}_{gender}"
        voice = EDGE_VOICES.get(voice_key, "uz-UZ-SardorNeural")
        rate = "+2%" if urgent else "+0%"
        pitch = "+0Hz"

        async def _save_mp3():
            comm = edge_tts.Communicate(clean_text, voice=voice, rate=rate, pitch=pitch)
            await comm.save(str(mp3_path))

        _run_coro_sync(_save_mp3())
        if mp3_path.exists() and mp3_path.stat().st_size > 500:
            return f"{settings.MEDIA_URL}tts_cache/{mp3_path.name}"
    except Exception:
        pass

    return None
