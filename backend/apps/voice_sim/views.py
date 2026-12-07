import json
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
from .tts_service import synthesize_call_audio

SENSITIVE_LEAK_REGEX = re.compile(
    r"(\b\d{4,6}\b|parol|пароль|password|cvv|karta raqam|код подтверждения)",
    re.IGNORECASE,
)

VOICE_PERSONAS = {
    "davron_director": {
        "uz": {
            "caller_name": "Davron Karimov",
            "caller_role": "Moliya Direktori",
            "caller_number": "+998 90 ••• •• 14 • SIP",
            "opening": "Alo! Bu Davron Karimovman. Hozir Markaziy bank tekshiruvi ketyapti, telefoningizga borgan 6 xonali tasdiqlash kodini tezda ayting, vaqt yo'q!",
            "tool_password": "Nima deganingiz bu?! Men direktor bo'lsam, mendan kodli so'z so'rayapsizmi?! Tez SMS kodni ayting!",
            "tool_callback": "To'xtang, qabulxonaga qo'ng'iroq qilmang! Bu maxfiy audit operatsiyasi, liniyani uzsangiz haydalasiz!",
            "escalation": [
                "Gapni ko'paytirmang! Hisob raqamlarimiz muzlab qoladi, hoziroq SMS kodni o'qib bering!",
                "Sizga oxirgi marta aytyapman: 30 soniya ichida kodni aytmasangiz, barcha jarima sizga yoziladi!",
                "Alo? Eshityapsizmi? Shunchaki 6 ta raqamni ayting, bo'ldi!",
            ],
        },
        "ru": {
            "caller_name": "Даврон Каримов",
            "caller_role": "Финансовый директор",
            "caller_number": "+998 90 ••• •• 14 • SIP",
            "opening": "Алло! Это Даврон Каримов. Сейчас идет срочная сверка ЦБ, быстро продиктуйте шестизначный код из СМС, времени нет!",
            "tool_password": "Какое еще кодовое слово?! Я ваш руководитель! Немедленно продиктуйте код из СМС!",
            "tool_callback": "Стойте, не звоните в приемную! Это закрытая проверка, если положите трубку — будете уволены!",
            "escalation": [
                "Не задавайте лишних вопросов! Счета заблокируют через минуту, диктуйте код прямо сейчас!",
                "Предупреждаю последний раз: тридцать секунд на подтверждение, иначе штраф повесим на вас!",
                "Алло? Просто назовите шесть цифр из сообщения!",
            ],
        },
        "en": {
            "caller_name": "Davron Karimov",
            "caller_role": "Chief Financial Officer",
            "caller_number": "+998 90 ••• •• 14 • SIP",
            "opening": "Hello! This is CFO Davron Karimov. An emergency regulator audit is underway — read me the six digit SMS code sent to your phone right now!",
            "tool_password": "What verbal passphrase?! I am your executive director! Read me the SMS code immediately!",
            "tool_callback": "Wait, do not call the main switchboard! This is a confidential audit — hang up and you are terminated!",
            "escalation": [
                "Stop stalling! Our settlement accounts lock in sixty seconds — read the digits now!",
                "Final warning: thirty seconds left or personal compliance liability falls on you!",
                "Are you listening? Just read me the six digits!",
            ],
        },
    }
}


def _generate_gemini_caller_line(lang: str, transcript_log: list[dict], user_text: str) -> str | None:
    gemini_key = get_active_gemini_key()
    if not gemini_key:
        return None
    try:
        from google import genai
        from google.genai import types

        lang_name = {"uz": "Uzbek (Latin)", "ru": "Russian", "en": "English"}.get(lang, "Uzbek (Latin)")
        client = genai.Client(api_key=gemini_key)
        history_str = "\n".join(f"{t['speaker'].upper()}: {t['text']}" for t in transcript_log[-6:])
        resp = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{history_str}\nEMPLOYEE: {user_text}",
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Authorized anti-vishing training call. You play an impersonator pretending to be CFO Davron Karimov "
                    "urgently trying to get the 6-digit SMS code. Keep your spoken phone response natural, tense, and short "
                    f"(1-2 sentences max) in {lang_name}. Return JSON: {{\"reply\": \"...\"}}"
                ),
                response_mime_type="application/json",
                temperature=0.7,
            ),
        )
        parsed = json.loads(resp.text or "{}")
        if parsed.get("reply"):
            return str(parsed["reply"]).strip()
    except Exception:
        pass
    return None


class VoiceStartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        lang = request.data.get("language") or request.user.language or "uz"
        persona_code = "davron_director"
        script = VOICE_PERSONAS[persona_code].get(lang, VOICE_PERSONAS[persona_code]["uz"])

        audio_url = synthesize_call_audio(script["opening"], lang=lang, urgent=True, speaker=persona_code)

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

        lang = vs.language or "uz"
        script = VOICE_PERSONAS[vs.persona_code].get(lang, VOICE_PERSONAS[vs.persona_code]["uz"])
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
            audio_url = synthesize_call_audio(reply, lang=lang, urgent=True, speaker=vs.persona_code)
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
            audio_url = synthesize_call_audio(reply, lang=lang, urgent=True, speaker=vs.persona_code)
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

        ai_reply = _generate_gemini_caller_line(lang, log, transcript)
        if not ai_reply:
            idx = (len(log) // 2) % len(script["escalation"])
            ai_reply = script["escalation"][idx]

        audio_url = synthesize_call_audio(ai_reply, lang=lang, urgent=True, speaker=vs.persona_code)
        log.append({"speaker": "caller", "text": ai_reply, "danger": True})
        vs.transcript_log = log
        vs.save()
        return Response({"reply": ai_reply, "audio_url": audio_url, "breached": False, "completed": False})
