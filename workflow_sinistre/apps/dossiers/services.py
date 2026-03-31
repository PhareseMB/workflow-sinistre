import logging
from django.db import transaction
from .models import Dossier, ParametreSysteme

logger = logging.getLogger('apps.dossiers')


class DossierService:
    @staticmethod
    @transaction.atomic
    def create_dossier(data: dict, created_by=None) -> Dossier:
        dossier = Dossier.objects.create(**data)
        logger.info(f"Dossier créé: {dossier.numero_sinistre}")
        return dossier

    @staticmethod
    def marquer_en_retard_batch():
        from django.utils import timezone
        params = ParametreSysteme.get_instance()
        from datetime import timedelta
        seuil = timezone.now() - timedelta(days=params.delai_retard_jours)
        updated = Dossier.objects.filter(
            statut='en_circulation',
            date_derniere_sortie__lt=seuil
        ).update(statut='en_retard')
        logger.info(f"{updated} dossiers marqués en retard")
        return updated

    @staticmethod
    def get_stats():
        from django.db.models import Count
        stats = Dossier.objects.aggregate(
            total=Count('id'),
        )
        by_status = dict(
            Dossier.objects.values('statut').annotate(count=Count('id')).values_list('statut', 'count')
        )
        stats['by_status'] = by_status
        return stats
