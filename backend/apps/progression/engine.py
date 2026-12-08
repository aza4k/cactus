"""
Core GDD Progression Engine:
- Level & Glicko ELO computation
- Layer 2: RPG Stat growth, Active Perks, and 5 Synergies
- Layer 3: 5-Factor Weighted City Reputation (0-100) + Hall of Fame permanence
- Layer 7: 11 Story Achievements & City Activity Feed triggers
"""
from datetime import timedelta
import math
import secrets
from django.db.models import Avg, Count, Max, Q
from django.utils import timezone

from .constants import (
    EPOCHS,
    LEVEL_THRESHOLDS,
    REPUTATION_TIERS,
    STAT_PERK_DEFINITIONS,
    SYNERGY_DEFINITIONS,
)
from .models import Achievement, CityActivity, PlayerProfile, UserAchievement


def get_or_create_profile(user) -> PlayerProfile:
    profile, _ = PlayerProfile.objects.get_or_create(user=user)
    return profile


def compute_level_info(total_xp: int) -> dict:
    current = LEVEL_THRESHOLDS[0]
    next_entry = LEVEL_THRESHOLDS[1]
    for idx, entry in enumerate(LEVEL_THRESHOLDS):
        if total_xp >= entry["cumulative_xp"]:
            current = entry
            next_entry = LEVEL_THRESHOLDS[min(idx + 1, len(LEVEL_THRESHOLDS) - 1)]
        else:
            break

    lvl = current["level"]
    epoch = next((e for e in EPOCHS if e["min_level"] <= lvl <= e["max_level"]), EPOCHS[0])
    if lvl >= 100:
        xp_into = 0
        xp_needed = 0
        progress = 1.0
    else:
        xp_into = total_xp - current["cumulative_xp"]
        xp_needed = max(1, next_entry["cumulative_xp"] - current["cumulative_xp"])
        progress = min(1.0, round(xp_into / xp_needed, 3))

    return {
        "level": lvl,
        "epoch": epoch["epoch"],
        "epoch_name": {"en": epoch["en"], "ru": epoch["ru"], "uz": epoch["uz"]},
        "xp_into_level": xp_into,
        "xp_needed_for_next": xp_needed,
        "level_progress": progress,
    }


def compute_k_factor(level: int, placement_games: int) -> int:
    if placement_games < 5 or level <= 5:
        return 80
    if level <= 20:
        return 40
    if level <= 60:
        return 30
    return 20


def calculate_elo_delta(player_elo: int, scenario_elo: int, won: bool, level: int, placement_games: int) -> int:
    expected = 1.0 / (1.0 + (10.0 ** ((scenario_elo - player_elo) / 400.0)))
    actual = 1.0 if won else 0.0
    k = compute_k_factor(level, placement_games)
    return round(k * (actual - expected))


def get_unlocked_perks(profile: PlayerProfile, lang: str = "ru") -> dict:
    today = timezone.localdate()
    eagle_eye_ready = (
        profile.awareness >= 50 and profile.eagle_eye_last_used_date != today
    )
    active_codes: list[str] = []
    by_stat: dict[str, list[dict]] = {}

    stat_values = {
        "awareness": profile.awareness,
        "intuition": profile.intuition,
        "speed": profile.speed,
        "resilience": profile.resilience,
    }

    for stat_key, perks in STAT_PERK_DEFINITIONS.items():
        val = stat_values[stat_key]
        stat_list = []
        for p in perks:
            unlocked = val >= p["level"]
            if unlocked:
                active_codes.append(p["code"])
            loc = p.get(lang) or p["en"]
            stat_list.append(
                {
                    "code": p["code"],
                    "level_required": p["level"],
                    "unlocked": unlocked,
                    "name": loc["name"],
                    "description": loc["desc"],
                }
            )
        by_stat[stat_key] = stat_list

    # Effective limit = base limit / multiplier.
    timer_multiplier = 1.0
    if profile.speed >= 50:
        timer_multiplier = 0.70  # GDD: all timers run at 70% speed
    elif profile.speed >= 10:
        timer_multiplier = round(1 / 1.15, 4)  # GDD: 15% slower — 60s becomes 69s

    return {
        "active_codes": active_codes,
        "eagle_eye_available_today": eagle_eye_ready,
        "timer_speed_multiplier": timer_multiplier,
        "manipulation_reduction_pct": 40 if profile.resilience >= 50 else 0,
        "tree": by_stat,
    }


