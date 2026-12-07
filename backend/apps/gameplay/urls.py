from django.urls import path
from .views import GameHistoryView, SessionActionView, StartGameView, SubmitVerdictView

urlpatterns = [
    path("start/", StartGameView.as_view(), name="game-start"),
    path("<uuid:session_id>/action/", SessionActionView.as_view(), name="game-action"),
    path("<uuid:session_id>/verdict/", SubmitVerdictView.as_view(), name="game-verdict"),
    path("history/", GameHistoryView.as_view(), name="game-history"),
]
