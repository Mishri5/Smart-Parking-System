
from django.urls import path
from .views import (
    home,
    user_dashboard,
    admin_dashboard,
    logout_view,
    admin_profile,
    reports_analytics,
    profile,
)

urlpatterns = [
    path("", home, name="home"),
    path("user-dashboard/", user_dashboard, name="user_dashboard"),
    path("admin-dashboard/", admin_dashboard, name="admin_dashboard"),
    path("logout/", logout_view, name="logout"),
    path("admin-profile/", admin_profile, name="admin_profile"),
    path("reports-analytics/", reports_analytics, name="reports_analytics"),
    path("profile/", profile, name="profile"),
]