def get_synergies(profile: PlayerProfile, lang: str = "ru") -> list[dict]:
    stat_map = {
        "awareness": profile.awareness,
        "intuition": profile.intuition,
        "speed": profile.speed,
        "resilience": profile.resilience,
    }
    results = []
    for syn in SYNERGY_DEFINITIONS:
        reqs = syn["requirements"]
        unlocked = all(stat_map[k] >= req_v for k, req_v in reqs.items())
        progress_ratios = [min(1.0, stat_map[k] / req_v) for k, req_v in reqs.items()]
        loc = syn.get(lang) or syn["en"]
        results.append(
            {
                "code": syn["code"],
                "name": loc["name"],
                "description": loc["desc"],
                "requirements": reqs,
                "unlocked": unlocked,
                "progress": round(sum(progress_ratios) / len(progress_ratios), 2),
            }
        )
    return results


def get_reputation_tier(score: int, hall_of_fame_unlocked: bool = False, lang: str = "ru") -> dict:
    effective = 100 if hall_of_fame_unlocked else max(0, min(100, score))
    matched = REPUTATION_TIERS[0]
    for tier in REPUTATION_TIERS:
        if tier["min"] <= effective <= tier["max"]:
            matched = tier
            break
    loc = matched.get(lang) or matched["en"]
    return {
        "score": score,
        "code": matched["code"],
        "badge_metal": matched["badge_metal"],
        "title": loc["title"],
        "summary": loc["summary"],
        "gates": {
            "expert_scenarios": score >= 50 or hall_of_fame_unlocked,
            "city_activity_feed": score > 70 or hall_of_fame_unlocked,
            "seasonal_boss": score >= 80 or hall_of_fame_unlocked,
            "hall_of_fame_candidate": score >= 95 or hall_of_fame_unlocked,
        },
    }


def _in_top_difficulty_decile(user_id, player_avg_elo: float) -> bool:
    """GDD Hall of Fame: 'consistent top-10% performance on difficulty' — the player's average
    scenario ELO must be within the top 10% of all players with completed games."""
    from apps.gameplay.models import GameSession

    averages = sorted(
        (
            row["avg_elo"]
            for row in GameSession.objects.filter(status="completed")
            .values("user_id")
            .annotate(avg_elo=Avg("scenario_elo"))
            if row["avg_elo"] is not None
        ),
        reverse=True,
    )
    if not averages:
        return False
    cutoff_index = max(0, math.ceil(len(averages) * 0.10) - 1)
    return player_avg_elo >= averages[cutoff_index]


