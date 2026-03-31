import csv
import logging
from io import StringIO
from django.http import HttpResponse
from django.db.models import Count
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.models import User, LoginHistory
from apps.users.serializers import UserSerializer, UserCreateSerializer, LoginHistorySerializer
from apps.users.permissions import IsITAdmin
from apps.dossiers.models import Dossier, ParametreSysteme
from apps.dossiers.serializers import ParametreSystemeSerializer
from apps.audit.models import AuditLog
from apps.audit.serializers import AuditLogSerializer
from apps.audit.services import AuditService

logger = logging.getLogger("apps.administration")

def get_client_ip(request):
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    return x_forwarded.split(",")[0] if x_forwarded else request.META.get("REMOTE_ADDR")

class AdminUserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("-date_joined")
    permission_classes = [IsITAdmin]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer

    @action(detail=True, methods=["post"])
    def toggle_active(self, request, pk=None):
        user = self.get_object()
        user.is_active = not user.is_active
        user.save()
        AuditService.log(user=request.user, action="TOGGLE_USER_ACTIVE", model="User",
                         object_id=user.id, new_value={"username": user.username, "is_active": user.is_active},
                         ip_address=get_client_ip(request))
        return Response({"is_active": user.is_active})

    @action(detail=True, methods=["post"])
    def reset_password(self, request, pk=None):
        user = self.get_object()
        new_password = request.data.get("new_password", "Changeme123!")
        user.set_password(new_password)
        user.save()
        AuditService.log(user=request.user, action="RESET_PASSWORD", model="User",
                         object_id=user.id, new_value={"target": user.username},
                         ip_address=get_client_ip(request))
        return Response({"message": "Mot de passe reinitialise."})

    @action(detail=True, methods=["patch"])
    def change_role(self, request, pk=None):
        user = self.get_object()
        role = request.data.get("role")
        if role not in dict(User.ROLE_CHOICES):
            return Response({"error": "Role invalide."}, status=400)
        old_role = user.role
        user.role = role
        user.save()
        AuditService.log(user=request.user, action="CHANGE_ROLE", model="User",
                         object_id=user.id, old_value={"role": old_role}, new_value={"role": role},
                         ip_address=get_client_ip(request))
        return Response({"role": user.role})

class ParametreSystemeView(APIView):
    permission_classes = [IsITAdmin]

    def get(self, request):
        params = ParametreSysteme.get_instance()
        return Response(ParametreSystemeSerializer(params).data)

    def patch(self, request):
        params = ParametreSysteme.get_instance()
        old_data = ParametreSystemeSerializer(params).data
        serializer = ParametreSystemeSerializer(params, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_by=request.user)
            AuditService.log(user=request.user, action="UPDATE_PARAMETRES", model="ParametreSysteme",
                             old_value=old_data, new_value=serializer.data,
                             ip_address=get_client_ip(request))
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

class SystemStatsView(APIView):
    permission_classes = [IsITAdmin]

    def get(self, request):
        return Response({
            "users_actifs": User.objects.filter(is_active=True).count(),
            "users_par_role": list(User.objects.values("role").annotate(count=Count("id"))),
            "dossiers_actifs": Dossier.objects.exclude(statut__in=["cloture", "archive"]).count(),
            "total_logs_audit": AuditLog.objects.count(),
            "actions_frequentes": list(AuditLog.objects.values("action").annotate(count=Count("id")).order_by("-count")[:10]),
        })

class ExportLogsView(APIView):
    permission_classes = [IsITAdmin]

    def get(self, request):
        logs = AuditLog.objects.select_related("user").all()[:1000]
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Utilisateur", "Action", "Modele", "Object ID", "IP", "Timestamp"])
        for log in logs:
            writer.writerow([log.id, log.user.username if log.user else "-",
                             log.action, log.model_concerne, log.object_id,
                             log.adresse_ip, log.timestamp.strftime("%Y-%m-%d %H:%M:%S")])
        response = HttpResponse(output.getvalue(), content_type="text/csv")
        response["Content-Disposition"] = "attachment; filename=audit_logs.csv"
        return response

class LoginHistoryView(APIView):
    permission_classes = [IsITAdmin]

    def get(self, request):
        history = LoginHistory.objects.select_related("user").order_by("-timestamp")[:200]
        return Response(LoginHistorySerializer(history, many=True).data)