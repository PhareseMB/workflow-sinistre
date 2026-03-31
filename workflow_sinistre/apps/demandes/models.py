from django.db import models
from django.conf import settings

class Demande(models.Model):
    URGENCE_CHOICES = [
        ("normale", "Normale"),
        ("urgente", "Urgente"),
        ("tres_urgente", "Tres urgente"),
    ]
    STATUT_CHOICES = [
        ("en_attente", "En attente"),
        ("approuvee", "Approuvee"),
        ("refusee", "Refusee"),
        ("traitee", "Traitee"),
        ("annulee", "Annulee"),
    ]
    dossier = models.ForeignKey("dossiers.Dossier", on_delete=models.CASCADE, related_name="demandes")
    demandeur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="demandes")
    motif = models.TextField()
    urgence = models.CharField(max_length=20, choices=URGENCE_CHOICES, default="normale", db_index=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="en_attente", db_index=True)
    date_demande = models.DateTimeField(auto_now_add=True, db_index=True)
    date_traitement = models.DateTimeField(null=True, blank=True)
    traite_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, blank=True, related_name="demandes_traitees")
    commentaire_traitement = models.TextField(blank=True)

    class Meta:
        db_table = "demandes"
        ordering = ["-date_demande"]

    def __str__(self):
        return f"Demande #{self.id} - {self.dossier.numero_sinistre} ({self.statut})"