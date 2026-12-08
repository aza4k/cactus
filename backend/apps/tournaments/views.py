from collections import Counter
from datetime import timedelta
import random
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.progression.engine import get_or_create_profile, recalculate_reputation
from .arena_content import (
    build_alibi_for_participant,
    case_evidence,
    cross_examine_reply,
    pick_case,
    system_line,
)
from .models import TournamentLobby, TournamentMessage, TournamentParticipant


# Colleagues who fill empty seats. Shuffled each game so the same names don't always appear.
BOT_NAMES = [
    "Sardor", "Nilufar", "Timur", "Madina", "Jasur", "Dilnoza", "Bekzod", "Shahnoza",
    "Rustam", "Kamola", "Otabek", "Gulnora", "Aziz", "Feruza", "Javlon", "Malika",
]


def serialize_lobby(lobby: TournamentLobby, viewer_username: str = "", lang: str = "ru") -> dict:
    participants = list(lobby.participants.all())
    my_part = next((p for p in participants if p.username == viewer_username), None)
    reveal_roles = lobby.status == TournamentLobby.Status.COMPLETED
    case = pick_case(lobby.title)

    rem_seconds = 0
    if lobby.ends_at and lobby.status in (TournamentLobby.Status.ACTIVE, TournamentLobby.Status.VOTING):
        rem_seconds = max(0, int((lobby.ends_at - timezone.now()).total_seconds()))

    fraudster_p = next((p for p in participants if p.secret_role == "fraudster"), None)

    innocent_idx = 0
    serialized_parts = []
    for p in participants:
        is_f = p.secret_role == "fraudster"
        if lobby.status == TournamentLobby.Status.WAITING:
            alibi = ""
        elif is_f:
            alibi = build_alibi_for_participant(case, p.id or 0, True, lang)
        else:
            alibi = build_alibi_for_participant(case, innocent_idx, False, lang)
            innocent_idx += 1

        serialized_parts.append(
            {
                "username": p.username,
                "is_bot": p.is_bot,
                "has_voted": bool(p.voted_suspect),
                "alibi": alibi,
                "revealed_role": p.secret_role if reveal_roles else None,
            }
        )

    return {
        "id": str(lobby.id),
        "code": lobby.code,
        "case_code": case["code"],
        "case_title": case["title"].get(lang, case["title"]["uz"]),
        "case_incident": case["incident"].get(lang, case["incident"]["uz"]),
        "host_username": lobby.host.username,
        "max_players": lobby.max_players,
        "status": lobby.status,
        "winner_team": lobby.winner_team,
        "accused_username": lobby.accused_username,
        "fraudster_username": fraudster_p.username if (reveal_roles and fraudster_p) else None,
        "remaining_seconds": rem_seconds,
        "my_secret_role": my_part.secret_role if my_part else "bank_staff",
        "participants": serialized_parts,
        "messages": [
            {
                "id": m.id,
                "sender": m.sender_name,
                "type": m.message_type,
                "content": m.content,
                "time": m.created_at.strftime("%H:%M"),
            }
            for m in lobby.messages.all()[max(0, lobby.messages.count() - 40) :]
        ],
    }


def _broadcast_refresh(lobby: TournamentLobby):
    """Notify connected clients to re-fetch in their own active locale (prevents language mixing)."""
    channel_layer = get_channel_layer()
    if channel_layer:
        async_to_sync(channel_layer.group_send)(
            f"lobby_{lobby.code}",
            {"type": "broadcast_lobby", "lobby": {"code": lobby.code, "refresh_needed": True}},
        )


class CreateLobbyView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        lang = request.data.get("language") or request.user.language or "ru"
        # A case this player has not had in their last few games.
        recent = tuple(
            TournamentLobby.objects.filter(participants__user=request.user)
            .order_by("-created_at")
            .values_list("title", flat=True)[:8]
        )
        case = pick_case(exclude=recent)
        lobby = TournamentLobby.objects.create(host=request.user, title=case["code"], max_players=4)
        uname = request.user.display_name or request.user.username
        TournamentParticipant.objects.create(lobby=lobby, user=request.user, username=uname)
        TournamentMessage.objects.create(
            lobby=lobby,
            sender_name="SYSTEM",
            message_type="system",
            content=system_line("room_created", lang, code=lobby.code),
        )
        return Response(
            {"lobby": serialize_lobby(lobby, viewer_username=uname, lang=lang)},
            status=status.HTTP_201_CREATED,
        )


