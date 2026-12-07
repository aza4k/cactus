from django.urls import path
from .views import (
    AchievementsCabinetView,
    CalibrationConfigView,
    CityFeedView,
    LeaderboardsView,
    ProgressionOverviewView,
    SubmitCalibrationView,
    TeammateNotificationsView,
)

urlpatterns = [
    path("calibration-config/", CalibrationConfigView.as_view(), name="calibration-config"),
    path("calibration/", CalibrationConfigView.as_view(), name="calibration-config-alias"),
    path("calibrate/", SubmitCalibrationView.as_view(), name="calibrate-submit"),
    path("calibration/submit/", SubmitCalibrationView.as_view(), name="calibrate-submit-alias"),
    path("overview/", ProgressionOverviewView.as_view(), name="progression-overview"),
    path("achievements/", AchievementsCabinetView.as_view(), name="achievements-cabinet"),
    path("leaderboards/", LeaderboardsView.as_view(), name="leaderboards"),
    path("city-feed/", CityFeedView.as_view(), name="city-feed"),
    path("notifications/", TeammateNotificationsView.as_view(), name="teammate-notifications"),
]
