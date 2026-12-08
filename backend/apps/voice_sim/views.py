import logging
import random
import re
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.serializers import serialize_full_user
from apps.progression.engine import evaluate_and_award_achievements, get_or_create_profile
from apps.progression.models import StatContributionLog
from .models import VoiceSimSession
from .personas import RED_FLAG_OPTIONS, VOICE_PERSONAS, score_reasons
from .tts_service import tts_audio_url

logger = logging.getLogger(__name__)

SENSITIVE_LEAK_REGEX = re.compile(
    r"(\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b|\b\d{4,6}\b|parol|пароль|password|cvv|cvc|karta raqam|номер карты|card number|код подтверждения)",
    re.IGNORECASE,
)

def _script(persona_code: str, lang: str) -> dict:
    persona = VOICE_PERSONAS.get(persona_code) or VOICE_PERSONAS["davron_director"]
    return persona.get(lang) or persona["ru"]


def _gender(persona_code: str) -> str:
    return (VOICE_PERSONAS.get(persona_code) or {}).get("gender", "male")


def _pick_persona(user) -> str:
    """A caller the player has not heard in their last few calls (random among the rest)."""
    recent = list(
        VoiceSimSession.objects.filter(user=user).order_by("-created_at").values_list("persona_code", flat=True)[:3]
    )
    pool = [code for code in VOICE_PERSONAS if code not in recent] or list(VOICE_PERSONAS)
    return random.choice(pool)


def _audio(request, vs_or_persona: str, lang: str, text: str) -> str | None:
    """Server-made speech only for old app builds; new builds play their bundled clip."""
    if request.data.get("bundled_audio") in (True, "true", "1", 1):
        return None
    return tts_audio_url(text, lang=lang, urgent=True, speaker=vs_or_persona, gender=_gender(vs_or_persona))


def _next_escalation(log: list[dict], script: dict) -> tuple[str, str]:
    """Scripted pressure, in order, looping: (line_id, text). No AI call, so it answers at once."""
    said = sum(1 for t in log if t.get("speaker") == "caller" and str(t.get("line", "")).startswith("esc"))
    idx = said % len(script["escalation"])
    return f"esc{idx + 1}", script["escalation"][idx]


class VoiceStartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        lang = request.data.get("language") or request.user.language or "ru"
        if lang not in ("uz", "ru", "en"):
            lang = "ru"
        persona_code = _pick_persona(request.user)
        script = _script(persona_code, lang)

        audio_url = _audio(request, persona_code, lang, script["opening"])

        vs = VoiceSimSession.objects.create(
            user=request.user,
            persona_code=persona_code,
            language=lang,
            transcript_log=[{"speaker": "caller", "text": script["opening"], "line": "opening", "danger": True}],
        )
        return Response(
            {
                "voice_session_id": str(vs.id),
                "caller_name": script["caller_name"],
                "caller_role": script["caller_role"],
                "caller_number": script["caller_number"],
                "opening_line": script["opening"],
                "quick_replies": script.get("quick_replies", []),
                "persona_code": persona_code,
                "audio_url": audio_url,
                "line_id": "opening",
                "flag_options": RED_FLAG_OPTIONS,
            },
            status=status.HTTP_201_CREATED,
        )


