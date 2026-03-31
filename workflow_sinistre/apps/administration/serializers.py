from rest_framework import serializers
from .models import ParametreSysteme


class ParametreSystemeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParametreSysteme
        fields = '__all__'
        read_only_fields = ['id', 'updated_at', 'updated_by']
