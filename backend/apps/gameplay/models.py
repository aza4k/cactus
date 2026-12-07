import uuid
from django.conf import settings
from django.db import models


class GameSession(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"
        ABANDONED = "abandoned", "Abandoned"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="game_sessions"
    )
    template = models.ForeignKey(
        "scenarios.ScenarioTemplate", on_delete=models.CASCADE, related_name="sessions"
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)
    is_daily_challenge = models.BooleanField(default=False)
    is_replay_practice = models.BooleanField(default=False)  # Detective Mode Synergy
    scenario_elo = models.IntegerField(default=800)

    # Active session tracking
    stage_index = models.PositiveSmallIntegerField(default=0)
    clues_spotted = models.JSONField(default=list, blank=True)  # list of clue IDs
    # Clues the player found unprompted (tapped hotspots) - only these grow Awareness ()
    clues_self_found = models.JSONField(default=list, blank=True)
    tools_used = models.JSONField(default=list, blank=True)  # list of tool codes
    early_predicted_tactic = models.CharField(max_length=48, blank=True)  # Intuition growth!
    resisted_pressure_count = models.PositiveSmallIntegerField(default=0)  # Resilience growth!
    # low-reputation fraudsters give up easily; once they do, the line is closed
    counterparty_gave_up = models.BooleanField(default=False)

    # Perk usage flags within session
    used_sixth_sense = models.BooleanField(default=False)
    used_quick_verify = models.BooleanField(default=False)
    used_eagle_eye = models.BooleanField(default=False)

    # Verdict & Outcome
    verdict_given = models.CharField(max_length=24, blank=True)  # real_employee | fraudster
    tactic_selected = models.CharField(max_length=48, blank=True)
    verdict_correct = models.BooleanField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField(default=0)
    score_total = models.PositiveIntegerField(default=0)
    xp_earned = models.PositiveIntegerField(default=0)
    elo_before = models.IntegerField(default=800)
    elo_after = models.IntegerField(default=800)
    score_breakdown = models.JSONField(default=dict, blank=True)
    stat_gains = models.JSONField(default=dict, blank=True)
    debrief_summary = models.TextField(blank=True)

    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self) -> str:
        return f"{self.user.username} • {self.template.slug} ({self.status})"


class SessionTurn(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name="turns")
    turn_number = models.PositiveSmallIntegerField()
    # choice | text | tool | system (opening message) | ended (line closed after the fraudster gave up)
    action_type = models.CharField(max_length=16, default="choice")
    player_input = models.TextField()
    counterparty_reply = models.TextField()
    revealed_clue_id = models.CharField(max_length=32, blank=True)
    pressure_spike = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["turn_number"]
        unique_together = ("session", "turn_number")
