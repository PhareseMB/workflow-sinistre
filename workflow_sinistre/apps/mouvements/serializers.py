from rest_framework import serializers
from .models import Mouvement
from apps.users.serializers import UserSerializer
from apps.dossiers.serializers import DossierSerializer

class MouvementSerializer(serializers.ModelSerializer):
    dossier_detail = DossierSerializer(source="dossier", read_only=True)
    agent_archive_detail = UserSerializer(source="agent_archive", read_only=True)
    receptionnaire_detail = UserSerializer(source="receptionnaire", read_only=True)

    class Meta:
        model = Mouvement
        fields = "__all__"
        read_only_fields = ["agent_archive", "date_mouvement"]

class MouvementCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mouvement
        fields = ["dossier", "type_mouvement", "receptionnaire", "demande", "observation"]

    def validate(self, data):
        dossier = data["dossier"]
        type_mv = data["type_mouvement"]
        if type_mv == "sortie" and dossier.est_en_circulation:
            raise serializers.ValidationError(
                "Ce dossier est deja en circulation. Retour requis avant nouvelle sortie.")
        if type_mv == "retour" and not dossier.est_en_circulation:
            raise serializers.ValidationError("Ce dossier n est pas en circulation.")
        return data