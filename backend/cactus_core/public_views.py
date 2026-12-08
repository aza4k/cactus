"""Public web pages: home page, privacy policy and account deletion (Google Play and Google sign-in)."""
from django.conf import settings
from django.contrib.auth import authenticate
from django.core.cache import cache
from django.db.models import Q
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from apps.accounts.models import User

LANGS = ("uz", "ru", "en")
DELETE_ATTEMPTS_PER_10_MIN = 5


def _lang(request) -> str:
    lang = request.GET.get("lang") or request.POST.get("lang") or "uz"
    return lang if lang in LANGS else "uz"


PLAY_URL = "https://play.google.com/store/apps/details?id=uz.cactus.app"


def home(request):
    return render(
        request,
        "public/home.html",
        {"lang": _lang(request), "support_email": settings.SUPPORT_EMAIL, "play_url": PLAY_URL},
    )


def privacy_policy(request):
    return render(
        request,
        "public/privacy.html",
        {"lang": _lang(request), "support_email": settings.SUPPORT_EMAIL, "app_name": "Cactus"},
    )


def _client_ip(request) -> str:
    return request.META.get("REMOTE_ADDR", "") or "unknown"


@require_http_methods(["GET", "POST"])
def delete_account(request):
    lang = _lang(request)
    ctx = {"lang": lang, "support_email": settings.SUPPORT_EMAIL, "state": "form"}
    if request.method == "POST":
        identifier = request.POST.get("identifier", "").strip()[:150]
        password = request.POST.get("password", "")
        ip_key = f"public-delete-ip:{_client_ip(request)}"
        id_key = f"public-delete-id:{identifier.lower()}"
        ip_attempts = cache.get(ip_key, 0)
        id_attempts = cache.get(id_key, 0) if identifier else 0
        if ip_attempts >= DELETE_ATTEMPTS_PER_10_MIN or id_attempts >= DELETE_ATTEMPTS_PER_10_MIN:
            ctx["state"] = "throttled"
            return render(request, "public/delete_account.html", ctx, status=429)
        cache.set(ip_key, ip_attempts + 1, timeout=600)
        if identifier:
            cache.set(id_key, id_attempts + 1, timeout=600)
        candidate = User.objects.filter(Q(email__iexact=identifier) | Q(username__iexact=identifier)).first()
        user = authenticate(request, username=candidate.username, password=password) if candidate else None
        if not user or user.is_staff or user.is_superuser:
            ctx["state"] = "invalid"
            return render(request, "public/delete_account.html", ctx, status=400)
        user.delete()
        ctx["state"] = "deleted"
    return render(request, "public/delete_account.html", ctx)
