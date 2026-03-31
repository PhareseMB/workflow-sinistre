from django.db import models
from django.conf import settings

class Mouvement(models.Model):
    TYPE_CHOICES = [
        ("sortie", "Sortie"),
        ("retour", "Retour"),
    ]
    dossier = models.ForeignKey("dossiers.Dossier", on_delete=models.CASCADE, related_name="mouvements")
    type_mouvement = models.CharField(max_length=10, choices=TYPE_CHOICES, db_index=True)
    agent_archive = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                      null=True, related_name="mouvements_effectues")
    receptionnaire = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                       null=True, blank=True, related_name="mouvements_recus")
    demande = models.ForeignKey("demandes.Demande", on_delete=models.SET_NULL,
                                null=True, blank=True, related_name="mouvements")
    date_mouvement = models.DateTimeField(auto_now_add=True, db_index=True)
    observation = models.TextField(blank=True)

    class Meta:
        db_table = "mouvements"
        ordering = ["-date_mouvement"]

    def __str__(self):
        return f"{self.type_mouvement} - {self.dossier.numero_sinistre} - {self.date_mouvement}"