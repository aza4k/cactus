import uuid
from django.conf import settings
from django.db import models


class PlayerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    # Layer 1: XP, 100 Levels, Glicko ELO & Placement
    total_xp = models.PositiveIntegerField(default=0)
    current_level = models.PositiveSmallIntegerField(default=1)
    elo = models.IntegerField(default=800)
    placement_completed_questions = models.BooleanField(default=False)
    placement_games_played = models.PositiveSmallIntegerField(default=0)

    total_games = models.PositiveIntegerField(default=0)
    correct_verdicts = models.PositiveIntegerField(default=0)
    accuracy_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    current_streak = models.PositiveSmallIntegerField(default=0)
    best_streak = models.PositiveSmallIntegerField(default=0)
    last_played_date = models.DateField(null=True, blank=True)

    # Layer 2: Character Stats (0 - 50)
    awareness = models.PositiveSmallIntegerField(default=4)
    intuition = models.PositiveSmallIntegerField(default=4)
    speed = models.PositiveSmallIntegerField(default=4)
    resilience = models.PositiveSmallIntegerField(default=4)
    eagle_eye_last_used_date = models.DateField(null=True, blank=True)

    # Layer 3: City Reputation (0 - 100)
    reputation = models.PositiveSmallIntegerField(default=12)
    reputation_factors = models.JSONField(default=dict, blank=True)
    reputation_updated_at = models.DateTimeField(null=True, blank=True)
    hall_of_fame_unlocked = models.BooleanField(default=False)
    hall_of_fame_date = models.DateTimeField(null=True, blank=True)
    hall_of_fame_certificate_id = models.CharField(max_length=40, blank=True)
    # "The Untouchable" synergy (all 4 stats = 50): permanent Hall of Fame listing,
    # kept separate from Reputation 100 so it never grants the Mythic achievement or crown tier.
    untouchable_date = models.DateTimeField(null=True, blank=True)

    # Layer 7 Tracking Counters
    perfect_clue_streak = models.PositiveSmallIntegerField(default=0)
    urgency_wins_count = models.PositiveIntegerField(default=0)
    tactic_counts = models.JSONField(default=dict, blank=True)
    consecutive_perfect_days = models.PositiveSmallIntegerField(default=0)
    last_perfect_date = models.DateField(null=True, blank=True)
    had_mistake_today = models.BooleanField(default=False)
    consecutive_boss_wins = models.PositiveSmallIntegerField(default=0)  # consecutive *seasons* won
    last_boss_season_won = models.PositiveSmallIntegerField(null=True, blank=True)
    # Teammate notifications: events after this moment are "unread"
    notifications_seen_at = models.DateTimeField(null=True, blank=True)
    total_clues_found = models.PositiveIntegerField(default=0)
    total_clues_available = models.PositiveIntegerField(default=0)
    community_challenges_completed = models.PositiveIntegerField(default=0)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-reputation", "-total_xp"]

    def __str__(self) -> str:
        return f"{self.user.username} • Lv.{self.current_level} • Rep {self.reputation}"


class StatContributionLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="stat_logs"
    )
    session_id = models.UUIDField(null=True, blank=True)
    stat_name = models.CharField(max_length=20)  # awareness | intuition | speed | resilience
    delta = models.SmallIntegerField()
    reason_en = models.CharField(max_length=220)
    reason_ru = models.CharField(max_length=220)
    reason_uz = models.CharField(max_length=220)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Achievement(models.Model):
    class Rarity(models.TextChoices):
        COMMON = "common", "Common"
        UNCOMMON = "uncommon", "Uncommon"
        RARE = "rare", "Rare"
        EPIC = "epic", "Epic"
        LEGENDARY = "legendary", "Legendary"
        MYTHIC = "mythic", "Mythic"

    code = models.SlugField(max_length=48, unique=True)
    short_tag = models.CharField(max_length=8)
    rarity = models.CharField(max_length=16, choices=Rarity.choices)
    display_order = models.PositiveSmallIntegerField(default=1)
    baseline_pct = models.FloatField(default=25.0)
    translations = models.JSONField(default=dict)

    class Meta:
        ordering = ["display_order"]

    def __str__(self) -> str:
        name = self.translations.get("en", {}).get("name", self.code)
        return f"[{self.rarity.upper()}] {name}"


class UserAchievement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="earned_achievements"
    )
    achievement = models.ForeignKey(
        Achievement, on_delete=models.CASCADE, related_name="earners"
    )
    earned_at = models.DateTimeField(auto_now_add=True)
    story_context = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = ("user", "achievement")
        ordering = ["-earned_at"]

    def __str__(self) -> str:
        return f"{self.user.username} -> {self.achievement.code}"


class CityActivity(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="city_activities"
    )
    organization = models.ForeignKey(
        "accounts.Organization",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activity_feed",
    )
    event_type = models.CharField(max_length=32)  # high_rep_case | achievement | hall_of_fame | boss_slain
    headline_en = models.CharField(max_length=240)
    headline_ru = models.CharField(max_length=240)
    headline_uz = models.CharField(max_length=240)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
