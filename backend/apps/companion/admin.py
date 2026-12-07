from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import CompanionMessage


@admin.register(CompanionMessage)
class CompanionMessageAdmin(ModelAdmin):
    list_display = ("user", "role", "mode", "level", "created_at", "hidden")
    list_filter = ("role", "mode", "level", "hidden")
    search_fields = ("user__username",)
    readonly_fields = ("created_at",)
