from django.urls import path
from .views import (
    ArenaActionView,
    CreateLobbyView,
    JoinLobbyView,
    LobbyDetailView,
    StartArenaView,
)

urlpatterns = [
    path("create/", CreateLobbyView.as_view(), name="tournament-create"),
    path("<str:code>/", LobbyDetailView.as_view(), name="tournament-detail"),
    path("<str:code>/join/", JoinLobbyView.as_view(), name="tournament-join"),
    path("<str:code>/start/", StartArenaView.as_view(), name="tournament-start"),
    path("<str:code>/action/", ArenaActionView.as_view(), name="tournament-action"),
]
