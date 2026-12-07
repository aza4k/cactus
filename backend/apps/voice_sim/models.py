import uuid
from django.conf import settings
from django.db import models


class VoiceSimSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="voice_sessions"
    )
    persona_code = models.CharField(max_length=40, default="davron_director")
    language = models.CharField(max_length=4, default="ru")
    transcript_log = models.JSONField(default=list, blank=True)
    tools_triggered = models.JSONField(default=list, blank=True)
    is_breached = models.BooleanField(default=False)
    scam_exposed = models.BooleanField(default=False)
    duration_seconds = models.PositiveIntegerField(default=0)
    xp_awarded = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