def recalculate_reputation(profile: PlayerProfile, force: bool = False) -> int:
    """
    GDD Layer 3 Weighted Formula (updates once per 24h unless forced on milestone/calibration):
    - 35% Overall accuracy
    - 25% Average scenario difficulty (mapped from ELO 600..1600)
    - 20% Consistency score (last 30 days accuracy vs lifetime + activity)
    - 10% Clue detection rate
    - 10% Community contribution (daily challenges + tournaments)
    """
    now = timezone.now()
    if (
        not force
        and profile.reputation_updated_at
        and (now - profile.reputation_updated_at) < timedelta(hours=24)
    ):
        return profile.reputation

    from apps.gameplay.models import GameSession

    completed_qs = GameSession.objects.filter(user=profile.user, status="completed")
    total_completed = completed_qs.count()

    if total_completed == 0:
        base_rep = max(10, min(25, round((profile.elo - 500) / 35)))
        profile.reputation = base_rep
        profile.reputation_factors = {
            "accuracy_35": round(base_rep * 0.35, 1),
            "difficulty_25": round(base_rep * 0.25, 1),
            "consistency_20": round(base_rep * 0.20, 1),
            "clues_10": round(base_rep * 0.10, 1),
            "community_10": round(base_rep * 0.10, 1),
        }
        profile.reputation_updated_at = now
        profile.save(update_fields=["reputation", "reputation_factors", "reputation_updated_at"])
        return profile.reputation

    # 1. Overall Accuracy (35 pts max)
    acc_ratio = float(profile.accuracy_pct) / 100.0
    # Confidence ramp over first 8 games so 1 lucky game doesn't give 35/35 immediately
    volume_factor = min(1.0, total_completed / 8.0)
    f_accuracy = 35.0 * acc_ratio * (0.45 + 0.55 * volume_factor)

    # 2. Average Scenario Difficulty (25 pts max)
    avg_elo = completed_qs.aggregate(a=Avg("scenario_elo"))["a"] or 800.0
    diff_norm = max(0.0, min(1.0, (avg_elo - 550.0) / 950.0))
    f_difficulty = 25.0 * diff_norm

    # 3. 30-Day Consistency (20 pts max)
    since_30d = now - timedelta(days=30)
    recent_qs = completed_qs.filter(completed_at__gte=since_30d)
    recent_count = recent_qs.count()
    #  "last 30 days vs lifetime - are you maintaining your performance or declining?
    # Recent improvement adds more than historical achievement."
    lifetime_acc = completed_qs.filter(verdict_correct=True).count() / total_completed
    if recent_count > 0:
        recent_acc = recent_qs.filter(verdict_correct=True).count() / recent_count
        # 0.5 = holding steady; +20 points of accuracy vs lifetime = 1.0; -20 points = 0.0
        trend = max(0.0, min(1.0, 0.5 + (recent_acc - lifetime_acc) * 2.5))
        activity = min(1.0, recent_count / 10.0)
        consistency = 0.45 * recent_acc + 0.35 * trend + 0.20 * activity
    else:
        consistency = 0.15 * lifetime_acc  # inactive for 30 days: performance is not maintained
    f_consistency = 20.0 * max(0.0, min(1.0, consistency))

    # 4. Clue Detection Rate (10 pts max)
    if profile.total_clues_available > 0:
        clue_ratio = min(1.0, profile.total_clues_found / profile.total_clues_available)
    else:
        clue_ratio = acc_ratio * 0.7
    f_clues = 10.0 * clue_ratio

    # 5. Community Contribution (10 pts max)
    comm_norm = min(1.0, profile.community_challenges_completed / 12.0)
    f_community = 10.0 * comm_norm

    raw_score = round(f_accuracy + f_difficulty + f_consistency + f_clues + f_community)
    final_score = max(5, min(100, raw_score))

    # Mythic gate for Reputation 100: stats > 35 and accuracy > 88%
    all_stats_35 = all(
        s > 35 for s in (profile.awareness, profile.intuition, profile.speed, profile.resilience)
    )
    if final_score >= 100 and (
        not all_stats_35
        or float(profile.accuracy_pct) <= 88.0
        or not _in_top_difficulty_decile(profile.user_id, avg_elo)
    ):
        final_score = 99

    profile.reputation = final_score
    profile.reputation_factors = {
        "accuracy_35": round(f_accuracy, 1),
        "difficulty_25": round(f_difficulty, 1),
        "consistency_20": round(f_consistency, 1),
        "clues_10": round(f_clues, 1),
        "community_10": round(f_community, 1),
    }
    profile.reputation_updated_at = now

    if final_score == 100 and not profile.hall_of_fame_unlocked:
        profile.hall_of_fame_unlocked = True
        profile.hall_of_fame_date = now
        profile.hall_of_fame_certificate_id = f"CACTUS-HOF-{secrets.token_hex(3).upper()}"

    profile.save()
    return profile.reputation


