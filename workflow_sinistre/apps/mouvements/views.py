import logging
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Mouvement
from .serializers import MouvementSerializer, MouvementCreateSerializer
from apps.users.permissions import IsArchiveAgent
from apps.audit.services import AuditService

logger = logging.getLogger("apps.mouvements")

def get_client_ip(request):
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    return x_forwarded.split(",")[0] if x_forwarded else request.META.get("REMOTE_ADDR")

class MouvementViewSet(viewsets.ModelViewSet):
    queryset = Mouvement.objects.select_related("dossier", "agent_archive", "receptionnaire", "demande").all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["type_mouvement", "dossier", "agent_archive"]
    search_fields = ["dossier__numero_sinistre", "dossier__nom_assure", "observation"]
    ordering_fields = ["date_mouvement", "type_mouvement"]

    def get_serializer_class(self):
        if self.action == "create":
            return MouvementCreateSerializer
        return MouvementSerializer

    def get_permissions(self):
        return [IsArchiveAgent()]

    def perform_create(self, serializer):
        mouvement = serializer.save(agent_archive=self.request.user)
        dossier = mouvement.dossier
        if mouvement.type_mouvement == "sortie":
            dossier.statut = "en_circulation"
            dossier.date_derniere_sortie = timezone.now()
            dossier.save(update_fields=["statut", "date_derniere_sortie"])
        elif mouvement.type_mouvement == "retour":
            dossier.statut = "en_cours"
            dossier.save(update_fields=["statut"])
        AuditService.log(user=self.request.user, action=f"MOUVEMENT_{mouvement.type_mouvement.upper()}",
                         model="Mouvement", object_id=mouvement.id,
                         new_value={"dossier": dossier.numero_sinistre, "type": mouvement.type_mouvement},
                         ip_address=get_client_ip(self.request))