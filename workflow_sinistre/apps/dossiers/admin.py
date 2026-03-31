from django.contrib import admin
from .models import Dossier, ParametreSysteme

@admin.register(Dossier)
class DossierAdmin(admin.ModelAdmin):
    list_display = ["numero_sinistre", "nom_assure", "type_sinistre", "statut", "created_at"]
    list_filter = ["statut", "type_sinistre"]
    search_fields = ["numero_sinistre", "nom_assure"]

@admin.register(ParametreSysteme)
class ParametreSystemeAdmin(admin.ModelAdmin):
    list_display = ["delai_retard_jours", "updated_at"]