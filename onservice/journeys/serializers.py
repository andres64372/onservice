from rest_framework import serializers

from .models import Journey

class JourneySerializer(serializers.ModelSerializer):

    class Meta:
        model = Journey
        fields = '__all__'

class JourneySearchSerializer(serializers.Serializer):
    connections = serializers.IntegerField()
    path = serializers.ListField(child=JourneySerializer())

class JourneySearchSerializerList(serializers.Serializer):
    count = serializers.IntegerField()
    results = serializers.ListField(child=JourneySearchSerializer())