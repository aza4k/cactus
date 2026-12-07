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
import json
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
    # Live call (voice simulator) callers, keyed by persona code
    "bank_security": "Schedar",
    "police_relative": "Alnilam",
    "mobile_operator": "Despina",
    "customs_parcel": "Aoede",
    "tax_inspector": "Rasalgethi",
    "investment_broker": "Callirrhoe",
    "relative_new_number": "Achird",
    # The Cactus companion
    "cactus_pet": "Zephyr",
}

_FEMALE_FIRST_NAMES = {
    "nilufar", "madina", "dilnoza", "gulnora", "malika", "zarina", "shahnoza", "nodira", "kamola", "feruza",
    "aziza", "sevara", "dildora", "mohira", "gulnoza", "lola", "nargiza", "umida", "zulfiya", "barno",
    "svetlana", "olga", "natalya", "elena", "anna", "maria", "irina", "tatyana",
}

# Style direction for Gemini TTS. It goes in a separate "director's notes" block, in English, and
# the model is told to speak only the transcript: a style line glued to the text used to be read
# aloud ("Прочитай по-русски, как человек...").
_LANG_NAMES = {"uz": "Uzbek", "ru": "Russian", "en": "English"}
_STYLE = {
    True: "a tense phone caller who rushes and pressures the listener; fast pace, urgent, a little irritated",
    False: "an ordinary, calm and friendly phone conversation; natural pace",
}
# Bump when the prompt format changes so recordings made with an older prompt are not reused.
TTS_PROMPT_VERSION = "v2"


def build_tts_prompt(text: str, *, lang: str, urgent: bool) -> str:
    lang_name = _LANG_NAMES.get(lang, "Uzbek")
    return (
        "Generate speech for the TRANSCRIPT only. Never read these notes, headings or labels aloud.\n"
        "### DIRECTOR'S NOTES\n"
        f"Language: {lang_name}, native pronunciation.\n"
        f"Style: {_STYLE[bool(urgent)]}.\n"
        "### TRANSCRIPT\n"
        f"{text}"
    )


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


def tts_digest(text: str, *, lang: str, gender: str, voice: str, urgent: bool) -> str:
    return hashlib.sha256(
        f"{TTS_PROMPT_VERSION}:{lang}:{gender}:{voice}:{int(urgent)}:{text}".encode("utf-8")
    ).hexdigest()[:24]


def synthesize_call_audio(
    text: str,
    *,
    lang: str = "ru",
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

    digest = tts_digest(clean_text, lang=lang, gender=gender, voice=gemini_voice, urgent=urgent)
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
            resp = client.models.generate_content(
                model=gemini_model,
                contents=build_tts_prompt(clean_text, lang=lang, urgent=urgent),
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


# ── Lazy audio ────────────────────────────────────────────────────────────────────────────────
# API responses should not wait 5-25 s for speech. `tts_audio_url` returns at once: the cached file
# when it exists, otherwise a `/api/v1/voice/tts/<digest>/` address and a background thread that
# starts generating the audio. The app fetches that address when it plays the line; the view waits
# for the same job (or runs it) and serves the file.

_jobs: dict[str, threading.Event] = {}
_jobs_lock = threading.Lock()


def _cache_dir() -> Path:
    d = Path(settings.MEDIA_ROOT) / "tts_cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


def cached_audio_file(digest: str) -> Path | None:
    d = _cache_dir()
    for ext in ("wav", "mp3"):
        f = d / f"{digest}.{ext}"
        if f.exists() and f.stat().st_size > 800:
            return f
    return None


def _run_job(digest: str, params: dict) -> None:
    try:
        synthesize_call_audio(
            params["text"],
            lang=params["lang"],
            gender=params["gender"],
            urgent=params["urgent"],
            speaker=params["speaker"],
        )
    except Exception:
        logger.warning("Background TTS failed", exc_info=True)
    finally:
        with _jobs_lock:
            ev = _jobs.pop(digest, None)
        if ev:
            ev.set()


def _start_job(digest: str, params: dict) -> threading.Event:
    with _jobs_lock:
        ev = _jobs.get(digest)
        if ev is not None:
            return ev
        ev = threading.Event()
        _jobs[digest] = ev
    threading.Thread(target=_run_job, args=(digest, params), daemon=True).start()
    return ev


def tts_audio_url(
    text: str,
    *,
    lang: str = "ru",
    gender: str | None = None,
    urgent: bool = True,
    speaker: str | None = None,
) -> str | None:
    """Audio address for a spoken line without waiting for synthesis (see the note above)."""
    clean_text = (text or "").strip()
    if not clean_text:
        return None
    if gender not in ("male", "female"):
        gender = guess_speaker_gender(speaker)
    voice = pick_gemini_voice(speaker, gender)
    digest = tts_digest(clean_text, lang=lang, gender=gender, voice=voice, urgent=urgent)
    ready = cached_audio_file(digest)
    if ready:
        return f"{settings.MEDIA_URL}tts_cache/{ready.name}"
    params = {"text": clean_text, "lang": lang, "gender": gender, "urgent": bool(urgent), "speaker": speaker}
    # Kept next to the audio so any worker process can produce the file on request.
    (_cache_dir() / f"{digest}.json").write_text(json.dumps(params, ensure_ascii=False), encoding="utf-8")
    _start_job(digest, params)
    return f"/api/v1/voice/tts/{digest}/"


def audio_for_digest(digest: str, wait_seconds: float = 45.0) -> Path | None:
    """The audio file for a lazy address, producing it if needed. None when it cannot be made."""
    ready = cached_audio_file(digest)
    if ready:
        return ready
    meta = _cache_dir() / f"{digest}.json"
    if not meta.exists():
        return None
    try:
        params = json.loads(meta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    _start_job(digest, params).wait(wait_seconds)
    return cached_audio_file(digest)
