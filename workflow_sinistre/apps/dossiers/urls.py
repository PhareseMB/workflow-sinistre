from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DossierViewSet, DossierImportView

router = DefaultRouter()
router.register(r'', DossierViewSet, basename='dossiers')

urlpatterns = [
    path('import/', DossierImportView.as_view(), name='dossiers-import'),
    path('', include(router.urls)),
]
