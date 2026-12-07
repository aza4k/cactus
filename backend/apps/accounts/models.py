import secrets
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


# Preset profile pictures bundled with the mobile app (assets/avatars/avatar_01..12.png).
AVATAR_PRESET_COUNT = 12


def random_avatar_seed() -> str:
    return f"avatar-{secrets.randbelow(AVATAR_PRESET_COUNT) + 1:02d}"


def is_valid_avatar_seed(value: str) -> bool:
    if not isinstance(value, str) or not value.startswith("avatar-"):
        return False
    num = value[len("avatar-"):]
    return num.isdigit() and len(num) == 2 and 1 <= int(num) <= AVATAR_PRESET_COUNT


def _default_invite_code() -> str:
    return f"ORG-{secrets.token_hex(2).upper()}"


class Organization(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=120, unique=True)
    invite_code = models.CharField(max_length=24, unique=True, default=_default_invite_code)
    industry = models.CharField(max_length=80, default="Banking & Fintech")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.invite_code})"


class Department(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="departments"
    )
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("organization", "name")
        ordering = ["organization__name", "name"]

    def __str__(self) -> str:
        return f"{self.organization.name} • {self.name}"


class User(AbstractUser):
    class Role(models.TextChoices):
        EMPLOYEE = "employee", "Employee / Detective"
        TEAM_LEAD = "team_lead", "Team Leader"
        ORG_ADMIN = "org_admin", "HR / Organization Admin"
        SUPER_ADMIN = "super_admin", "Platform Super Admin"

    class Language(models.TextChoices):
        UZ = "uz", "O'zbek"
        RU = "ru", "Русский"
        EN = "en", "English"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, null=True, blank=True)
    display_name = models.CharField(max_length=64, blank=True)
    language = models.CharField(max_length=4, choices=Language.choices, default=Language.RU)
    theme_preference = models.CharField(max_length=10, default="dark")
    is_guest = models.BooleanField(default=False)
    telegram_id = models.BigIntegerField(unique=True, null=True, blank=True)
    # Google account id ("sub" of the ID token) for one-tap sign-in.
    google_sub = models.CharField(max_length=64, unique=True, null=True, blank=True)
    organization = models.ForeignKey(
        Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="members"
    )
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="members"
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.EMPLOYEE)
    avatar_seed = models.CharField(max_length=32, default="cactus-01")
    has_serial_slayer_title = models.BooleanField(default=False)
    is_private_profile = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.email == "":
            self.email = None
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.display_name or self.username
