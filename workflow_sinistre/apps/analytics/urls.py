from django.urls import path
from .views import (DashboardKPIView, EvolutionMensuelleView, RepartitionStatutView,
                    RepartitionTypeSinistreView, RepartitionRedacteurView, VolumeArchivesView, StatsDossiersView)

urlpatterns = [
    path("kpis/", DashboardKPIView.as_view(), name="analytics-kpis"),
    path("evolution/", EvolutionMensuelleView.as_view(), name="analytics-evolution"),
    path("repartition-statut/", RepartitionStatutView.as_view(), name="analytics-statut"),
    path("repartition-type/", RepartitionTypeSinistreView.as_view(), name="analytics-type"),
    path("repartition-redacteur/", RepartitionRedacteurView.as_view(), name="analytics-redacteur"),
    path("volume-archives/", VolumeArchivesView.as_view(), name="analytics-volume"),
    path("stats-dossiers/", StatsDossiersView.as_view(), name="analytics-stats"),
]