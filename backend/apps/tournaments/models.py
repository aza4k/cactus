import random
import uuid
from django.conf import settings
from django.db import models


def _generate_lobby_code() -> str:
    return f"CCT-{random.randint(1000, 9999)}"


class TournamentLobby(models.Model):
    class Status(models.TextChoices):
        WAITING = "waiting", "Waiting in Lobby"
        ACTIVE = "active", "Arena Active"
        VOTING = "voting", "Emergency Audit Vote"
        COMPLETED = "completed", "Completed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=16, unique=True, default=_generate_lobby_code)
    title = models.CharField(max_length=100, default="Operation: Phantom Invoice")
    host = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="hosted_lobbies"
    )
    max_players = models.PositiveSmallIntegerField(default=5)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.WAITING)
    winner_team = models.CharField(max_length=24, blank=True)  # bank_staff | fraudster
    accused_username = models.CharField(max_length=64, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.code} ({self.status})"


class TournamentParticipant(models.Model):
    lobby = models.ForeignKey(
        TournamentLobby, on_delete=models.CASCADE, related_name="participants"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tournament_entries",
    )
    username = models.CharField(max_length=64)
    is_bot = models.BooleanField(default=False)
    secret_role = models.CharField(max_length=20, default="bank_staff")  # bank_staff | fraudster
    xp_earned = models.PositiveIntegerField(default=0)
    voted_suspect = models.CharField(max_length=64, blank=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("lobby", "username")
        ordering = ["joined_at"]


class TournamentTask(models.Model):
    lobby = models.ForeignKey(TournamentLobby, on_delete=models.CASCADE, related_name="tasks")
    code = models.CharField(max_length=40)
    title_en = models.CharField(max_length=160)
    title_ru = models.CharField(max_length=160)
    title_uz = models.CharField(max_length=160)
    reward_xp = models.PositiveSmallIntegerField(default=35)
    completed_by = models.JSONField(default=list, blank=True)


class TournamentMessage(models.Model):
    lobby = models.ForeignKey(TournamentLobby, on_delete=models.CASCADE, related_name="messages")
    sender_name = models.CharField(max_length=64)
    message_type = models.CharField(max_length=16, default="user")  # user | system | deal
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
