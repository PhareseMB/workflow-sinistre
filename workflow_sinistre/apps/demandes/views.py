import logging
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Demande
from .serializers import DemandeSerializer, DemandeCreateSerializer, DemandeTraiterSerializer
from apps.users.permissions import IsArchiveAgent
from apps.audit.services import AuditService

logger = logging.getLogger("apps.demandes")

def get_client_ip(request):
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    return x_forwarded.split(",")[0] if x_forwarded else request.META.get("REMOTE_ADDR")

class DemandeViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["statut", "urgence", "dossier", "demandeur"]
    search_fields = ["dossier__numero_sinistre", "dossier__nom_assure", "motif"]
    ordering_fields = ["date_demande", "urgence", "statut"]

    def get_queryset(self):
        user = self.request.user
        qs = Demande.objects.select_related("dossier", "demandeur", "traite_par").all()
        if user.role == "redacteur":
            qs = qs.filter(demandeur=user)
        return qs

    def get_serializer_class(self):
        if self.action == "create":
            return DemandeCreateSerializer
        return DemandeSerializer

    def get_permissions(self):
        if self.action == "traiter":
            return [IsArchiveAgent()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        demande = serializer.save(demandeur=self.request.user)
        AuditService.log(user=self.request.user, action="CREATE_DEMANDE",
                         model="Demande", object_id=demande.id,
                         new_value={"dossier": demande.dossier.numero_sinistre, "urgence": demande.urgence},
                         ip_address=get_client_ip(self.request))

    @action(detail=True, methods=["post"], permission_classes=[IsArchiveAgent])
    def traiter(self, request, pk=None):
        demande = self.get_object()
        serializer = DemandeTraiterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        if demande.statut != "en_attente":
            return Response({"error": "Cette demande a deja ete traitee."}, status=400)
        action_val = serializer.validated_data["action"]
        demande.statut = "approuvee" if action_val == "approuver" else "refusee"
        demande.traite_par = request.user
        demande.date_traitement = timezone.now()
        demande.commentaire_traitement = serializer.validated_data.get("commentaire", "")
        demande.save()
        AuditService.log(user=request.user, action=f"TRAITER_DEMANDE_{action_val.upper()}",
                         model="Demande", object_id=demande.id,
                         new_value={"statut": demande.statut},
                         ip_address=get_client_ip(request))
        return Response(DemandeSerializer(demande).data)