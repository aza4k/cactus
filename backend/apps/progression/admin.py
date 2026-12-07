from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import Achievement, CityActivity, PlayerProfile, StatContributionLog, UserAchievement


@admin.register(PlayerProfile)
class PlayerProfileAdmin(ModelAdmin):
    list_display = (
        "user",
        "reputation_badge",
        "current_level",
        "elo",
        "accuracy_pct",
        "awareness",
        "intuition",
        "speed",
        "resilience",
        "hall_of_fame_unlocked",
    )
    list_filter = ("hall_of_fame_unlocked", "user__organization")
    search_fields = ("user__username", "user__display_name", "user__email")

    @display(description="City Reputation", ordering="reputation")
    def reputation_badge(self, obj: PlayerProfile) -> str:
        return f"{obj.reputation} / 100"


@admin.register(Achievement)
class AchievementAdmin(ModelAdmin):
    list_display = ("display_order", "code", "short_tag", "rarity", "baseline_pct")
    list_filter = ("rarity",)
    search_fields = ("code", "short_tag")


@admin.register(UserAchievement)
class UserAchievementAdmin(ModelAdmin):
    list_display = ("user", "achievement", "earned_at")
    list_filter = ("achievement__rarity", "achievement")
    search_fields = ("user__username", "achievement__code")


@admin.register(StatContributionLog)
class StatContributionLogAdmin(ModelAdmin):
    list_display = ("user", "stat_name", "delta", "reason_en", "created_at")
    list_filter = ("stat_name",)


@admin.register(CityActivity)
class CityActivityAdmin(ModelAdmin):
    list_display = ("user", "organization", "event_type", "headline_en", "created_at")
    list_filter = ("event_type", "organization")
