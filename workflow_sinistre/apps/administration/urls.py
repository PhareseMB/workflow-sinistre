from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AdminUserViewSet, ParametreSystemeView, SystemStatsView, ExportLogsView, LoginHistoryView

router = DefaultRouter()
router.register(r"users", AdminUserViewSet, basename="admin-users")

urlpatterns = [
    path("", include(router.urls)),
    path("parametres/", ParametreSystemeView.as_view(), name="parametres"),
    path("stats/", SystemStatsView.as_view(), name="system-stats"),
    path("export-logs/", ExportLogsView.as_view(), name="export-logs"),
    path("login-history/", LoginHistoryView.as_view(), name="login-history"),
]