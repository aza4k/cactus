import base64
import binascii
import json
import logging

from asgiref.sync import sync_to_async
from django.http import StreamingHttpResponse

from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.progression.engine import get_or_create_profile
from apps.voice_sim.tts_service import tts_audio_url

from . import energy as pet_energy
from .ai import FALLBACK, detect_lang, generate_reply, stream_chat_reply
from .models import CompanionMessage
from .tiers import level_for, next_level, public_levels

MAX_TEXT = 2000
MAX_IMAGE_BYTES = 4 * 1024 * 1024
IMAGE_MIMES = {"image/png", "image/jpeg", "image/webp"}
MODE_ABILITY = {"chat": "chat", "check": "check", "image": "image"}
logger = logging.getLogger(__name__)
_END = object()


def _lang(request) -> str:
    lang = request.data.get("language") if request.method == "POST" else request.query_params.get("lang")
    lang = lang or getattr(request.user, "language", "") or "ru"
    return lang if lang in ("uz", "ru", "en") else "ru"


def _used_today(user) -> int:
    start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    return CompanionMessage.objects.filter(
        user=user, role=CompanionMessage.Role.USER, created_at__gte=start
    ).count()


def _serialize(m: CompanionMessage) -> dict:
    return {
        "id": str(m.id),
        "role": m.role,
        "mode": m.mode,
        "text": m.text,
        "analysis": m.analysis,
        "created_at": m.created_at.isoformat(),
    }


def _state(user, profile) -> dict:
    lvl = level_for(profile.reputation, profile.hall_of_fame_unlocked)
    nxt = next_level(lvl["level"])
    tank = pet_energy.get_state(user, lvl["level"])
    return {
        **pet_energy.public_state(tank, lvl["level"]),
        "level": lvl["level"],
        "abilities": lvl["abilities"],
        "daily_limit": lvl["daily_limit"],
        "used_today": _used_today(user),
        "reputation": profile.reputation,
        "next_level": nxt["level"] if nxt else None,
        "next_level_rep": nxt["min_rep"] if nxt else None,
        "levels": public_levels(),
    }


