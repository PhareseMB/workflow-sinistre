from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MouvementViewSet

router = DefaultRouter()
router.register(r"", MouvementViewSet, basename="mouvements")

urlpatterns = [path("", include(router.urls))]