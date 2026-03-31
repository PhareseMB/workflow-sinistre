import django_filters
from .models import Dossier


class DossierFilter(django_filters.FilterSet):
    date_sinistre_min = django_filters.DateFilter(field_name="date_sinistre", lookup_expr="gte")
    date_sinistre_max = django_filters.DateFilter(field_name="date_sinistre", lookup_expr="lte")
    created_at_min = django_filters.DateFilter(field_name="created_at", lookup_expr="gte")
    created_at_max = django_filters.DateFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Dossier
        fields = ["statut", "type_sinistre", "created_by", "emplacement_archive",
                  "date_sinistre_min", "date_sinistre_max", "created_at_min", "created_at_max"]