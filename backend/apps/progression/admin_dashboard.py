from django.db.models import Avg
from apps.accounts.models import Organization
from apps.gameplay.models import GameSession
from .models import PlayerProfile, UserAchievement


def dashboard_callback(request, context):
    agg = PlayerProfile.objects.aggregate(
        avg_rep=Avg("reputation"),
        avg_acc=Avg("accuracy_pct"),
        avg_eye=Avg("awareness"),
        avg_brain=Avg("intuition"),
        avg_bolt=Avg("speed"),
        avg_shield=Avg("resilience"),
    )
    context.update(
        {
            "cactus_kpis": [
                {
                    "title": "Active Detectives",
                    "metric": PlayerProfile.objects.count(),
                    "footer": f"{Organization.objects.count()} corporate organizations enrolled",
                },
                {
                    "title": "Avg City Reputation",
                    "metric": f"{round(agg['avg_rep'] or 0, 1)} / 100",
                    "footer": "Weighted 5-factor corporate readiness",
                },
                {
                    "title": "Fleet Verdict Accuracy",
                    "metric": f"{round(float(agg['avg_acc'] or 0), 1)}%",
                    "footer": f"{GameSession.objects.filter(status='completed').count()} completed investigations",
                },
                {
                    "title": "Hall of Fame & Trophies",
                    "metric": PlayerProfile.objects.filter(hall_of_fame_unlocked=True).count(),
                    "footer": f"{UserAchievement.objects.count()} total achievements earned",
                },
            ],
            "cactus_team_radar": {
                "awareness": round(agg["avg_eye"] or 0, 1),
                "intuition": round(agg["avg_brain"] or 0, 1),
                "speed": round(agg["avg_bolt"] or 0, 1),
                "resilience": round(agg["avg_shield"] or 0, 1),
            },
        }
    )
    return context
