from django.urls import path

from .views import CompanionChatView, CompanionClearView, CompanionView

urlpatterns = [
    path("", CompanionView.as_view(), name="companion"),
    path("chat/", CompanionChatView.as_view(), name="companion-chat"),
    path("clear/", CompanionClearView.as_view(), name="companion-clear"),
]
