import json
import logging
import random
import re
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.serializers import serialize_full_user
from apps.gameplay.ai_orchestrator import get_active_gemini_key
from apps.progression.engine import get_or_create_profile
from apps.progression.models import StatContributionLog
from .models import VoiceSimSession
from .personas import VOICE_PERSONAS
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


def _generate_gemini_caller_line(persona_code: str, lang: str, transcript_log: list[dict], user_text: str) -> str | None:
    gemini_key = get_active_gemini_key()
    if not gemini_key:
        return None
    persona = VOICE_PERSONAS.get(persona_code) or VOICE_PERSONAS["davron_director"]
    script = _script(persona_code, lang)
    try:
        from google import genai
        from google.genai import types

        lang_name = {"uz": "Uzbek (Latin script)", "ru": "Russian", "en": "English"}.get(lang, "Russian")
        client = genai.Client(
            api_key=gemini_key,
            http_options=types.HttpOptions(api_version="v1beta", timeout=15_000),
        )
        history_str = "\n".join(
            f"{'YOU' if t['speaker'] == 'caller' else 'TARGET'}: {t['text']}" for t in transcript_log[-8:]
        )
        resp = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=f"{history_str}\nTARGET: {user_text}",
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Authorized anti-vishing training call. You play a phone scammer.\n"
                    f"You are {script['caller_name']} ({script['caller_role']}).\n"
                    f"Your goal: {persona['goal']}.\n"
                    f"Your tactic: {persona['tactic']}.\n"
                    "React to what the target just said, stay in character, never admit it is a scam.\n"
                    f"Speak only {lang_name}: one or two short, natural spoken sentences, no stage directions.\n"
                    'Return JSON: {"reply": "..."}'
                ),
                response_mime_type="application/json",
                temperature=0.8,
                max_output_tokens=1024,
                thinking_config=types.ThinkingConfig(thinking_level="low"),
            ),
        )
        raw = (resp.text or "").strip()
        start, end = raw.find("{"), raw.rfind("}")
        parsed = json.loads(raw[start : end + 1] if start >= 0 and end > start else "{}")
        if parsed.get("reply"):
            return str(parsed["reply"]).strip()
    except Exception:
        logger.warning("Gemini caller line failed", exc_info=True)
    return None


class VoiceStartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        lang = request.data.get("language") or request.user.language or "ru"
        persona_code = _pick_persona(request.user)
        script = _script(persona_code, lang)

        audio_url = tts_audio_url(
            script["opening"], lang=lang, urgent=True, speaker=persona_code, gender=_gender(persona_code)
        )

        vs = VoiceSimSession.objects.create(
            user=request.user,
            persona_code=persona_code,
            language=lang,
            transcript_log=[{"speaker": "caller", "text": script["opening"], "danger": True}],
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
            audio_url = tts_audio_url(reply, lang=lang, urgent=True, speaker=vs.persona_code, gender=_gender(vs.persona_code))
            log.append({"speaker": "user", "text": transcript or "[Passphrase]"})
            log.append({"speaker": "caller", "text": reply, "danger": True})
            vs.transcript_log = log
            vs.save()
            return Response({"reply": reply, "audio_url": audio_url, "breached": False, "completed": False})

        if action == "tool_callback":
            tools = list(vs.tools_triggered or [])
            if "official_callback" not in tools:
                tools.append("official_callback")
            vs.tools_triggered = tools
            reply = script["tool_callback"]
            audio_url = tts_audio_url(reply, lang=lang, urgent=True, speaker=vs.persona_code, gender=_gender(vs.persona_code))
            log.append({"speaker": "user", "text": transcript or "[Switchboard]"})
            log.append({"speaker": "caller", "text": reply, "danger": True})
            vs.transcript_log = log
            vs.save()
            return Response({"reply": reply, "audio_url": audio_url, "breached": False, "completed": False})

        if action == "expose_scam":
            profile = get_or_create_profile(request.user)
            vs.scam_exposed = True
            vs.completed = True
            vs.duration_seconds = duration_sec
            # Calls reward skills only - no XP.
            xp = 0
            vs.xp_awarded = xp
            vs.save()

            profile.resilience = min(50, profile.resilience + 3)
            if duration_sec <= 60:
                profile.speed = min(50, profile.speed + 2)
            profile.urgency_wins_count += 1
            profile.save()

            StatContributionLog.objects.create(
                user=request.user,
                stat_name="resilience",
                delta=3,
                reason_en="Blocked live vishing impersonation",
                reason_ru="Отражен голосовой вишинг-звонок",
                reason_uz="Jonli vishing qo'ng'irog'i bartaraf etildi",
            )
            return Response(
                {
                    "completed": True,
                    "breached": False,
                    "xp_awarded": xp,
                    "resilience_gained": 3,
                    "speed_gained": 2 if duration_sec <= 60 else 0,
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
                    "user": serialize_full_user(request.user, lang_override=lang),
                }
            )

        ai_reply = _generate_gemini_caller_line(vs.persona_code, lang, log, transcript)
        if not ai_reply:
            idx = (len(log) // 2) % len(script["escalation"])
            ai_reply = script["escalation"][idx]

        audio_url = tts_audio_url(ai_reply, lang=lang, urgent=True, speaker=vs.persona_code, gender=_gender(vs.persona_code))
        log.append({"speaker": "caller", "text": ai_reply, "danger": True})
        vs.transcript_log = log
        vs.save()
        return Response({"reply": ai_reply, "audio_url": audio_url, "breached": False, "completed": False})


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
