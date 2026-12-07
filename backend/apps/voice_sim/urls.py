from django.urls import path
from .views import VoiceStartView, VoiceTurnView

urlpatterns = [
    path("start/", VoiceStartView.as_view(), name="voice-start"),
    path("<uuid:voice_id>/turn/", VoiceTurnView.as_view(), name="voice-turn"),
]
