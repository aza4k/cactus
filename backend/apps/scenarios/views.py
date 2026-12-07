from django.utils import timezone
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.serializers import live_streak
from apps.gameplay.models import GameSession
from apps.progression.engine import get_or_create_profile
from .counterparty_i18n import counterparty_for
from .models import DailyChallenge, DailyCompletion, ScenarioTemplate


def serialize_scenario_card(
    template: ScenarioTemplate,
    user_rep: int,
    hof: bool,
    lang: str = "ru",
    completed_ids: set | None = None,
) -> dict:
    loc = template.translations.get(lang) or template.translations.get("en", {})
    cp_name, cp_role = counterparty_for(template, lang)
    en_loc = template.translations.get("en", {})
    eff_rep = 100 if hof else user_rep
    locked = eff_rep < template.required_reputation
    # No silent default to Unit 1: scenarios outside the curriculum (e.g. seasonal bosses)
    # report unit_number = null so clients never place them on the learning path.
    unit_num = loc.get("unit_number") or en_loc.get("unit_number")
    step_ord = loc.get("step_order") or en_loc.get("step_order") or 1
    is_done = bool(completed_ids and template.id in completed_ids)
    return {
        "id": str(template.id),
        "slug": template.slug,
        "channel": template.channel,
        "difficulty": template.difficulty,
        "unit_number": int(unit_num) if unit_num else None,
        "step_order": int(step_ord),
        "completed": is_done,
        "scenario_elo": template.scenario_elo,
        "min_reputation_required": template.required_reputation,
        "locked_by_reputation": locked,
        "is_boss_scenario": template.is_boss_scenario,
        "season_tag": template.season_tag,
        "season": (
            {
                "number": template.season.number,
                "name": template.season.name,
                "starts_on": str(template.season.starts_on),
                "ends_on": str(template.season.ends_on),
            }
            if template.season_id
            else None
        ),
        "season_active": template.boss_available_on(timezone.localdate()),
        "counterparty_name": cp_name,
        "counterparty_role": cp_role,
        "time_limit_seconds": template.time_limit_seconds,
        "title": loc.get("title", template.slug),
        "subtitle": loc.get("subtitle", cp_role),
        "briefing": loc.get("briefing", ""),
        "clues_total": len(loc.get("clues", [])),
    }


class ScenarioListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        lang = request.query_params.get("lang") or request.user.language or "ru"
        channel = request.query_params.get("channel")
        profile = get_or_create_profile(request.user)

        cleared_ids = set(
            GameSession.objects.filter(
                user=request.user,
                status=GameSession.Status.COMPLETED,
                verdict_correct=True,
            ).values_list("template_id", flat=True)
        )

        today = timezone.localdate()
        # Seasonal bosses only appear while their season runs
        qs = [
            t
            for t in ScenarioTemplate.objects.filter(is_active=True).select_related("season")
            if t.boss_available_on(today)
        ]
        if channel:
            qs = [t for t in qs if t.channel == channel]

        cards = [
            serialize_scenario_card(
                t,
                profile.reputation,
                profile.hall_of_fame_unlocked,
                lang=lang,
                completed_ids=cleared_ids,
            )
            for t in qs
            if not t.is_boss_scenario
        ]
        cards.sort(key=lambda c: (c["unit_number"] or 99, c["step_order"], c["scenario_elo"]))

        # The current season's Final Boss is served separately (not part of the curriculum path)
        boss = next((t for t in qs if t.is_boss_scenario), None)
        seasonal_boss = (
            serialize_scenario_card(
                boss,
                profile.reputation,
                profile.hall_of_fame_unlocked,
                lang=lang,
                completed_ids=cleared_ids,
            )
            if boss
            else None
        )
        return Response({"scenarios": cards, "seasonal_boss": seasonal_boss})


class DailyChallengeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        lang = request.query_params.get("lang") or request.user.language or "ru"
        profile = get_or_create_profile(request.user)
        today = timezone.localdate()

        daily = DailyChallenge.objects.filter(challenge_date=today).select_related("template").first()
        if not daily:
            candidates = [
                t
                for t in ScenarioTemplate.objects.filter(is_active=True, is_boss_scenario=False)
                if t.required_reputation <= 20
            ]
            if not candidates:
                candidates = list(ScenarioTemplate.objects.filter(is_active=True))
            if candidates:
                chosen = candidates[today.toordinal() % len(candidates)]
                daily = DailyChallenge.objects.create(challenge_date=today, template=chosen)

        if not daily:
            return Response({"daily": None})

        completed = DailyCompletion.objects.filter(user=request.user, daily_challenge=daily).exists()
        return Response(
            {
                "daily": {
                    "date": str(today),
                    "completed": completed,
                    "streak_count": live_streak(profile),
                    "total_completions": daily.total_completions,
                    "scenario": serialize_scenario_card(
                        daily.template, profile.reputation, profile.hall_of_fame_unlocked, lang=lang
                    ),
                }
            }
        )
