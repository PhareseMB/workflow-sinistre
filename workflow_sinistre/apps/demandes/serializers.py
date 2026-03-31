from rest_framework import serializers
from .models import Demande
from apps.users.serializers import UserSerializer
from apps.dossiers.serializers import DossierSerializer

class DemandeSerializer(serializers.ModelSerializer):
    demandeur_detail = UserSerializer(source="demandeur", read_only=True)
    dossier_detail = DossierSerializer(source="dossier", read_only=True)
    traite_par_detail = UserSerializer(source="traite_par", read_only=True)

    class Meta:
        model = Demande
        fields = "__all__"
        read_only_fields = ["demandeur", "date_demande", "traite_par", "date_traitement"]

class DemandeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Demande
        fields = ["dossier", "motif", "urgence"]

class DemandeTraiterSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["approuver", "refuser"])
    commentaire = serializers.CharField(required=False, allow_blank=True)