def evaluate_and_award_achievements(
    profile: PlayerProfile,
    *,
    session=None,
    turns_count: int = 0,
    found_all_clues: bool = False,
    used_urgency: bool = False,
    is_boss_scenario: bool = False,
) -> list[dict]:
    """Checks all 11 GDD Achievements and returns newly unlocked items with rarity & global %."""
    user = profile.user
    existing_codes = set(
        UserAchievement.objects.filter(user=user).values_list("achievement__code", flat=True)
    )
    all_achievements = {a.code: a for a in Achievement.objects.all()}
    total_users = max(1, PlayerProfile.objects.filter(total_games__gt=0).count())
    newly_unlocked: list[dict] = []

    def _unlock(code: str, context: dict):
        if code in existing_codes or code not in all_achievements:
            return
        ach = all_achievements[code]
        ua = UserAchievement.objects.create(user=user, achievement=ach, story_context=context)
        existing_codes.add(code)

        real_earners = UserAchievement.objects.filter(achievement=ach).count()
        global_pct = min(100.0, round(real_earners * 100 / total_users, 1))

        newly_unlocked.append(
            {
                "code": ach.code,
                "short_tag": ach.short_tag,
                "rarity": ach.rarity,
                "global_pct": global_pct,
                "earned_at": ua.earned_at.isoformat(),
                "story_context": context,
                "translations": ach.translations,
            }
        )

        # Emit City Activity celebration for Rare+ or Teammates
        en_name = ach.translations.get("en", {}).get("name", ach.code)
        ru_name = ach.translations.get("ru", {}).get("name", ach.code)
        uz_name = ach.translations.get("uz", {}).get("name", ach.code)
        CityActivity.objects.create(
            user=user,
            organization=user.organization,
            event_type="hall_of_fame" if code == "hall_of_fame" else "achievement",
            headline_en=f"{user.display_name or user.username} unlocked [{ach.rarity.upper()}] {en_name}!",
            headline_ru=f"{user.display_name or user.username} открыл трофей [{ach.rarity.upper()}] {ru_name}!",
            headline_uz=f"{user.display_name or user.username} [{ach.rarity.upper()}] «{uz_name}» yutug'ini qo'lga kiritdi!",
            metadata={"achievement_code": ach.code, "rarity": ach.rarity},
        )

    # 1. First Blood: first caught fraudster
    if (
        session
        and session.verdict_correct
        and not session.template.is_real_character
        and "first_blood" not in existing_codes
    ):
        _unlock(
            "first_blood",
            {
                "fraudster_name": session.template.counterparty_name,
                "scenario_title": session.template.translations.get("en", {}).get("title", session.template.slug),
                "channel": session.template.channel,
            },
        )

    # 2. Calibrated: completed 5 placement games
    if profile.placement_games_played >= 5:
        _unlock("calibrated", {"starting_elo": profile.elo})

    # 3. Seven Days Standing: 7-day consecutive streak
    if profile.current_streak >= 7 or profile.best_streak >= 7:
        _unlock("seven_days_standing", {"streak_days": max(profile.current_streak, profile.best_streak)})

    # 4. Pattern Recognized: same fraud tactic identified 5 times
    for tactic_key, count in (profile.tactic_counts or {}).items():
        if count >= 5:
            _unlock("pattern_recognized", {"tactic": tactic_key, "count": count})
            break

    # 5. Sherlock: 10 consecutive scenarios with 100% clues found
    if profile.perfect_clue_streak >= 10:
        _unlock("sherlock", {"perfect_streak": profile.perfect_clue_streak})

    # 6. Pressure Cooker: 20 urgency fraudsters caught
    if profile.urgency_wins_count >= 20:
        _unlock("pressure_cooker", {"urgency_wins": profile.urgency_wins_count})

    # 7. Trollmaster: the fraudster sent 20+ messages (turns_count = fraudster messages only)
    if session and not session.template.is_real_character and turns_count >= 20:
        _unlock(
            "trollmaster",
            {
                "turns_count": turns_count,
                "pressure_tactics_used": session.turns.filter(pressure_spike=True).count(),
                "fraudster_name": session.template.counterparty_name,
                "session_id": str(session.id),
            },
        )

    # 8. Unbreakable: 30 consecutive active days with zero wrong verdicts (Medium+)
    if profile.consecutive_perfect_days >= 30:
        _unlock("unbreakable", {"perfect_days": profile.consecutive_perfect_days})

    # 9. Boss Slayer (+ Serial Slayer at 3x)
    if session and is_boss_scenario and session.verdict_correct:
        _unlock(
            "boss_slayer",
            {
                "boss_title": session.template.translations.get("en", {}).get("title", "Seasonal Final Boss"),
                "score": session.score_total,
                "consecutive_boss_wins": profile.consecutive_boss_wins,
            },
        )

    # 10. City Legend: Top 100 All-Time Leaderboard (among qualified players with >=3 games)
    if profile.total_games >= 3 and profile.reputation >= 71:
        higher_count = PlayerProfile.objects.filter(
            Q(reputation__gt=profile.reputation)
            | Q(reputation=profile.reputation, total_xp__gt=profile.total_xp)
        ).count()
        if higher_count < 100:
            _unlock("city_legend", {"global_rank": higher_count + 1, "reputation": profile.reputation})

    # 11. Hall of Fame (Mythic): Reputation 100 only. `hall_of_fame_unlocked` is set exclusively by
    # recalculate_reputation(), which already enforces all stats > 35 and lifetime accuracy > 88%.
    if profile.hall_of_fame_unlocked:
        _unlock(
            "hall_of_fame",
            {
                "certificate_id": profile.hall_of_fame_certificate_id,
                "accuracy_pct": float(profile.accuracy_pct),
            },
        )

    # "The Untouchable" synergy (all four stats at 50): permanent Hall of Fame listing with date.
    # Deliberately does NOT set hall_of_fame_unlocked (no crown tier, no Mythic achievement, no gates).
    if profile.untouchable_date is None and all(
        s >= 50 for s in (profile.awareness, profile.intuition, profile.speed, profile.resilience)
    ):
        profile.untouchable_date = timezone.now()
        profile.save(update_fields=["untouchable_date"])

    return newly_unlocked


