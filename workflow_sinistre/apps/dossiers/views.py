import logging
from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Dossier, ParametreSysteme
from .serializers import DossierSerializer, DossierCreateSerializer, ParametreSystemeSerializer
from .filters import DossierFilter
from .imports import importer_dossiers
from apps.users.permissions import IsAdminOrITAdmin, IsArchiveAgent
from apps.audit.services import AuditService

logger = logging.getLogger("apps.dossiers")


def get_client_ip(request):
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    return x_forwarded.split(",")[0] if x_forwarded else request.META.get("REMOTE_ADDR")


class DossierViewSet(viewsets.ModelViewSet):
    queryset = Dossier.objects.select_related("created_by").all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = DossierFilter
    search_fields = ["numero_sinistre", "nom_assure", "type_sinistre"]
    ordering_fields = ["created_at", "date_sinistre", "numero_sinistre", "nom_assure"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "create":
            return DossierCreateSerializer
        return DossierSerializer

    def get_permissions(self):
        if self.action == "destroy":
            return [IsAdminOrITAdmin()]
        if self.action in ["create", "update", "partial_update"]:
            return [IsArchiveAgent()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        dossier = serializer.save(created_by=self.request.user)
        AuditService.log(user=self.request.user, action="CREATE_DOSSIER",
                         model="Dossier", object_id=dossier.id,
                         new_value={"numero_sinistre": dossier.numero_sinistre},
                         ip_address=get_client_ip(self.request))

    def perform_update(self, serializer):
        old = DossierSerializer(self.get_object()).data
        dossier = serializer.save()
        AuditService.log(user=self.request.user, action="UPDATE_DOSSIER",
                         model="Dossier", object_id=dossier.id,
                         old_value=old, new_value=DossierSerializer(dossier).data,
                         ip_address=get_client_ip(self.request))

    @action(detail=False, methods=["post"], permission_classes=[IsAdminOrITAdmin])
    def check_retards(self, request):
        en_circulation = Dossier.objects.filter(statut="en_circulation")
        count = sum(1 for d in en_circulation if d.verifier_retard())
        return Response({"message": f"{count} dossier(s) marques en retard.", "count": count})


class DossierImportView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser]

    def post(self, request):
        fichier = request.FILES.get('fichier')
        if not fichier:
            return Response({'error': 'Aucun fichier fourni.'}, status=400)
        if not fichier.name.endswith(('.xlsx', '.xls')):
            return Response({'error': 'Format invalide. Utilisez un fichier .xlsx'}, status=400)
        try:
            resultats = importer_dossiers(fichier, request.user)
            return Response(resultats, status=200)
        except ValueError as e:
            return Response({'error': str(e)}, status=400)