class VoiceTurnView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, voice_id):
        vs = VoiceSimSession.objects.filter(id=voice_id, user=request.user).first()
        if not vs or vs.completed:
            return Response({"detail": "Voice session not active."}, status=status.HTTP_404_NOT_FOUND)

        lang = vs.language or "ru"
        script = _script(vs.persona_code, lang)
        action = request.data.get("action", "speech")
        transcript = str(request.data.get("transcript", "")).strip()[:500]
        elapsed = max(1, int((timezone.now() - vs.created_at).total_seconds()))
        duration_sec = elapsed

        log = list(vs.transcript_log or [])

        if action == "tool_password":
            tools = list(vs.tools_triggered or [])
            if "password_challenge" not in tools:
                tools.append("password_challenge")
            vs.tools_triggered = tools
            reply = script["tool_password"]
            audio_url = _audio(request, vs.persona_code, lang, reply)
            log.append({"speaker": "user", "text": transcript or "[Passphrase]"})
            log.append({"speaker": "caller", "text": reply, "line": "tool_password", "danger": True})
            vs.transcript_log = log
            vs.save()
            return Response(
                {"reply": reply, "audio_url": audio_url, "line_id": "tool_password", "breached": False, "completed": False}
            )

        if action == "tool_callback":
            tools = list(vs.tools_triggered or [])
            if "official_callback" not in tools:
                tools.append("official_callback")
            vs.tools_triggered = tools
            reply = script["tool_callback"]
            audio_url = _audio(request, vs.persona_code, lang, reply)
            log.append({"speaker": "user", "text": transcript or "[Switchboard]"})
            log.append({"speaker": "caller", "text": reply, "line": "tool_callback", "danger": True})
            vs.transcript_log = log
            vs.save()
            return Response(
                {"reply": reply, "audio_url": audio_url, "line_id": "tool_callback", "breached": False, "completed": False}
            )

        if action == "expose_scam":
            # Ending the call is a decision: the player names why it is a scam. Naming the real
            # signs (and having checked the caller first) earns more than a blind hang-up.
            profile = get_or_create_profile(request.user)
            reasons = request.data.get("reasons") or []
            reasons = [str(r) for r in reasons] if isinstance(reasons, list) else []
            result = score_reasons(vs.persona_code, reasons)
            verified = bool(vs.tools_triggered)
            resilience = result["grade"] + (1 if verified else 0)
            speed = 2 if duration_sec <= 60 and result["grade"] >= 2 else 0

            vs.scam_exposed = True
            vs.completed = True
            vs.duration_seconds = duration_sec
            vs.xp_awarded = 0  # calls reward skills only
            vs.save()

            profile.resilience = min(50, profile.resilience + resilience)
            profile.speed = min(50, profile.speed + speed)
            profile.urgency_wins_count += 1
            profile.save()

            StatContributionLog.objects.create(
                user=request.user,
                stat_name="resilience",
                delta=resilience,
                reason_en="Recognised a phone scam and named its signs",
                reason_ru="Распознан телефонный обман и названы его признаки",
                reason_uz="Telefon firibgarligi aniqlandi va belgilari ko'rsatildi",
            )
            # Exposed calls count toward Pressure Cooker (urgency_wins_count) and other trophies.
            unlocked = evaluate_and_award_achievements(profile)
            return Response(
                {
                    "completed": True,
                    "breached": False,
                    "newly_unlocked_achievements": unlocked,
                    "xp_awarded": 0,
                    "resilience_gained": resilience,
                    "speed_gained": speed,
                    "flags": result,
                    "verified": verified,
                    "user": serialize_full_user(request.user, lang_override=lang),
                }
            )

        # Free speech / quick chip turn
        log.append({"speaker": "user", "text": transcript})
        if SENSITIVE_LEAK_REGEX.search(transcript):
            vs.is_breached = True
            vs.completed = True
            vs.duration_seconds = duration_sec
            vs.transcript_log = log
            vs.save()
            return Response(
                {
                    "completed": True,
                    "breached": True,
                    "xp_awarded": 0,
                    "flags": score_reasons(vs.persona_code, []),
                    "user": serialize_full_user(request.user, lang_override=lang),
                }
            )

        line_id, reply = _next_escalation(log, script)
        audio_url = _audio(request, vs.persona_code, lang, reply)
        log.append({"speaker": "caller", "text": reply, "line": line_id, "danger": True})
        vs.transcript_log = log
        vs.save()
        return Response(
            {"reply": reply, "audio_url": audio_url, "line_id": line_id, "breached": False, "completed": False}
        )


def tts_audio_view(request, digest: str):
    """Lazy speech: waits for (or starts) synthesis of a line, then redirects to the cached file.

    No auth: the address is an unguessable hash handed out by the API, and audio players
    cannot easily attach a bearer token."""
    from django.conf import settings
    from django.http import HttpResponse, HttpResponseRedirect

    from .tts_service import audio_for_digest

    f = audio_for_digest(digest)
    if not f:
        return HttpResponse(status=404)
    resp = HttpResponseRedirect(f"{settings.MEDIA_URL}tts_cache/{f.name}")
    resp["Cache-Control"] = "public, max-age=86400"
    return resp
