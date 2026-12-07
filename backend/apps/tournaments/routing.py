from django.urls import re_path
from .consumers import TournamentLobbyConsumer

websocket_urlpatterns = [
    re_path(r"^ws/tournaments/(?P<code>[A-Za-z0-9\-]+)/$", TournamentLobbyConsumer.as_asgi()),
]
