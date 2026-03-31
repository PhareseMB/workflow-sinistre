import django_filters
from .models import Demande


class DemandeFilter(django_filters.FilterSet):
    date_after = django_filters.DateTimeFilter(field_name='date_demande', lookup_expr='gte')
    date_before = django_filters.DateTimeFilter(field_name='date_demande', lookup_expr='lte')

    class Meta:
        model = Demande
        fields = {
            'statut': ['exact'],
            'urgence': ['exact'],
            'motif': ['exact'],
            'demandeur': ['exact'],
            'dossier': ['exact'],
        }