class CompanionView(APIView):
    """Companion state (level, abilities, budget) and recent chat history."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = get_or_create_profile(request.user)
        recent = list(
            CompanionMessage.objects.filter(user=request.user, hidden=False).order_by("-created_at")[:40]
        )[::-1]
        return Response({**_state(request.user, profile), "messages": [_serialize(m) for m in recent]})


class CompanionChatView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        profile = get_or_create_profile(user)
        lvl = level_for(profile.reputation, profile.hall_of_fame_unlocked)
        lang = _lang(request)

        if lvl["level"] == 0:
            return Response(
                {"detail": "locked", "next_level_rep": next_level(0)["min_rep"]},
                status=status.HTTP_403_FORBIDDEN,
            )

        mode = str(request.data.get("mode", "chat"))
        if mode not in MODE_ABILITY:
            return Response({"detail": "bad_mode"}, status=status.HTTP_400_BAD_REQUEST)
        if MODE_ABILITY[mode] not in lvl["abilities"]:
            return Response({"detail": "ability_locked", "mode": mode}, status=status.HTTP_403_FORBIDDEN)

        text = str(request.data.get("text", "")).strip()[:MAX_TEXT]
        image = None
        if mode == "image":
            mime = str(request.data.get("image_mime", "image/jpeg")).lower()
            try:
                data = base64.b64decode(str(request.data.get("image_base64", "")), validate=True)
            except (binascii.Error, ValueError):
                data = b""
            if mime not in IMAGE_MIMES or not data or len(data) > MAX_IMAGE_BYTES:
                return Response({"detail": "bad_image"}, status=status.HTTP_400_BAD_REQUEST)
            image = (data, mime)
        elif not text:
            return Response({"detail": "empty"}, status=status.HTTP_400_BAD_REQUEST)

        used = _used_today(user)
        if used >= lvl["daily_limit"]:
            return Response(
                {"detail": "daily_limit", "daily_limit": lvl["daily_limit"]},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        want_voice = "voice" in lvl["abilities"] and request.data.get("voice") in (True, "true", "1", 1)
        cost = pet_energy.message_cost(lvl["level"], mode, voice=want_voice)
        tank = pet_energy.spend(user, lvl["level"], cost)
        if tank is None:
            current = pet_energy.get_state(user, lvl["level"])
            return Response(
                {
                    "detail": "no_energy",
                    "cost": cost,
                    **pet_energy.public_state(current, lvl["level"]),
                },
                status=status.HTTP_409_CONFLICT,
            )

        # Answer in the language the player wrote in; screenshots use the app language.
        reply_lang = detect_lang(text, default=lang) if text and mode != "image" else lang

        history = [
            (m.role, m.text)
            for m in CompanionMessage.objects.filter(
                user=user, mode=CompanionMessage.Mode.CHAT, hidden=False
            ).order_by(
                "-created_at"
            )[:10]
        ][::-1]

        user_msg = CompanionMessage.objects.create(
            user=user, role=CompanionMessage.Role.USER, mode=mode, text=text or "📷", level=lvl["level"]
        )
        if mode == "chat" and request.data.get("stream") in (True, "true", "1", 1):
            return _stream_response(
                user=user,
                profile=profile,
                lvl=lvl,
                reply_lang=reply_lang,
                text=text,
                history=history,
                user_msg=user_msg,
                cost=cost,
                want_voice=want_voice,
                used=used,
            )

        reply, analysis = generate_reply(
            lang=reply_lang, level=lvl, profile=profile, mode=mode, text=text, history=history, image=image
        )
        pet_msg = CompanionMessage.objects.create(
            user=user,
            role=CompanionMessage.Role.PET,
            mode=mode,
            text=reply,
            analysis=analysis,
            level=lvl["level"],
        )

        if analysis is None and reply in FALLBACK.values():
            pet_energy.refund(user, cost, lvl["level"])
            cost = 0
            want_voice = False

        audio_url = None
        if want_voice:
            spoken = reply
            if analysis:
                spoken = " ".join([*analysis["red_flags"], analysis["advice"]])
            audio_url = tts_audio_url(
                spoken[:600], lang=reply_lang, gender="female", urgent=False, speaker="cactus_pet"
            )

        return Response(
            {
                "user_message": _serialize(user_msg),
                "message": _serialize(pet_msg),
                "audio_url": audio_url,
                "used_today": used + 1,
                "daily_limit": lvl["daily_limit"],
                "energy_spent": cost,
                **pet_energy.public_state(pet_energy.get_state(user, lvl["level"]), lvl["level"]),
            }
        )


def _finish_stream(*, user, lvl, reply_lang, reply, failed, user_msg, cost, want_voice, used) -> dict:
    """Saves the streamed reply and builds the same payload as the non-streaming answer."""
    if failed:
        reply = FALLBACK.get(reply_lang, FALLBACK["ru"])
        pet_energy.refund(user, cost, lvl["level"])
        cost = 0
        want_voice = False
    pet_msg = CompanionMessage.objects.create(
        user=user,
        role=CompanionMessage.Role.PET,
        mode="chat",
        text=reply[:2000],
        level=lvl["level"],
    )
    audio_url = None
    if want_voice:
        audio_url = tts_audio_url(
            reply[:600], lang=reply_lang, gender="female", urgent=False, speaker="cactus_pet"
        )
    return {
        "type": "done",
        "user_message": _serialize(user_msg),
        "message": _serialize(pet_msg),
        "audio_url": audio_url,
        "used_today": used + 1,
        "daily_limit": lvl["daily_limit"],
        "energy_spent": cost,
        **pet_energy.public_state(pet_energy.get_state(user, lvl["level"]), lvl["level"]),
    }


def _stream_response(*, user, profile, lvl, reply_lang, text, history, user_msg, cost, want_voice, used):
    """NDJSON stream: {"type":"delta","text":...} lines while Gemini writes, then one "done" line."""

    def _next(it):
        try:
            return next(it)
        except StopIteration:
            return _END

    async def events():
        pieces: list[str] = []
        failed = False
        try:
            it = stream_chat_reply(
                lang=reply_lang, level=lvl, profile=profile, text=text, history=history
            )
            while True:
                piece = await sync_to_async(_next, thread_sensitive=False)(it)
                if piece is _END:
                    break
                pieces.append(piece)
                yield json.dumps({"type": "delta", "text": piece}, ensure_ascii=False) + "\n"
        except Exception:
            logger.warning("Companion stream failed", exc_info=True)
            failed = True
        reply = "".join(pieces).strip()
        if not reply:
            failed = True
        if failed and pieces:
            # Part of the answer already reached the player: keep it rather than swap in the fallback.
            failed = False
        done = await sync_to_async(_finish_stream)(
            user=user,
            lvl=lvl,
            reply_lang=reply_lang,
            reply=reply,
            failed=failed,
            user_msg=user_msg,
            cost=cost,
            want_voice=want_voice,
            used=used,
        )
        yield json.dumps(done, ensure_ascii=False) + "\n"

    response = StreamingHttpResponse(events(), content_type="application/x-ndjson; charset=utf-8")
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response


class CompanionClearView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        CompanionMessage.objects.filter(user=request.user, hidden=False).update(hidden=True)
        return Response({"cleared": True})
