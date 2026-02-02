from rest_framework import serializers
from .models import FlightLog

class FlightLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = FlightLog
        fields = '__all__'
        read_only_fields = ['stability_score', 'is_critical', 'is_unstable', 'anomalies', 'uploaded_at', 'filename']
