from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import TournamentLobby, TournamentMessage, TournamentParticipant, TournamentTask


@admin.register(TournamentLobby)
class TournamentLobbyAdmin(ModelAdmin):
    list_display = ("code", "title", "host", "status", "winner_team", "created_at")
    list_filter = ("status", "winner_team")
    search_fields = ("code", "title", "host__username")


@admin.register(TournamentParticipant)
class TournamentParticipantAdmin(ModelAdmin):
    list_display = ("lobby", "username", "is_bot", "secret_role", "xp_earned", "voted_suspect")
    list_filter = ("is_bot", "secret_role")


@admin.register(TournamentTask)
class TournamentTaskAdmin(ModelAdmin):
    list_display = ("lobby", "code", "title_en", "reward_xp")


@admin.register(TournamentMessage)
class TournamentMessageAdmin(ModelAdmin):
    list_display = ("lobby", "sender_name", "message_type", "content", "created_at")
