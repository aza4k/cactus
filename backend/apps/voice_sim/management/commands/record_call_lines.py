"""Records every line of the phone-call tasks for the app.

    python manage.py record_call_lines ../mobile/assets/voice/tasks

Writes `<digest>.mp3` for each caller line (Gemini Flash TTS, the voice the server would use)
and lists the digests in apps/voice_sim/bundled_call_lines.json, so the server stops
synthesizing those lines. Run it again after changing a call script; unchanged lines are kept.
Needs GEMINI_API_KEY and the lameenc package.
"""
import json
import time
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.gameplay.views import FRAUDSTER_GIVE_UP_TEXT
from apps.scenarios.curriculum_data import PROGRESSIVE_CURRICULUM
from apps.voice_sim import tts_service
from apps.voice_sim.tts_service import _encode_mp3, gemini_speech, line_digest, spoken_text

LANGS = ("uz", "ru", "en")


def call_lines() -> list[tuple[str, dict]]:
    """(digest, synthesis params) of every line a caller can say in a phone-call task."""
    lines = {}
    for case in PROGRESSIVE_CURRICULUM:
        if case["channel"] != "phone_call":
            continue
        real = case["is_real_character"]
        for lang in LANGS:
            stages = case["translations"][lang].get("stages", [])
            texts = [stages[0]["incoming"]] if stages else []
            texts += [st["reply_real"] if real else st["reply_fake"] for st in stages]
            if not real:
                texts.append(FRAUDSTER_GIVE_UP_TEXT[lang])
            for text in texts:
                text = spoken_text(text)
                if text:
                    digest, params = line_digest(
                        text, lang=lang, urgent=not real, speaker=case["counterparty_name"]
                    )
                    lines[digest] = params
    return sorted(lines.items())


class Command(BaseCommand):
    help = "Pre-records the phone-call task lines as MP3 files for the app."

    def add_arguments(self, parser):
        parser.add_argument("out_dir")

    def handle(self, *args, out_dir, **options):
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        lines = call_lines()
        wanted = {d for d, _ in lines}
        for stale in out.glob("*.mp3"):
            if stale.stem not in wanted:
                stale.unlink()
        failed = []
        for digest, p in lines:
            target = out / f"{digest}.mp3"
            if target.exists():
                continue
            voice = tts_service.pick_gemini_voice(p["speaker"], p["gender"])
            for attempt in range(4):
                try:
                    audio = gemini_speech(
                        p["text"], lang=p["lang"], voice=voice, urgent=p["urgent"], timeout_ms=60_000
                    )
                except Exception as exc:  # rate limit or a hiccup: wait and retry
                    self.stderr.write(f"retry {digest}: {str(exc)[:120]}")
                    time.sleep(10 * (attempt + 1))
                    continue
                if audio is None:
                    raise CommandError("GEMINI_API_KEY is not set.")
                if not _encode_mp3(audio, target, kbps=40):
                    raise CommandError("MP3 encoding failed: install lameenc.")
                self.stdout.write(f"ok {p['lang']} {target.name} {target.stat().st_size} B  {p['text'][:60]}")
                break
            else:
                failed.append(digest)
        recorded = sorted(d for d in wanted if (out / f"{d}.mp3").exists())
        tts_service._BUNDLED_PATH.write_text(json.dumps(recorded, indent=0) + "\n", encoding="utf-8")
        self.stdout.write(f"{len(recorded)}/{len(wanted)} lines recorded; failed: {failed}")
