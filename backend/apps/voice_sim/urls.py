from django.urls import path, re_path

from .views import VoiceStartView, VoiceTurnView, tts_audio_view

urlpatterns = [
    path("start/", VoiceStartView.as_view(), name="voice-start"),
    path("<uuid:voice_id>/turn/", VoiceTurnView.as_view(), name="voice-turn"),
    re_path(r"^tts/(?P<digest>[0-9a-f]{24})/$", tts_audio_view, name="voice-tts"),
]
