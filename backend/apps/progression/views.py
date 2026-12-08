from datetime import timedelta
from django.db.models import Avg, Count, Q
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import Organization
from apps.accounts.serializers import serialize_full_user
from .constants import CALIBRATION_QUESTIONS
from .engine import (
    achievement_progress,
    get_or_create_profile,
    get_reputation_tier,
    get_synergies,
    get_unlocked_perks,
    recalculate_reputation,
)
from .models import Achievement, CityActivity, PlayerProfile, StatContributionLog, UserAchievement


class CalibrationConfigView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({"questions": CALIBRATION_QUESTIONS})


class SubmitCalibrationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        profile = get_or_create_profile(request.user)
        q1_id = request.data.get("q1_id", "aware")
        q2_id = request.data.get("q2_id", "balanced")

        q1_opt = next(
            (o for o in CALIBRATION_QUESTIONS["q1"]["options"] if o["id"] == q1_id),
            CALIBRATION_QUESTIONS["q1"]["options"][1],
        )
        q2_opt = next(
            (o for o in CALIBRATION_QUESTIONS["q2"]["options"] if o["id"] == q2_id),
            CALIBRATION_QUESTIONS["q2"]["options"][1],
        )

        profile.elo = max(450, min(1400, q1_opt["elo"] + q2_opt["elo_mod"]))
        b1 = q1_opt["stat_bonus"]
        b2 = q2_opt["stat_bonus"]
        profile.awareness = min(50, max(profile.awareness, b1.get("awareness", 4) + b2.get("awareness", 0)))
        profile.intuition = min(50, max(profile.intuition, b1.get("intuition", 4) + b2.get("intuition", 0)))
        profile.speed = min(50, max(profile.speed, b1.get("speed", 4) + b2.get("speed", 0)))
        profile.resilience = min(50, max(profile.resilience, b1.get("resilience", 4) + b2.get("resilience", 0)))
        profile.placement_completed_questions = True
        profile.save()
        recalculate_reputation(profile, force=True)

        return Response({"user": serialize_full_user(request.user)}, status=status.HTTP_200_OK)


class ProgressionOverviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        lang = request.query_params.get("lang") or request.user.language or "ru"
        profile = get_or_create_profile(request.user)
        recalculate_reputation(profile, force=False)

        logs = StatContributionLog.objects.filter(user=request.user)[:20]
        recent_contributions = [
            {
                "stat": log.stat_name,
                "delta": log.delta,
                "reason": getattr(log, f"reason_{lang}", log.reason_en),
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ]

        return Response(
            {
                "user": serialize_full_user(request.user, lang_override=lang),
                "perks": get_unlocked_perks(profile, lang=lang),
                "synergies": get_synergies(profile, lang=lang),
                "reputation_tier": get_reputation_tier(
                    profile.reputation,
                    hall_of_fame_unlocked=profile.hall_of_fame_unlocked,
                    lang=lang,
                ),
                "recent_stat_contributions": recent_contributions,
            }
        )


class AchievementsCabinetView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        lang = request.query_params.get("lang") or request.user.language or "ru"
        # Real share among people who have actually played (no seeded "baseline" numbers).
        total_players = max(1, PlayerProfile.objects.filter(total_games__gt=0).count())
        earned_map = {
            ua.achievement_id: ua
            for ua in UserAchievement.objects.filter(user=request.user).select_related("achievement")
        }

        progress = achievement_progress(get_or_create_profile(request.user))
        earners = dict(
            UserAchievement.objects.values("achievement_id")
            .annotate(n=Count("id"))
            .values_list("achievement_id", "n")
        )
        items = []
        for ach in Achievement.objects.all():
            ua = earned_map.get(ach.id)
            earners_count = earners.get(ach.id, 0)
            prog = progress.get(ach.code, {"current": 0, "target": 1})
            if ua is not None:
                prog = {"current": prog["target"], "target": prog["target"]}
            global_pct = min(100.0, round(earners_count * 100 / total_players, 1)) if earners_count else 0.0
            loc = ach.translations.get(lang) or ach.translations.get("en", {})
            items.append(
                {
                    "code": ach.code,
                    "short_tag": ach.short_tag,
                    "rarity": ach.rarity,
                    "global_pct": global_pct,
                    "earners_count": earners_count,
                    "unlocked": ua is not None,
                    "progress_current": prog["current"],
                    "progress_target": prog["target"],
                    "earned_at": ua.earned_at.isoformat() if ua else None,
                    "story_context": ua.story_context if ua else {},
                    "name": loc.get("name", ach.code),
                    "trigger": loc.get("trigger", ""),
                    "story": loc.get("story", ""),
                }
            )

        return Response(
            {
                "unlocked_count": len(earned_map),
                "total_count": len(items),
                "achievements": items,
            }
        )


class LeaderboardsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        lang = request.query_params.get("lang") or request.user.language or "ru"
        week_ago = timezone.now() - timedelta(days=7)
        month_ago = timezone.now() - timedelta(days=30)

        # Newcomers (Reputation 0-20) never appear on public boards and private
        # profiles are hidden. The requesting player always sees their own row.
        public_profiles = PlayerProfile.objects.select_related("user", "user__organization").filter(
            Q(user__is_private_profile=False, reputation__gte=21)
            | Q(hall_of_fame_unlocked=True, user__is_private_profile=False)
            | Q(user=request.user)
        )

        def _row(rank: int, p: PlayerProfile, weekly_xp: int | None = None) -> dict:
            tier = get_reputation_tier(p.reputation, p.hall_of_fame_unlocked, lang=lang)
            master_aura = all(s >= 40 for s in (p.awareness, p.intuition, p.speed, p.resilience))
            return {
                "rank": rank,
                "user_id": str(p.user_id),
                "username": p.user.display_name or p.user.username,
                "avatar_seed": p.user.avatar_seed,
                "organization": p.user.organization.name if p.user.organization else "Independent",
                "level": p.current_level,
                "elo": p.elo,
                "total_xp": weekly_xp if weekly_xp is not None else p.total_xp,
                "accuracy_pct": float(p.accuracy_pct),
                "reputation": p.reputation,
                "badge_metal": tier["badge_metal"],
                "reputation_title": tier["title"],
                "has_master_aura": master_aura,
                "hall_of_fame": p.hall_of_fame_unlocked,
                "serial_slayer": p.user.has_serial_slayer_title,
                "is_me": p.user_id == request.user.id,
            }

        all_time_qs = public_profiles.order_by("-reputation", "-accuracy_pct", "-elo")[:100]
        all_time = [_row(idx + 1, p) for idx, p in enumerate(all_time_qs)]

        def _period_board(since):
            qs = (
                public_profiles.filter(
                    Q(user__game_sessions__completed_at__gte=since) | Q(user=request.user)
                )
                .distinct()
                .order_by("-reputation", "-accuracy_pct", "-elo")[:100]
            )
            return [_row(idx + 1, p) for idx, p in enumerate(qs)]

        # Weekly board: Reputation 21+ (Cautious Resident and up) with XP this week
        weekly = _period_board(week_ago)
        # Monthly board: where District Detectives (41-70) are featured prominently
        monthly = _period_board(month_ago)

        # Hall of Fame = Reputation 100 members + "The Untouchable" (all stats 50) members
        hof_qs = PlayerProfile.objects.select_related("user", "user__organization").filter(
            Q(hall_of_fame_unlocked=True) | Q(untouchable_date__isnull=False)
        )

        def _induction(p: PlayerProfile):
            dates = [d for d in (p.hall_of_fame_date, p.untouchable_date) if d]
            return min(dates) if dates else None

        hof_sorted = sorted(hof_qs, key=lambda p: _induction(p) or timezone.now())
        hall_of_fame = [
            {
                **_row(idx + 1, p),
                "inducted_at": _induction(p).isoformat() if _induction(p) else None,
                "induction_reason": "reputation_100" if p.hall_of_fame_unlocked else "the_untouchable",
                "certificate_id": p.hall_of_fame_certificate_id,
            }
            for idx, p in enumerate(hof_sorted)
        ]

        # The Hall is meant to be rare (Reputation 100 or all four skills at 50), so on a young server
        # it is empty. Show who is closest so the board never looks broken.
        hof_ids = {p.user_id for p in hof_sorted}
        contenders_qs = (
            public_profiles.exclude(user_id__in=hof_ids)
            .filter(reputation__gte=21)
            .order_by("-reputation", "-accuracy_pct", "-elo")[:10]
        )
        hall_of_fame_contenders = []
        for idx, p in enumerate(contenders_qs):
            min_skill = min(p.awareness, p.intuition, p.speed, p.resilience)
            hall_of_fame_contenders.append(
                {
                    **_row(idx + 1, p),
                    "rep_to_go": max(0, 100 - p.reputation),
                    "skills_min": min_skill,
                }
            )

        # Corporate Team Prestige Leaderboard (Layer 3)
        teams = []
        for org in Organization.objects.filter(is_active=True):
            agg = PlayerProfile.objects.filter(user__organization=org).aggregate(
                avg_rep=Avg("reputation"),
                avg_acc=Avg("accuracy_pct"),
                members=Count("id"),
            )
            if (agg["members"] or 0) > 0:
                teams.append(
                    {
                        "organization": org.name,
                        "industry": org.industry,
                        "members_count": agg["members"],
                        "avg_reputation": round(agg["avg_rep"] or 0, 1),
                        "avg_accuracy": round(float(agg["avg_acc"] or 0), 1),
                        "is_my_org": request.user.organization_id == org.id,
                    }
                )
        teams.sort(key=lambda t: t["avg_reputation"], reverse=True)
        for i, t in enumerate(teams):
            t["rank"] = i + 1

        return Response(
            {
                "weekly": weekly,
                "monthly": monthly,
                "hall_of_fame_contenders": hall_of_fame_contenders,
                "all_time": all_time,
                "hall_of_fame": hall_of_fame,
                "teams": teams,
            }
        )


class CityFeedView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        lang = request.query_params.get("lang") or request.user.language or "ru"
        me = request.user
        # City-wide: Rep 70+ case activity, boss kills and Hall of Fame inductions.
        # Achievement celebrations: only teammates from the same organization ().
        # Private profiles are never broadcast to others.
        visible = Q(event_type__in=("high_rep_case", "boss_slain", "hall_of_fame"))
        if me.organization_id:
            visible |= Q(organization_id=me.organization_id)
        events = (
            CityActivity.objects.select_related("user", "organization")
            .filter(visible)
            .filter(Q(user__is_private_profile=False) | Q(user=me))[:25]
        )
        data = [
            {
                "id": str(ev.id),
                "event_type": ev.event_type,
                "username": ev.user.display_name or ev.user.username,
                "organization": ev.organization.name if ev.organization else None,
                "headline": getattr(ev, f"headline_{lang}", ev.headline_en),
                "metadata": ev.metadata,
                "created_at": ev.created_at.isoformat(),
            }
            for ev in events
        ]
        return Response({"events": data})


class TeammateNotificationsView(APIView):
    """GDD Layer 7: 'Teammates in your organization see a notification in their app:
    your teammate [name] just earned [achievement]'. GET returns unread events, POST marks them read."""

    permission_classes = [permissions.IsAuthenticated]

    def _unread_qs(self, request, profile):
        me = request.user
        if not me.organization_id:
            return CityActivity.objects.none()
        since = profile.notifications_seen_at or (timezone.now() - timedelta(days=7))
        return (
            CityActivity.objects.select_related("user")
            .filter(
                organization_id=me.organization_id,
                event_type__in=("achievement", "hall_of_fame", "boss_slain"),
                created_at__gt=since,
                user__is_private_profile=False,
            )
            .exclude(user=me)
        )

    def get(self, request):
        lang = request.query_params.get("lang") or request.user.language or "ru"
        profile = get_or_create_profile(request.user)
        qs = self._unread_qs(request, profile)
        items = [
            {
                "id": str(ev.id),
                "event_type": ev.event_type,
                "username": ev.user.display_name or ev.user.username,
                "headline": getattr(ev, f"headline_{lang}", ev.headline_en),
                "rarity": (ev.metadata or {}).get("rarity"),
                "achievement_code": (ev.metadata or {}).get("achievement_code"),
                "created_at": ev.created_at.isoformat(),
            }
            for ev in qs[:10]
        ]
        return Response({"unread_count": qs.count(), "notifications": items})

    def post(self, request):
        profile = get_or_create_profile(request.user)
        profile.notifications_seen_at = timezone.now()
        profile.save(update_fields=["notifications_seen_at"])
        return Response({"ok": True})
