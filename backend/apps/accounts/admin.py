from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import Department, Organization, User


@admin.register(Organization)
class OrganizationAdmin(ModelAdmin):
    list_display = ("name", "invite_code", "industry", "members_count", "is_active", "created_at")
    search_fields = ("name", "invite_code", "industry")
    list_filter = ("industry", "is_active")

    @display(description="Employees")
    def members_count(self, obj: Organization) -> int:
        return obj.members.count()


@admin.register(Department)
class DepartmentAdmin(ModelAdmin):
    list_display = ("name", "organization", "members_count", "created_at")
    list_filter = ("organization",)
    search_fields = ("name", "organization__name")

    @display(description="Members")
    def members_count(self, obj: Department) -> int:
        return obj.members.count()


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    list_display = (
        "username",
        "display_name",
        "email",
        "organization",
        "department",
        "role",
        "language",
        "is_guest",
        "has_serial_slayer_title",
    )
    list_filter = ("role", "is_guest", "language", "organization", "has_serial_slayer_title")
    search_fields = ("username", "display_name", "email")
    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Cactus Corporate Profile",
            {
                "fields": (
                    "display_name",
                    "organization",
                    "department",
                    "role",
                    "language",
                    "theme_preference",
                    "is_guest",
                    "has_serial_slayer_title",
                    "is_private_profile",
                )
            },
        ),
    )