ACHIEVEMENT_TARGETS = {
    "first_blood": 1,
    "calibrated": 5,
    "seven_days_standing": 7,
    "pattern_recognized": 5,
    "sherlock": 10,
    "pressure_cooker": 20,
    "trollmaster": 20,
    "unbreakable": 30,
    "boss_slayer": 1,
    "city_legend": 71,
    "hall_of_fame": 100,
}


def achievement_progress(profile: PlayerProfile) -> dict[str, dict]:
    """How far the player is toward each trophy: {code: {"current", "target"}} (capped at target)."""
    from apps.gameplay.models import GameSession

    caught = GameSession.objects.filter(
        user=profile.user, verdict_correct=True, template__is_real_character=False
    )
    current = {
        "first_blood": caught.exists() and 1 or 0,
        "calibrated": profile.placement_games_played,
        "seven_days_standing": max(profile.current_streak, profile.best_streak),
        "pattern_recognized": max((profile.tactic_counts or {}).values(), default=0),
        "sherlock": profile.perfect_clue_streak,
        "pressure_cooker": profile.urgency_wins_count,
        "trollmaster": (
            GameSession.objects.filter(user=profile.user, template__is_real_character=False)
            .annotate(
                n=Count("turns", filter=~Q(turns__action_type__in=("tool", "ended")))
            )
            .aggregate(m=Max("n"))["m"]
            or 0
        ),
        "unbreakable": profile.consecutive_perfect_days,
        "boss_slayer": caught.filter(template__is_boss_scenario=True).exists() and 1 or 0,
        "city_legend": profile.reputation,
        "hall_of_fame": profile.reputation,
    }
    return {
        code: {"current": min(int(current.get(code, 0)), target), "target": target}
        for code, target in ACHIEVEMENT_TARGETS.items()
    }
