from rest_framework import serializers
from .models import Dossier, ParametreSysteme
from apps.users.serializers import UserSerializer


class DossierSerializer(serializers.ModelSerializer):
    created_by_detail = UserSerializer(source="created_by", read_only=True)
    est_en_circulation = serializers.ReadOnlyField()

    class Meta:
        model = Dossier
        fields = "__all__"
        read_only_fields = ["created_by", "created_at", "updated_at"]


class DossierCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dossier
        fields = ["numero_sinistre", "nom_assure", "date_sinistre", "type_sinistre",
                  "emplacement_archive", "description"]

    def validate_numero_sinistre(self, value):
        if Dossier.objects.filter(numero_sinistre=value).exists():
            raise serializers.ValidationError("Ce numero de sinistre existe deja.")
        return value


class ParametreSystemeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParametreSysteme
        fields = "__all__"
        read_only_fields = ["updated_at", "updated_by"]