from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DemandeViewSet

router = DefaultRouter()
router.register(r"", DemandeViewSet, basename="demandes")

urlpatterns = [path("", include(router.urls))]