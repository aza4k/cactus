from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import AIConfigView, GoogleAuthView, GuestLoginView, LoginView, MeView, RegisterView, TeamAnalyticsView

urlpatterns = [
    path("guest/", GuestLoginView.as_view(), name="auth-guest"),
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("google/", GoogleAuthView.as_view(), name="auth-google"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("team-analytics/", TeamAnalyticsView.as_view(), name="auth-team-analytics"),
    path("ai-config/", AIConfigView.as_view(), name="auth-ai-config"),
]
