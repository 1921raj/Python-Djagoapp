 
from rest_framework import serializers
from .models import Truckstop

class RouteRequestSerializer(serializers.Serializer):
    start = serializers.CharField()
    end = serializers.CharField()

class FuelStopSerializer(serializers.Serializer):
    truckstop_id = serializers.IntegerField()
    name = serializers.CharField()
    address = serializers.CharField()
    city = serializers.CharField()
    state = serializers.CharField()
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()
    mile_marker = serializers.FloatField()
    price = serializers.FloatField()
    gallons_purchased = serializers.FloatField()
    cost_usd = serializers.FloatField()

class TruckstopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Truckstop
        fields = [
            'id',
            'opis_truckstop_id',
            'name',
            'address',
            'city',
            'state',
            'retail_price',
            'latitude',
            'longitude',
        ]
