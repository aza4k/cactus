import os
import secrets
from django.conf import settings
from django.contrib.auth import authenticate
from django.core.cache import cache
from django.db.models import Q
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.progression.engine import get_or_create_profile
from . import google_auth
from .models import Department, Organization, User, is_valid_avatar_seed, random_avatar_seed
from .serializers import LoginSerializer, RegisterSerializer, build_org_analytics, serialize_full_user


MESSAGES = {
    "email_taken": {
        "uz": "Bu email manzili allaqachon ro'yxatdan o'tgan.",
        "ru": "Этот email уже зарегистрирован.",
        "en": "This email is already registered.",
    },
    "username_taken": {
        "uz": "Bu foydalanuvchi nomi band.",
        "ru": "Это имя пользователя уже занято.",
        "en": "This username is already taken.",
    },
    "username_invalid": {
        "uz": "Foydalanuvchi nomi 3-24 belgi: lotin harflari, raqamlar, _ va . bo'lishi kerak.",
        "ru": "Имя пользователя: 3-24 символа, латинские буквы, цифры, _ и .",
        "en": "Username: 3-24 characters, Latin letters, digits, _ and .",
    },
    "too_many": {
        "uz": "Juda ko'p urinish. 10 daqiqadan keyin qayta urinib ko'ring.",
        "ru": "Слишком много попыток. Повторите через 10 минут.",
        "en": "Too many attempts. Try again in 10 minutes.",
    },
    "bad_login": {
        "uz": "Login yoki parol noto'g'ri.",
        "ru": "Неверный логин или пароль.",
        "en": "Wrong login or password.",
    },
    "bad_avatar": {"uz": "Noto'g'ri avatar.", "ru": "Неверный аватар.", "en": "Invalid avatar."},
    "bad_password": {"uz": "Parol noto'g'ri.", "ru": "Неверный пароль.", "en": "Wrong password."},
    "google_invalid": {
        "uz": "Google hisobini tasdiqlab bo'lmadi. Qayta urinib ko'ring.",
        "ru": "Не удалось подтвердить аккаунт Google. Попробуйте ещё раз.",
        "en": "Could not verify the Google account. Please try again.",
    },
    "google_off": {
        "uz": "Google orqali kirish hozircha yoqilmagan.",
        "ru": "Вход через Google пока не настроен.",
        "en": "Google sign-in is not set up yet.",
    },
}


def _req_lang(request) -> str:
    lang = str(request.data.get("language") or "") if hasattr(request, "data") else ""
    if lang not in ("uz", "ru", "en"):
        lang = (request.headers.get("Accept-Language") or "")[:2].lower()
    return lang if lang in ("uz", "ru", "en") else "ru"


def _msg(key: str, request) -> str:
    return MESSAGES[key][_req_lang(request)]


def _issue_tokens_for_user(user: User) -> dict:
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


class GuestLoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        lang = _req_lang(request)
        num_suffix = secrets.randbelow(900) + 100
        username = f"oquvchi_{num_suffix}"
        while User.objects.filter(username=username).exists():
            num_suffix = secrets.randbelow(9000) + 1000
            username = f"oquvchi_{num_suffix}"

        guest_titles = {"uz": "O'quvchi", "ru": "Ученик", "en": "Learner"}
        user = User(
            username=username,
            display_name=f"{guest_titles[lang]} #{num_suffix}",
            email=None,
            language=lang,
            is_guest=True,
            organization=None,
            department=None,
            avatar_seed=random_avatar_seed(),
        )
        user.set_password(secrets.token_urlsafe(16))
        user.save()
        get_or_create_profile(user)
        tokens = _issue_tokens_for_user(user)
        return Response(
            {
                "tokens": tokens,
                "user": serialize_full_user(user, lang_override=lang),
            },
            status=status.HTTP_201_CREATED,
        )


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = RegisterSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data

        if User.objects.filter(email__iexact=d["email"]).exists():
            return Response(
                {"detail": _msg("email_taken", request)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        org = None
        dept = None
        if d.get("invite_code"):
            org = Organization.objects.filter(invite_code__iexact=d["invite_code"].strip()).first()
            if org and d.get("department_name"):
                dept, _ = Department.objects.get_or_create(
                    organization=org, name=d["department_name"].strip()
                )
            elif org:
                dept = Department.objects.filter(organization=org).first()

        # Seamless Guest -> Registered upgrade if authenticated as guest!
        if request.user and request.user.is_authenticated and getattr(request.user, "is_guest", False):
            user: User = request.user
            if (
                user.username.lower() != d["username"].lower()
                and User.objects.filter(username__iexact=d["username"]).exists()
            ):
                return Response(
                    {"detail": _msg("username_taken", request)},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            user.username = d["username"]
            user.display_name = d["username"]
            user.email = d["email"].lower()
            user.set_password(d["password"])
            user.language = d["language"]
            user.is_guest = False
            if org:
                user.organization = org
            if dept:
                user.department = dept
            user.save()
        else:
            if User.objects.filter(username__iexact=d["username"]).exists():
                return Response(
                    {"detail": _msg("username_taken", request)},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            user = User.objects.create_user(
                username=d["username"],
                display_name=d["username"],
                email=d["email"].lower(),
                password=d["password"],
                language=d["language"],
                is_guest=False,
                organization=org,
                department=dept,
                avatar_seed=random_avatar_seed(),
            )
            get_or_create_profile(user)

        tokens = _issue_tokens_for_user(user)
        return Response(
            {"tokens": tokens, "user": serialize_full_user(user)},
            status=status.HTTP_201_CREATED,
        )


class GoogleAuthView(APIView):
    """One-tap Google sign-in.

    POST {id_token, language, username?}. A known Google account (or a registered email) signs
    in at once. A new one gets {needs_username, suggested_username} back; the app asks for a
    username and repeats the call with it, which creates the account. A guest is upgraded.
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        if not google_auth.allowed_client_ids():
            return Response({"detail": _msg("google_off", request)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        claims = google_auth.verify_id_token(str(request.data.get("id_token", "")))
        if claims is None:
            return Response({"detail": _msg("google_invalid", request)}, status=status.HTTP_401_UNAUTHORIZED)

        lang = _req_lang(request)
        sub = str(claims["sub"])
        email = str(claims["email"]).lower()

        user = User.objects.filter(google_sub=sub).first()
        if user is None:
            # Same verified email as an existing account: link Google to it.
            user = User.objects.filter(email__iexact=email).first()
            if user is not None:
                user.google_sub = sub
                user.save(update_fields=["google_sub"])
        if user is not None:
            return Response({"tokens": _issue_tokens_for_user(user), "user": serialize_full_user(user)})

        def taken(name: str) -> bool:
            return User.objects.filter(username__iexact=name).exists()

        username = str(request.data.get("username", "")).strip()
        if not username:
            return Response(
                {
                    "needs_username": True,
                    "suggested_username": google_auth.suggest_username(claims, taken),
                    "email": email,
                    "name": claims.get("name", ""),
                }
            )
        if not google_auth.USERNAME_RE.match(username):
            return Response({"detail": _msg("username_invalid", request)}, status=status.HTTP_400_BAD_REQUEST)

        guest = request.user if request.user.is_authenticated and getattr(request.user, "is_guest", False) else None
        if taken(username) and not (guest and guest.username.lower() == username.lower()):
            return Response({"detail": _msg("username_taken", request)}, status=status.HTTP_400_BAD_REQUEST)

        display_name = (claims.get("name") or username)[:64]
        if guest is not None:
            user = guest
            user.username = username
            user.display_name = display_name
            user.email = email
            user.google_sub = sub
            user.language = lang
            user.is_guest = False
            user.set_unusable_password()
            user.save()
        else:
            user = User(
                username=username,
                display_name=display_name,
                email=email,
                google_sub=sub,
                language=lang,
                is_guest=False,
                avatar_seed=random_avatar_seed(),
            )
            user.set_unusable_password()
            user.save()
        get_or_create_profile(user)
        return Response(
            {"tokens": _issue_tokens_for_user(user), "user": serialize_full_user(user)},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = LoginSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ident = ser.validated_data["identifier"].strip()
        pwd = ser.validated_data["password"]

        ip = request.META.get("REMOTE_ADDR", "")
        lock_key = f"login-fail:{ip}:{ident.lower()}"
        failures = cache.get(lock_key, 0)
        if failures >= 10:
            return Response(
                {"detail": _msg("too_many", request)},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        candidate = User.objects.filter(Q(email__iexact=ident) | Q(username__iexact=ident)).first()
        if not candidate:
            cache.set(lock_key, failures + 1, timeout=600)
            return Response(
                {"detail": _msg("bad_login", request)},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user = authenticate(request, username=candidate.username, password=pwd)
        if not user:
            cache.set(lock_key, failures + 1, timeout=600)
            return Response(
                {"detail": _msg("bad_login", request)},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        cache.delete(lock_key)
        tokens = _issue_tokens_for_user(user)
        return Response({"tokens": tokens, "user": serialize_full_user(user)})


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        lang = request.query_params.get("lang")
        return Response({"user": serialize_full_user(request.user, lang_override=lang)})

    def patch(self, request):
        user: User = request.user
        if "display_name" in request.data:
            name = str(request.data["display_name"]).strip()[:64]
            if len(name) >= 2:
                user.display_name = name
        if "language" in request.data and request.data["language"] in ("uz", "ru", "en"):
            user.language = request.data["language"]
        if "theme_preference" in request.data and request.data["theme_preference"] in ("dark", "light"):
            user.theme_preference = request.data["theme_preference"]
        if "avatar_seed" in request.data:
            seed = str(request.data["avatar_seed"]).strip()
            if not is_valid_avatar_seed(seed):
                return Response(
                    {"detail": _msg("bad_avatar", request)},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            user.avatar_seed = seed
        if "is_private_profile" in request.data:
            user.is_private_profile = bool(request.data["is_private_profile"])
        if "invite_code" in request.data:
            code = str(request.data["invite_code"]).strip()
            org = Organization.objects.filter(invite_code__iexact=code).first()
            if org:
                user.organization = org
                user.department = Department.objects.filter(organization=org).first()
        user.save()
        return Response({"user": serialize_full_user(user)})

    def delete(self, request):
        """Permanently deletes the account and all its game data (Google Play account-deletion
        requirement). Accounts with a password must confirm with it."""
        user: User = request.user
        if user.is_staff or user.is_superuser:
            return Response(
                {"detail": "Staff accounts cannot be deleted from the app."},
                status=status.HTTP_403_FORBIDDEN,
            )
        # Google-only accounts have no password; the app confirms the deletion in a dialog.
        if not user.is_guest and user.has_usable_password():
            password = str(request.data.get("password", ""))
            if not password or not user.check_password(password):
                return Response(
                    {"detail": _msg("bad_password", request)},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TeamAnalyticsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response({"organization": None, "departments": []})
        return Response(build_org_analytics(org))


class AIConfigView(APIView):
    """Read-only AI status for staff. Keys are configured via environment variables only."""

    permission_classes = [permissions.IsAdminUser]

    def get(self, _request):
        from apps.gameplay.ai_orchestrator import fast_model

        key = (os.getenv("GEMINI_API_KEY") or getattr(settings, "GEMINI_API_KEY", "")).strip()
        active = bool(key and not key.startswith("demo_"))
        return Response(
            {
                "gemini_configured": active,
                "chat_model": fast_model("CASE_DIALOGUE_MODEL") if active else "cactus-neural-stage-engine",
                "tts_engine": (
                    os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
                    if active and os.getenv("USE_GEMINI_TTS", "true").lower() in ("1", "true", "yes")
                    else "edge-neural-mp3"
                ),
            }
        )
