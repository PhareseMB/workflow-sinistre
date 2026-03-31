import django_filters
from .models import AuditLog


class AuditLogFilter(django_filters.FilterSet):
    date_after = django_filters.DateTimeFilter(field_name='timestamp', lookup_expr='gte')
    date_before = django_filters.DateTimeFilter(field_name='timestamp', lookup_expr='lte')

    class Meta:
        model = AuditLog
        fields = {
            'action': ['exact'],
            'modele_concerne': ['exact'],
            'utilisateur': ['exact'],
            'username_snapshot': ['icontains'],
        }
