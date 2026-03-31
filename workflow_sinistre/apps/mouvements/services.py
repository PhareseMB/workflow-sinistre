import logging
from django.db import transaction
from django.utils import timezone
from .models import Mouvement
from apps.dossiers.models import Dossier

logger = logging.getLogger('apps.mouvements')


class MouvementService:
    @staticmethod
    @transaction.atomic
    def enregistrer_sortie(dossier: Dossier, agent, receptionnaire=None,
                           receptionnaire_nom='', observation='', demande=None) -> Mouvement:
        mouvement = Mouvement.objects.create(
            dossier=dossier,
            type_mouvement='sortie',
            agent_archive=agent,
            receptionnaire=receptionnaire,
            receptionnaire_nom=receptionnaire_nom,
            observation=observation,
            demande=demande,
        )
        dossier.statut = 'en_circulation'
        dossier.date_derniere_sortie = timezone.now()
        dossier.save(update_fields=['statut', 'date_derniere_sortie'])
        logger.info(f"Sortie enregistrée: dossier {dossier.numero_sinistre}")
        return mouvement

    @staticmethod
    @transaction.atomic
    def enregistrer_retour(dossier: Dossier, agent, observation='',
                           emplacement_retour='') -> Mouvement:
        mouvement = Mouvement.objects.create(
            dossier=dossier,
            type_mouvement='retour',
            agent_archive=agent,
            observation=observation,
        )
        dossier.statut = 'disponible'
        if emplacement_retour:
            dossier.emplacement_archive = emplacement_retour
        dossier.save(update_fields=['statut', 'emplacement_archive'])

        # Clôturer demande associée si présente
        from apps.demandes.models import Demande
        dernier_mouvement_sortie = Mouvement.objects.filter(
            dossier=dossier, type_mouvement='sortie'
        ).order_by('-date_mouvement').first()
        if dernier_mouvement_sortie and dernier_mouvement_sortie.demande:
            demande = dernier_mouvement_sortie.demande
            demande.statut = 'cloturee'
            demande.save(update_fields=['statut'])

        logger.info(f"Retour enregistré: dossier {dossier.numero_sinistre}")
        return mouvement
