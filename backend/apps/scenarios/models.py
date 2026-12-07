import uuid
from django.conf import settings
from django.db import models


class Season(models.Model):
    """GDD: every two-month season releases one Seasonal Final Boss (Reputation 80+)."""

    number = models.PositiveSmallIntegerField(unique=True)
    name = models.CharField(max_length=64)
    starts_on = models.DateField()
    ends_on = models.DateField()

    class Meta:
        ordering = ["number"]

    def __str__(self) -> str:
        return f"Season {self.number:02d} • {self.name}"

    def is_active_on(self, day) -> bool:
        return self.starts_on <= day <= self.ends_on


class ScenarioTemplate(models.Model):
    class Channel(models.TextChoices):
        PHISHING = "phishing", "Corporate Email / Phishing"
        PHONE_CALL = "phone_call", "Phone Call / Vishing"
        TRANSACTION = "transaction", "Bank Wire / Transaction"
        DOCUMENT = "document", "Document / Invoice Forensics"

    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"
        EXPERT = "expert", "Expert (Rep 50+)"
        BOSS = "boss", "Seasonal Final Boss (Rep 80+)"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=80, unique=True)
    channel = models.CharField(max_length=24, choices=Channel.choices)
    difficulty = models.CharField(max_length=16, choices=Difficulty.choices, default=Difficulty.EASY)
    scenario_elo = models.IntegerField(default=800)
    min_reputation_required = models.PositiveSmallIntegerField(default=0)
    is_boss_scenario = models.BooleanField(default=False)
    season_tag = models.CharField(max_length=32, blank=True)
    season = models.ForeignKey(
        Season, on_delete=models.SET_NULL, null=True, blank=True, related_name="boss_templates"
    )

    # content gates: Reputation 50+ unlocks Expert, 80+ unlocks the seasonal boss.
    DIFFICULTY_REPUTATION_GATES = {"expert": 50, "boss": 80}

    @property
    def required_reputation(self) -> int:
        """Effective gate: the stored minimum, but never below the GDD gate for the difficulty."""
        return max(
            self.min_reputation_required,
            self.DIFFICULTY_REPUTATION_GATES.get(self.difficulty, 0),
        )

    def boss_available_on(self, day) -> bool:
        """Seasonal bosses are playable only while their season is running."""
        if not self.is_boss_scenario:
            return True
        return bool(self.season and self.season.is_active_on(day))

    is_real_character = models.BooleanField(default=False)
    counterparty_name = models.CharField(max_length=120)
    counterparty_role = models.CharField(max_length=120)
    primary_tactic_code = models.CharField(max_length=48, default="urgency_authority")
    uses_urgency = models.BooleanField(default=True)
    uses_authority = models.BooleanField(default=False)
    avg_completion_seconds = models.PositiveIntegerField(default=180)
    time_limit_seconds = models.PositiveIntegerField(default=150)
    attention_sector = models.CharField(max_length=64, default="header")  # For Awareness Lv.30

    # Localized content: { "uz": {...}, "ru": {...}, "en": {...} }
    # Includes title, briefing, profiler_note (Intuition Lv.50), gut_signal (Intuition Lv.10),
    # workspace_artifact (email headers / wire fields / document sections / call caller_id),
    # clues: [{ "id": "c1", "subtle": false, "zone": "header", "text": "..." }],
    # verification_tools: [{ "code": "verify_domain", "label": "...", "result": "...", "reveals_clue_id": "c1" }],
    # stages: [{ "incoming": "...", "pressure_level": 1, "choices": [...], "reply_real": "...", "reply_fake": "...", "reveals_clue_id": "c2" }]
    translations = models.JSONField(default=dict)
    ai_system_prompt = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["min_reputation_required", "scenario_elo"]

    def __str__(self) -> str:
        title = self.translations.get("en", {}).get("title", self.slug)
        return f"[{self.channel.upper()} • {self.difficulty.upper()}] {title}"


class DailyChallenge(models.Model):
    challenge_date = models.DateField(primary_key=True)
    template = models.ForeignKey(
        ScenarioTemplate, on_delete=models.CASCADE, related_name="daily_appearances"
    )
    total_completions = models.PositiveIntegerField(default=0)
    avg_score = models.FloatField(default=0.0)

    class Meta:
        ordering = ["-challenge_date"]

    def __str__(self) -> str:
        return f"{self.challenge_date} -> {self.template.slug}"


class DailyCompletion(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="daily_completions"
    )
    daily_challenge = models.ForeignKey(
        DailyChallenge, on_delete=models.CASCADE, related_name="completions"
    )
    score = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "daily_challenge")
