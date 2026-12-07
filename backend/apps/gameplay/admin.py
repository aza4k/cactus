from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import GameSession, SessionTurn


@admin.register(GameSession)
class GameSessionAdmin(ModelAdmin):
    list_display = (
        "user",
        "template",
        "status",
        "verdict_given",
        "verdict_correct",
        "xp_earned",
        "duration_seconds",
        "started_at",
    )
    list_filter = ("status", "verdict_correct", "is_daily_challenge", "is_replay_practice")
    search_fields = ("user__username", "template__slug")


@admin.register(SessionTurn)
class SessionTurnAdmin(ModelAdmin):
    list_display = ("session", "turn_number", "action_type", "pressure_spike", "created_at")
    list_filter = ("action_type", "pressure_spike")
