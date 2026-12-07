from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import DailyChallenge, DailyCompletion, ScenarioTemplate, Season


@admin.register(ScenarioTemplate)
class ScenarioTemplateAdmin(ModelAdmin):
    list_display = (
        "slug",
        "channel",
        "difficulty",
        "scenario_elo",
        "min_reputation_required",
        "is_real_character",
        "is_boss_scenario",
        "season",
        "is_active",
    )
    list_filter = ("channel", "difficulty", "is_real_character", "is_boss_scenario", "is_active")
    search_fields = ("slug", "counterparty_name", "counterparty_role")


@admin.register(DailyChallenge)
class DailyChallengeAdmin(ModelAdmin):
    list_display = ("challenge_date", "template", "total_completions")


@admin.register(DailyCompletion)
class DailyCompletionAdmin(ModelAdmin):
    list_display = ("user", "daily_challenge", "score", "completed_at")


@admin.register(Season)
class SeasonAdmin(ModelAdmin):
    list_display = ("number", "name", "starts_on", "ends_on")
