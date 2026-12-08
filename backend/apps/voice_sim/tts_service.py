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
import re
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


def _encode_mp3(data: bytes, path: Path, kbps: int = 48) -> bool:
    """Gemini speech as a 48 kbps MP3: a 6 s line is ~40 KB instead of ~600 KB of WAV,
    which matters on a weak mobile connection. False when the encoder is not installed."""
    try:
        import io

        import lameenc
    except ImportError:
        return False
    rate, channels, pcm = 24000, 1, data
    try:
        if data[:4] == b"RIFF":
            with wave.open(io.BytesIO(data), "rb") as wf:
                if wf.getsampwidth() != 2:
                    return False
                rate, channels = wf.getframerate(), wf.getnchannels()
                pcm = wf.readframes(wf.getnframes())
        enc = lameenc.Encoder()
        enc.set_bit_rate(kbps)
        enc.set_in_sample_rate(rate)
        enc.set_channels(channels)
        enc.set_quality(5)
        mp3 = bytes(enc.encode(pcm) + enc.flush())
    except Exception:
        logger.warning("MP3 encoding failed, keeping WAV", exc_info=True)
        return False
    if len(mp3) < 500:
        return False
    path.write_bytes(mp3)
    return True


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


def gemini_speech(text: str, *, lang: str, voice: str, urgent: bool, timeout_ms: int = 12_000) -> bytes | None:
    """Gemini Flash TTS audio (WAV or raw 24 kHz PCM), or None when no key is configured.
    Raises on API errors."""
    key = (os.getenv("GEMINI_API_KEY") or getattr(settings, "GEMINI_API_KEY", "")).strip()
    if not key or key.startswith("demo_"):
        return None
    from google.genai import types

    from apps.gameplay.ai_orchestrator import gemini_client

    model = os.getenv("GEMINI_TTS_MODEL", "").strip()
    if "flash" not in model or "tts" not in model or "pro" in model:
        model = "gemini-3.8-flash-tts"  # Pro TTS is slower; only Flash TTS is used
    # v1beta (speech_config exists only there). Measured ~3 s; past 12 s Edge is quicker.
    resp = gemini_client(key, timeout_ms).models.generate_content(
        model=model,
        contents=build_tts_prompt(text, lang=lang, urgent=urgent),
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice))
            ),
        ),
    )
    part = resp.candidates[0].content.parts[0]
    audio = getattr(getattr(part, "inline_data", None), "data", None)
    return audio if audio and len(audio) > 1000 else None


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

    digest = tts_digest(clean_text, lang=lang, gender=gender, voice=gemini_voice, urgent=urgent)
    mp3_path = cache_dir / f"{digest}.mp3"
    wav_path = cache_dir / f"{digest}.wav"

    if wav_path.exists() and wav_path.stat().st_size > 800:
        return f"{settings.MEDIA_URL}tts_cache/{wav_path.name}"
    if mp3_path.exists() and mp3_path.stat().st_size > 800:
        return f"{settings.MEDIA_URL}tts_cache/{mp3_path.name}"

    # 1. Gemini TTS, on by default when a key is configured
    if os.getenv("USE_GEMINI_TTS", "true").lower() in ("1", "true", "yes"):
        try:
            audio = gemini_speech(clean_text, lang=lang, voice=gemini_voice, urgent=urgent)
            if audio:
                if _encode_mp3(audio, mp3_path):
                    return f"{settings.MEDIA_URL}tts_cache/{mp3_path.name}"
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


def spoken_text(text: str) -> str:
    """The part of a line a voice reads: stage directions in parentheses are left out."""
    return re.sub(r"\s{2,}", " ", re.sub(r"\([^)]*\)", "", text or "")).strip()


def line_digest(
    text: str, *, lang: str, gender: str | None = None, urgent: bool = True, speaker: str | None = None
) -> tuple[str, dict]:
    """(digest, synthesis params) of a spoken line: the same line always gets the same digest."""
    clean_text = (text or "").strip()
    if gender not in ("male", "female"):
        gender = guess_speaker_gender(speaker)
    voice = pick_gemini_voice(speaker, gender)
    digest = tts_digest(clean_text, lang=lang, gender=gender, voice=voice, urgent=urgent)
    return digest, {"text": clean_text, "lang": lang, "gender": gender, "urgent": bool(urgent), "speaker": speaker}


# Digests of the lines the app ships as recordings (assets/voice/tasks/<digest>.mp3), written by
# `manage.py record_call_lines`. The server does not synthesize them ahead of time.
_BUNDLED_PATH = Path(__file__).with_name("bundled_call_lines.json")
try:
    BUNDLED_DIGESTS = frozenset(json.loads(_BUNDLED_PATH.read_text(encoding="utf-8")))
except (OSError, ValueError):
    BUNDLED_DIGESTS = frozenset()


def tts_audio_url(
    text: str,
    *,
    lang: str = "ru",
    gender: str | None = None,
    urgent: bool = True,
    speaker: str | None = None,
) -> str | None:
    """Audio address for a spoken line without waiting for synthesis (see the note above)."""
    if not (text or "").strip():
        return None
    digest, params = line_digest(text, lang=lang, gender=gender, urgent=urgent, speaker=speaker)
    ready = cached_audio_file(digest)
    if ready:
        return f"{settings.MEDIA_URL}tts_cache/{ready.name}"
    # Kept next to the audio so any worker process can produce the file on request.
    (_cache_dir() / f"{digest}.json").write_text(json.dumps(params, ensure_ascii=False), encoding="utf-8")
    if digest not in BUNDLED_DIGESTS:
        _start_job(digest, params)
    # A bundled line plays from the app; older app versions fetch this address and get it made then.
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
