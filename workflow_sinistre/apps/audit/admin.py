from django.contrib import admin
from .models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ["user", "action", "model_concerne", "adresse_ip", "timestamp"]
    list_filter = ["action", "model_concerne"]
    readonly_fields = ["user", "action", "model_concerne", "object_id",
                       "ancienne_valeur", "nouvelle_valeur", "adresse_ip", "timestamp"]