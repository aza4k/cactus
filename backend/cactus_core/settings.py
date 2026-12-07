"""
Cactus backend settings.

Everything environment-specific comes from environment variables (see `.env.example`).
Defaults are safe for production: DEBUG is off unless DJANGO_DEBUG=true, and a real
DJANGO_SECRET_KEY is required whenever DEBUG is off.
"""
import os
import sys
from datetime import timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from django.core.exceptions import ImproperlyConfigured
from django.urls import reverse_lazy
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
TESTING = len(sys.argv) > 1 and sys.argv[1] == "test"
if not TESTING:
    load_dotenv(BASE_DIR / ".env")


def env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


def env_list(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


DEBUG = env_bool("DJANGO_DEBUG", False)

_DEV_SECRET = "insecure-dev-only-secret-key-do-not-use-in-production"
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "").strip()
if not SECRET_KEY:
    if DEBUG or TESTING:
        SECRET_KEY = _DEV_SECRET
    else:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set when DJANGO_DEBUG is false.")

ALLOWED_HOSTS = env_list(
    "DJANGO_ALLOWED_HOSTS",
    "localhost,127.0.0.1,10.0.2.2" if DEBUG else "localhost,127.0.0.1",
)
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

INSTALLED_APPS = [
    "daphne",
    "unfold",
    "unfold.contrib.filters",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "corsheaders",
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "drf_spectacular",
    "channels",
    # Cactus Domain Apps
    "apps.accounts",
    "apps.progression",
    "apps.scenarios",
    "apps.gameplay",
    "apps.voice_sim",
    "apps.tournaments",
    "apps.companion",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "cactus_core.middleware.ApiGZipMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "cactus_core.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "cactus_core.wsgi.application"
ASGI_APPLICATION = "cactus_core.asgi.application"

# Dual-Mode Database Configuration (SQLite local 1-cmd / PostgreSQL 16 Docker)
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if DATABASE_URL.startswith(("postgres://", "postgresql://")):
    parsed = urlparse(DATABASE_URL)
    db_options = {}
    sslmode = (parse_qs(parsed.query).get("sslmode") or [os.getenv("DATABASE_SSLMODE", "")])[0]
    if sslmode:
        db_options["sslmode"] = sslmode
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": parsed.path.lstrip("/"),
            "USER": parsed.username or "postgres",
            "PASSWORD": parsed.password or "",
            "HOST": parsed.hostname or "localhost",
            "PORT": str(parsed.port or 5432),
            "CONN_MAX_AGE": int(os.getenv("DATABASE_CONN_MAX_AGE", "60")),
            "CONN_HEALTH_CHECKS": True,
            "OPTIONS": db_options,
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# Dual-Mode Channels & Cache (In-Memory local / Redis 7 Docker)
REDIS_URL = os.getenv("REDIS_URL", "").strip()
if REDIS_URL:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels_redis.core.RedisChannelLayer",
            "CONFIG": {"hosts": [REDIS_URL]},
        }
    }
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": REDIS_URL,
        }
    }
else:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels.layers.InMemoryChannelLayer",
        }
    }
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "cactus-local-cache",
        }
    }

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.getenv("DJANGO_MEDIA_ROOT", str(BASE_DIR / "media")))

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG or TESTING
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# CORS (the Android app does not need CORS; only browser clients do)
CORS_ALLOW_ALL_ORIGINS = DEBUG
CORS_ALLOWED_ORIGINS = env_list("DJANGO_CORS_ALLOWED_ORIGINS")
CORS_ALLOW_CREDENTIALS = True

# Security (active when DEBUG is off)
if not DEBUG and not TESTING:
    # Behind a TLS-terminating proxy (nginx, Caddy, Render, Railway, ...)
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
    SECURE_REDIRECT_EXEMPT = [r"^health/$"]
    # Temporary plain-HTTP deployments (no domain / TLS yet) must set DJANGO_COOKIE_SECURE=false,
    # otherwise browsers drop the session + CSRF cookies and the admin login cannot work.
    # Credentials then travel unencrypted: switch back to HTTPS as soon as possible.
    SESSION_COOKIE_SECURE = env_bool("DJANGO_COOKIE_SECURE", True)
    CSRF_COOKIE_SECURE = SESSION_COOKIE_SECURE
    SECURE_HSTS_SECONDS = int(os.getenv("DJANGO_SECURE_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool("DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS", True)
    SECURE_HSTS_PRELOAD = env_bool("DJANGO_SECURE_HSTS_PRELOAD", False)
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = True

# Admin lives at a configurable path in production (e.g. DJANGO_ADMIN_URL=hr-portal-7f3a/)
ADMIN_URL = os.getenv("DJANGO_ADMIN_URL", "admin/").strip().strip("/") + "/"
API_DOCS_ENABLED = env_bool("API_DOCS_ENABLED", DEBUG or TESTING)
SUPPORT_EMAIL = os.getenv("SUPPORT_EMAIL", "support@cactus-security.app").strip()

# Logging (stdout, picked up by Docker / the hosting platform)
LOG_LEVEL = os.getenv("DJANGO_LOG_LEVEL", "INFO").upper()
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "plain": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "plain"},
    },
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
    "loggers": {
        "django": {"handlers": ["console"], "level": LOG_LEVEL, "propagate": False},
        "django.request": {"handlers": ["console"], "level": "WARNING", "propagate": False},
    },
}

