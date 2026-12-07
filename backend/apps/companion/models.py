import uuid

from django.conf import settings
from django.db import models


class CompanionMessage(models.Model):
    """One line of the player's chat with their Cactus companion."""

    class Role(models.TextChoices):
        USER = "user", "User"
        PET = "pet", "Cactus"

    class Mode(models.TextChoices):
        CHAT = "chat", "Chat"
        CHECK = "check", "Message check"
        IMAGE = "image", "Screenshot check"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="companion_messages"
    )
    role = models.CharField(max_length=8, choices=Role.choices)
    mode = models.CharField(max_length=8, choices=Mode.choices, default=Mode.CHAT)
    text = models.TextField()
    # For "check" replies: {"verdict": "scam|suspicious|safe", "red_flags": [...], "advice": "..."}
    analysis = models.JSONField(null=True, blank=True)
    level = models.PositiveSmallIntegerField(default=0)
    # "Clear chat" hides lines instead of deleting them, so today's message budget stays honest.
    hidden = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["user", "created_at"])]

    def __str__(self):
        return f"{self.user_id} {self.role}: {self.text[:40]}"


class CompanionState(models.Model):
    """Cactus energy: the fuel the companion AI spends on every answer.

    Solving cases (correct verdicts) recharges it; it also refills slowly over time.
    Regeneration is computed lazily on read (see energy.py)."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="companion_state"
    )
    energy = models.PositiveIntegerField(default=60)
    regen_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_id} energy={self.energy}"
