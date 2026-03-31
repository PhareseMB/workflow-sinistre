from django.contrib import admin
from .models import Demande

@admin.register(Demande)
class DemandeAdmin(admin.ModelAdmin):
    list_display = ["id", "dossier", "demandeur", "urgence", "statut", "date_demande"]
    list_filter = ["statut", "urgence"]