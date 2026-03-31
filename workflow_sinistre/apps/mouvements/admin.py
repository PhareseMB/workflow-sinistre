from django.contrib import admin
from .models import Mouvement

@admin.register(Mouvement)
class MouvementAdmin(admin.ModelAdmin):
    list_display = ["dossier", "type_mouvement", "agent_archive", "date_mouvement"]
    list_filter = ["type_mouvement"]