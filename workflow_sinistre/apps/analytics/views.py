import logging
from datetime import timedelta
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDate
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.dossiers.models import Dossier
from apps.demandes.models import Demande
from apps.mouvements.models import Mouvement
from apps.users.models import User

logger = logging.getLogger("apps.analytics")

class DashboardKPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()
        total = Dossier.objects.count()
        return Response({
            "total_dossiers": total,
            "en_circulation": Dossier.objects.filter(statut="en_circulation").count(),
            "en_retard": Dossier.objects.filter(statut="en_retard").count(),
            "clotures": Dossier.objects.filter(statut="cloture").count(),
            "demandes_en_attente": Demande.objects.filter(statut="en_attente").count(),
            "demandes_urgentes": Demande.objects.filter(statut="en_attente", urgence="tres_urgente").count(),
            "mouvements_ce_mois": Mouvement.objects.filter(
                date_mouvement__month=now.month, date_mouvement__year=now.year).count(),
            "taux_retard": round((Dossier.objects.filter(statut="en_retard").count() / total * 100), 1) if total else 0,
        })

class EvolutionMensuelleView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        months = int(request.query_params.get("months", 12))
        start = timezone.now() - timedelta(days=months * 30)
        dossiers = list(Dossier.objects.filter(created_at__gte=start)
                        .annotate(mois=TruncMonth("created_at"))
                        .values("mois").annotate(count=Count("id")).order_by("mois"))
        mouvements = list(Mouvement.objects.filter(date_mouvement__gte=start)
                          .annotate(mois=TruncMonth("date_mouvement"))
                          .values("mois", "type_mouvement").annotate(count=Count("id")).order_by("mois"))
        return Response({"dossiers_par_mois": dossiers, "mouvements_par_mois": mouvements})

class RepartitionStatutView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(list(Dossier.objects.values("statut").annotate(count=Count("id")).order_by("-count")))

class RepartitionTypeSinistreView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(list(Dossier.objects.values("type_sinistre").annotate(count=Count("id")).order_by("-count")))

class RepartitionRedacteurView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(list(Dossier.objects.filter(created_by__isnull=False)
                             .values("created_by__first_name", "created_by__last_name", "created_by__username")
                             .annotate(count=Count("id")).order_by("-count")[:10]))

class VolumeArchivesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        days = int(request.query_params.get("days", 30))
        start = timezone.now() - timedelta(days=days)
        return Response(list(Mouvement.objects.filter(date_mouvement__gte=start)
                             .annotate(jour=TruncDate("date_mouvement"))
                             .values("jour", "type_mouvement").annotate(count=Count("id")).order_by("jour")))

class StatsDossiersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Dossier.objects.all()
        if request.query_params.get("type_sinistre"):
            qs = qs.filter(type_sinistre=request.query_params["type_sinistre"])
        if request.query_params.get("statut"):
            qs = qs.filter(statut=request.query_params["statut"])
        if request.query_params.get("redacteur"):
            qs = qs.filter(created_by_id=request.query_params["redacteur"])
        if request.query_params.get("date_debut"):
            qs = qs.filter(created_at__date__gte=request.query_params["date_debut"])
        if request.query_params.get("date_fin"):
            qs = qs.filter(created_at__date__lte=request.query_params["date_fin"])
        return Response({
            "total": qs.count(),
            "par_statut": list(qs.values("statut").annotate(count=Count("id"))),
            "par_type": list(qs.values("type_sinistre").annotate(count=Count("id"))),
        })