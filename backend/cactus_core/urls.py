from django.conf import settings
from django.contrib import admin
from django.db import connection
from django.http import JsonResponse
from django.urls import include, path, re_path
from django.views.static import serve
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

from .public_views import delete_account, home, privacy_policy


def health_view(_request):
    """Liveness + database readiness probe for Docker / load balancers."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        db_ok = True
    except Exception:
        db_ok = False
    return JsonResponse(
        {"status": "ok" if db_ok else "degraded", "database": db_ok, "service": "cactus-api"},
        status=200 if db_ok else 503,
    )


urlpatterns = [
    path("", home, name="home"),
    path("health/", health_view, name="health"),
    # Public pages linked from Google Play (privacy policy + account deletion)
    path("privacy/", privacy_policy, name="privacy-policy"),
    path("account/delete/", delete_account, name="account-delete"),
    path(settings.ADMIN_URL, admin.site.urls),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/progression/", include("apps.progression.urls")),
    path("api/v1/scenarios/", include("apps.scenarios.urls")),
    path("api/v1/game/", include("apps.gameplay.urls")),
    path("api/v1/voice/", include("apps.voice_sim.urls")),
    path("api/v1/tournaments/", include("apps.tournaments.urls")),
    path("api/v1/companion/", include("apps.companion.urls")),
    # Generated call audio (TTS cache) only - no user uploads are served from media.
    re_path(
        r"^media/(?P<path>tts_cache/[A-Za-z0-9_.-]+\.(?:mp3|wav))$",
        serve,
        {"document_root": settings.MEDIA_ROOT},
    ),
]

if settings.API_DOCS_ENABLED:
    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
        path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
        path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    ]
