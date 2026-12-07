from django.db.models import Avg
from django.utils import timezone
from rest_framework import serializers
from apps.progression.engine import (
    compute_level_info,
    get_or_create_profile,
    get_reputation_tier,
    get_synergies,
    get_unlocked_perks,
)
from apps.progression.models import UserAchievement
from .models import Department, Organization, User


def live_streak(profile) -> int:
    """The stored streak is only updated when a scenario is played; if the player skipped a whole
    day since then, the streak is already broken."""
    if not profile.last_played_date:
        return 0
    if (timezone.localdate() - profile.last_played_date).days > 1:
        return 0
    return profile.current_streak


def serialize_full_user(user: User, lang_override: str | None = None) -> dict:
    lang = lang_override or user.language or "ru"
    profile = get_or_create_profile(user)
    level_info = compute_level_info(profile.total_xp)
    perks = get_unlocked_perks(profile, lang=lang)
    synergies = get_synergies(profile, lang=lang)
    rep_tier = get_reputation_tier(
        profile.reputation, hall_of_fame_unlocked=profile.hall_of_fame_unlocked, lang=lang
    )
    unlocked_codes = list(
        UserAchievement.objects.filter(user=user).values_list("achievement__code", flat=True)
    )
    has_master_aura = all(
        s >= 40 for s in (profile.awareness, profile.intuition, profile.speed, profile.resilience)
    )

    return {
        "id": str(user.id),
        "username": user.username,
        "display_name": user.display_name or user.username,
        "email": user.email,
        "language": user.language,
        "theme_preference": user.theme_preference,
        "is_guest": user.is_guest,
        "has_password": user.has_usable_password(),
        "google_linked": bool(user.google_sub),
        "role": user.role,
        "avatar_seed": user.avatar_seed,
        "has_serial_slayer_title": user.has_serial_slayer_title,
        "has_master_aura": has_master_aura,
        "is_private_profile": user.is_private_profile,
        "organization": (
            {
                "id": str(user.organization.id),
                "name": user.organization.name,
                "invite_code": user.organization.invite_code,
                "department": user.department.name if user.department else None,
            }
            if user.organization
            else None
        ),
        "stats": {
            "total_xp": profile.total_xp,
            "current_level": level_info["level"],
            "epoch": level_info["epoch"],
            "epoch_name": level_info["epoch_name"].get(lang, level_info["epoch_name"]["en"]),
            "xp_into_level": level_info["xp_into_level"],
            "xp_needed_for_next": level_info["xp_needed_for_next"],
            "level_progress": level_info["level_progress"],
            "elo": profile.elo,
            "placement_completed_questions": profile.placement_completed_questions,
            "placement_games_played": profile.placement_games_played,
            "is_calibrated": profile.placement_completed_questions and profile.placement_games_played >= 5,
            "total_games": profile.total_games,
            "correct_verdicts": profile.correct_verdicts,
            "accuracy_pct": float(profile.accuracy_pct),
            "current_streak": live_streak(profile),
            "best_streak": profile.best_streak,
            "awareness": profile.awareness,
            "intuition": profile.intuition,
            "speed": profile.speed,
            "resilience": profile.resilience,
            "reputation": profile.reputation,
            "reputation_factors": profile.reputation_factors,
            "hall_of_fame_unlocked": profile.hall_of_fame_unlocked,
            "hall_of_fame_certificate_id": profile.hall_of_fame_certificate_id,
            "untouchable_unlocked": profile.untouchable_date is not None,
        },
        "reputation_tier": rep_tier,
        "perks": perks,
        "synergies": synergies,
        "unlocked_achievement_codes": unlocked_codes,
    }


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(min_length=2, max_length=32)
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    language = serializers.ChoiceField(choices=["uz", "ru", "en"], default="ru")
    invite_code = serializers.CharField(required=False, allow_blank=True, default="")
    department_name = serializers.CharField(required=False, allow_blank=True, default="")


class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField()  # email or username
    password = serializers.CharField(write_only=True)


def build_org_analytics(org: Organization) -> dict:
    from apps.progression.models import PlayerProfile

    profiles = PlayerProfile.objects.filter(user__organization=org)
    agg = profiles.aggregate(
        avg_awareness=Avg("awareness"),
        avg_intuition=Avg("intuition"),
        avg_speed=Avg("speed"),
        avg_resilience=Avg("resilience"),
        avg_reputation=Avg("reputation"),
        avg_accuracy=Avg("accuracy_pct"),
    )
    departments_data = []
    for dept in Department.objects.filter(organization=org):
        dp = profiles.filter(user__department=dept)
        d_agg = dp.aggregate(rep=Avg("reputation"), acc=Avg("accuracy_pct"))
        departments_data.append(
            {
                "name": dept.name,
                "members_count": dp.count(),
                "avg_reputation": round(d_agg["rep"] or 0, 1),
                "avg_accuracy": round(float(d_agg["acc"] or 0), 1),
            }
        )
    departments_data.sort(key=lambda x: x["avg_reputation"], reverse=True)
    return {
        "organization": {"name": org.name, "invite_code": org.invite_code, "industry": org.industry},
        "members_count": profiles.count(),
        "hall_of_fame_count": profiles.filter(hall_of_fame_unlocked=True).count(),
        "aggregate_stats": {
            "awareness": round(agg["avg_awareness"] or 0, 1),
            "intuition": round(agg["avg_intuition"] or 0, 1),
            "speed": round(agg["avg_speed"] or 0, 1),
            "resilience": round(agg["avg_resilience"] or 0, 1),
            "reputation": round(agg["avg_reputation"] or 0, 1),
            "accuracy_pct": round(float(agg["avg_accuracy"] or 0), 1),
        },
        "departments": departments_data,
    }
