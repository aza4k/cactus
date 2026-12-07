from django.urls import path
from .views import DailyChallengeView, ScenarioListView

urlpatterns = [
    path("", ScenarioListView.as_view(), name="scenario-list"),
    path("daily/", DailyChallengeView.as_view(), name="scenario-daily"),
]