# DRF & JWT
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Basic abuse protection (guest creation, login brute force, AI-backed endpoints)
    "DEFAULT_THROTTLE_CLASSES": (
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ),
    "DEFAULT_THROTTLE_RATES": {
        "anon": os.getenv("API_THROTTLE_ANON", "60/min"),
        "user": os.getenv("API_THROTTLE_USER", "600/min"),
    },
}
if DEBUG:
    REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = (
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    )
else:
    REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = ("rest_framework.renderers.JSONRenderer",)

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=1),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Cactus Enterprise Anti-Fraud API",
    "DESCRIPTION": (
        "Production REST & WebSocket API for Cactus — Corporate Anti-Fraud Detective Platform "
        "(Layer 2 RPG Character Stats, Layer 3 City Reputation, Layer 7 Achievements, "
        "4-Channel Forensics Workspaces, Voice Vishing & Multiplayer Arena)."
    ),
    "VERSION": "2.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# AI Provider Configuration (Graceful Fallback Enabled)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Django Unfold B2B Corporate HR Portal Configuration
UNFOLD = {
    "SITE_TITLE": "Cactus Corporate Security",
    "SITE_HEADER": "CACTUS • B2B HR Analytics",
    "SITE_SUBHEADER": "Enterprise Human Firewall & Anti-Fraud Readiness",
    "SITE_SYMBOL": "shield_lock",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": False,
    "DASHBOARD_CALLBACK": "apps.progression.admin_dashboard.dashboard_callback",
    "COLORS": {
        "primary": {
            "50": "240 253 244",
            "100": "220 252 231",
            "200": "187 247 208",
            "300": "134 239 172",
            "400": "74 222 128",
            "500": "22 163 74",
            "600": "21 128 61",
            "700": "22 101 52",
            "800": "20 83 45",
            "900": "20 69 39",
            "950": "5 46 22",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "Corporate Organization & HR",
                "separator": True,
                "items": [
                    {
                        "title": "Executive Dashboard",
                        "icon": "monitoring",
                        "link": reverse_lazy("admin:index"),
                    },
                    {
                        "title": "Organizations",
                        "icon": "apartment",
                        "link": reverse_lazy("admin:accounts_organization_changelist"),
                    },
                    {
                        "title": "Departments & Teams",
                        "icon": "groups",
                        "link": reverse_lazy("admin:accounts_department_changelist"),
                    },
                    {
                        "title": "Employees & Agents",
                        "icon": "badge",
                        "link": reverse_lazy("admin:accounts_user_changelist"),
                    },
                ],
            },
            {
                "title": "GDD Gamification Layers",
                "separator": True,
                "items": [
                    {
                        "title": "Character Stats & Reputation",
                        "icon": "radar",
                        "link": reverse_lazy("admin:progression_playerprofile_changelist"),
                    },
                    {
                        "title": "Achievements & Hall of Fame",
                        "icon": "emoji_events",
                        "link": reverse_lazy("admin:progression_achievement_changelist"),
                    },
                    {
                        "title": "Unlocked Trophies",
                        "icon": "workspace_premium",
                        "link": reverse_lazy("admin:progression_userachievement_changelist"),
                    },
                    {
                        "title": "City Activity Feed",
                        "icon": "dynamic_feed",
                        "link": reverse_lazy("admin:progression_cityactivity_changelist"),
                    },
                ],
            },
            {
                "title": "Forensics Training & Arena",
                "separator": True,
                "items": [
                    {
                        "title": "Scenario Templates",
                        "icon": "folder_managed",
                        "link": reverse_lazy("admin:scenarios_scenariotemplate_changelist"),
                    },
                    {
                        "title": "Daily Critical Dispatches",
                        "icon": "today",
                        "link": reverse_lazy("admin:scenarios_dailychallenge_changelist"),
                    },
                    {
                        "title": "Investigation Sessions",
                        "icon": "policy",
                        "link": reverse_lazy("admin:gameplay_gamesession_changelist"),
                    },
                    {
                        "title": "Tournament Lobbies",
                        "icon": "swords",
                        "link": reverse_lazy("admin:tournaments_tournamentlobby_changelist"),
                    },
                ],
            },
        ],
    },
}
