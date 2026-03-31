from django.db import models
from django.conf import settings
from django.utils import timezone


class ParametreSysteme(models.Model):
    delai_retard_jours = models.IntegerField(default=30)
    statuts_personnalises = models.JSONField(default=list)
    types_sinistre = models.JSONField(default=list)
    emplacements_archive = models.JSONField(default=list)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, blank=True)

    class Meta:
        db_table = "parametres_systeme"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_instance(cls):
        obj, _ = cls.objects.get_or_create(pk=1, defaults={
            "delai_retard_jours": 30,
            "statuts_personnalises": ["En attente", "En cours", "Cloture", "En retard"],
            "types_sinistre": ["Incendie", "Inondation", "Vol", "Accident", "Degats des eaux"],
            "emplacements_archive": ["Salle A - Rayon 1", "Salle A - Rayon 2", "Salle B - Rayon 1", "Salle C"],
        })
        return obj


class Dossier(models.Model):
    STATUT_CHOICES = [
        ("en_attente", "En attente"),
        ("en_cours", "En cours"),
        ("en_circulation", "En circulation"),
        ("en_retard", "En retard"),
        ("cloture", "Cloture"),
        ("archive", "Archive"),
    ]

    numero_sinistre = models.CharField(max_length=50, unique=True, db_index=True)
    nom_assure = models.CharField(max_length=200, db_index=True)
    date_sinistre = models.DateField(db_index=True)
    type_sinistre = models.CharField(max_length=100, db_index=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="en_attente", db_index=True)
    emplacement_archive = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, related_name="dossiers_crees")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    date_derniere_sortie = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "dossiers"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.numero_sinistre} - {self.nom_assure}"

    def verifier_retard(self):
        if self.statut == "en_circulation" and self.date_derniere_sortie:
            params = ParametreSysteme.get_instance()
            delta = timezone.now() - self.date_derniere_sortie
            if delta.days > params.delai_retard_jours:
                self.statut = "en_retard"
                self.save(update_fields=["statut"])
                return True
        return False

    @property
    def est_en_circulation(self):
        return self.statut == "en_circulation"