class JoinLobbyView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, code: str):
        lang = request.data.get("language") or request.user.language or "ru"
        lobby = TournamentLobby.objects.filter(code__iexact=code.strip()).first()
        if not lobby:
            return Response({"detail": "Lobby not found."}, status=status.HTTP_404_NOT_FOUND)

        add_bot = bool(request.data.get("add_bot", False))
        if add_bot:
            if lobby.participants.count() >= lobby.max_players:
                return Response({"detail": "Lobby is full."}, status=status.HTTP_400_BAD_REQUEST)
            existing = set(lobby.participants.values_list("username", flat=True))
            avail = [b for b in BOT_NAMES if b not in existing]
            bname = random.choice(avail)
            TournamentParticipant.objects.create(lobby=lobby, username=bname, is_bot=True)
        else:
            uname = request.user.display_name or request.user.username
            if not lobby.participants.filter(username=uname).exists():
                if lobby.participants.count() >= lobby.max_players:
                    return Response({"detail": "Lobby is full."}, status=status.HTTP_400_BAD_REQUEST)
                TournamentParticipant.objects.create(lobby=lobby, user=request.user, username=uname)

        _broadcast_refresh(lobby)
        viewer = request.user.display_name or request.user.username
        return Response({"lobby": serialize_lobby(lobby, viewer_username=viewer, lang=lang)})


class LobbyDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, code: str):
        lang = request.query_params.get("lang") or request.user.language or "ru"
        lobby = TournamentLobby.objects.filter(code__iexact=code.strip()).first()
        if not lobby:
            return Response({"detail": "Lobby not found."}, status=status.HTTP_404_NOT_FOUND)
        viewer = request.user.display_name or request.user.username
        return Response({"lobby": serialize_lobby(lobby, viewer_username=viewer, lang=lang)})


class StartArenaView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, code: str):
        lang = request.data.get("language") or request.user.language or "ru"
        lobby = TournamentLobby.objects.filter(code__iexact=code.strip()).first()
        if not lobby:
            return Response({"detail": "Lobby not found."}, status=status.HTTP_404_NOT_FOUND)

        if lobby.host_id != request.user.id:
            return Response({"detail": "Only the host can start the round."}, status=status.HTTP_403_FORBIDDEN)
        if lobby.status != TournamentLobby.Status.WAITING:
            viewer = request.user.display_name or request.user.username
            return Response({"lobby": serialize_lobby(lobby, viewer_username=viewer, lang=lang)})

        bot_pool = random.sample(BOT_NAMES, len(BOT_NAMES))
        existing = set(lobby.participants.values_list("username", flat=True))
        for bname in bot_pool:
            if lobby.participants.count() >= 4:
                break
            if bname not in existing:
                TournamentParticipant.objects.create(lobby=lobby, username=bname, is_bot=True)

        parts = list(lobby.participants.all())
        bots = [p for p in parts if p.is_bot]
        # In solo quick-match with bots, make one of the 3 suspects the hidden Fraudster
        # so the human player gets a genuine detective deduction experience; in all-human rooms, pick randomly.
        impostor = random.choice(bots) if len(bots) == len(parts) - 1 and bots else random.choice(parts)
        for p in parts:
            p.secret_role = "fraudster" if p.id == impostor.id else "bank_staff"
            p.voted_suspect = ""
            p.xp_earned = 0
            p.save(update_fields=["secret_role", "voted_suspect", "xp_earned"])

        now = timezone.now()
        lobby.status = TournamentLobby.Status.ACTIVE
        lobby.started_at = now
        lobby.ends_at = now + timedelta(minutes=5)
        lobby.save()

        TournamentMessage.objects.create(
            lobby=lobby,
            sender_name="SYSTEM",
            message_type="system",
            content=system_line("match_started", lang),
        )
        _broadcast_refresh(lobby)
        viewer = request.user.display_name or request.user.username
        return Response({"lobby": serialize_lobby(lobby, viewer_username=viewer, lang=lang)})


class ArenaActionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, code: str):
        lang = request.data.get("language") or request.user.language or "ru"
        lobby = TournamentLobby.objects.filter(code__iexact=code.strip()).first()
        if not lobby:
            return Response({"detail": "Lobby not found."}, status=status.HTTP_404_NOT_FOUND)

        uname = request.user.display_name or request.user.username
        part = lobby.participants.filter(username=uname).first()
        action = request.data.get("action")
        extra: dict = {}

        if action == "question_suspect" and part and lobby.status == TournamentLobby.Status.ACTIVE:
            target_name = str(request.data.get("target_username", "")).strip()
            target_p = lobby.participants.filter(username=target_name).first()
            if target_p:
                TournamentMessage.objects.create(
                    lobby=lobby,
                    sender_name="SYSTEM",
                    message_type="system",
                    content=system_line("question_asked", lang, asker=uname, target=target_p.username),
                )
                if target_p.is_bot:
                    fraudster_p = lobby.participants.filter(secret_role="fraudster").first()
                    others = [
                        p.username
                        for p in lobby.participants.exclude(id=target_p.id)
                        if p.username != uname
                    ]
                    other_ref = (
                        fraudster_p.username
                        if (fraudster_p and fraudster_p.id != target_p.id)
                        else (random.choice(others) if others else uname)
                    )
                    reply = cross_examine_reply(
                        target_name=target_p.username,
                        is_fraudster=(target_p.secret_role == "fraudster"),
                        other_name=other_ref,
                        lang=lang,
                        used=set(lobby.messages.values_list("content", flat=True)),
                    )
                    TournamentMessage.objects.create(
                        lobby=lobby, sender_name=target_p.username, content=reply
                    )

        elif action == "inspect_player" and part and lobby.status == TournamentLobby.Status.ACTIVE:
            if part.xp_earned >= 1:
                return Response(
                    {"detail": "Forensic check already used in this round."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            target_name = str(request.data.get("target_username", "")).strip()
            target_p = lobby.participants.filter(username=target_name).first()
            if target_p and target_p.id != part.id:
                part.xp_earned = 1
                part.save(update_fields=["xp_earned"])
                is_dirty = target_p.secret_role == "fraudster"
                clue_text = (
                    case_evidence(pick_case(lobby.title), lang, target_p.username)
                    if is_dirty
                    else system_line("inspect_clean", lang, target=target_p.username)
                )
                extra["inspection_result"] = {
                    "target_username": target_p.username,
                    "suspicious": is_dirty,
                    "clue": clue_text,
                }

        elif action == "chat":
            msg = str(request.data.get("content", "")).strip()
            if msg:
                TournamentMessage.objects.create(lobby=lobby, sender_name=uname, content=msg[:300])
                bots = list(lobby.participants.filter(is_bot=True))
                if bots:
                    responder = random.choice(bots)
                    fraudster_p = lobby.participants.filter(secret_role="fraudster").first()
                    others = [p.username for p in lobby.participants.exclude(id=responder.id)]
                    other_ref = (
                        fraudster_p.username
                        if (fraudster_p and responder.secret_role != "fraudster")
                        else (random.choice(others) if others else uname)
                    )
                    reply = cross_examine_reply(
                        target_name=responder.username,
                        is_fraudster=(responder.secret_role == "fraudster"),
                        other_name=other_ref,
                        lang=lang,
                        used=set(lobby.messages.values_list("content", flat=True)),
                    )
                    TournamentMessage.objects.create(
                        lobby=lobby, sender_name=responder.username, content=reply
                    )

        elif action == "vote_suspect" and part and lobby.status == TournamentLobby.Status.ACTIVE:
            suspect = str(request.data.get("suspect_username", "")).strip()
            part.voted_suspect = suspect
            part.save(update_fields=["voted_suspect"])

            fraudster_p = lobby.participants.filter(secret_role="fraudster").first()
            all_names = [p.username for p in lobby.participants.all()]
            for bp in lobby.participants.filter(is_bot=True, voted_suspect=""):
                if bp.secret_role == "fraudster":
                    others = [n for n in all_names if n != bp.username]
                    bp.voted_suspect = random.choice(others) if others else suspect
                else:
                    # Honest colleagues back up a strong deduction so the player's vote matters
                    bp.voted_suspect = (
                        fraudster_p.username
                        if (fraudster_p and random.random() < 0.75)
                        else suspect
                    )
                bp.save(update_fields=["voted_suspect"])

            votes = [p.voted_suspect for p in lobby.participants.all() if p.voted_suspect]
            if len(votes) >= lobby.participants.count():
                most_common_suspect, _ = Counter(votes).most_common(1)[0]
                lobby.accused_username = most_common_suspect
                lobby.status = TournamentLobby.Status.COMPLETED
                caught_fraudster = fraudster_p and most_common_suspect == fraudster_p.username
                lobby.winner_team = "bank_staff" if caught_fraudster else "fraudster"
                lobby.save()

                for rp in lobby.participants.select_related("user").filter(user__isnull=False):
                    prof = get_or_create_profile(rp.user)
                    prof.community_challenges_completed += 1
                    prof.save(update_fields=["community_challenges_completed"])
                    recalculate_reputation(prof, force=True)

        _broadcast_refresh(lobby)
        lobby_data = serialize_lobby(lobby, viewer_username=uname, lang=lang)
        if "inspection_result" in extra:
            lobby_data["my_inspection"] = extra["inspection_result"]
        return Response({"lobby": lobby_data})
