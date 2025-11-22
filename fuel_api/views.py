 
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings

from .models import Truckstop
from .serializers import RouteRequestSerializer, FuelStopSerializer
from .services.geocoding import geocode_address
from .services.routing import get_route
from .services.fuel_planner import project_stations_onto_route, plan_fuel_stops

class FuelPlanView(APIView):
    """
    POST /api/fuel-plan/
    Body: { "start": "address in USA", "end": "address in USA" }
    """

    def post(self, request, *args, **kwargs):
        serializer = RouteRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        start_address = serializer.validated_data["start"]
        end_address = serializer.validated_data["end"]

        try:
            start_lat, start_lon = geocode_address(start_address)
            end_lat, end_lon = geocode_address(end_address)
        except Exception as e:
            return Response(
                {"detail": f"Geocoding failed: {e}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            route = get_route(start_lat, start_lon, end_lat, end_lon)
        except Exception as e:
            return Response(
                {"detail": f"Routing failed: {e}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Use all truckstops with coordinates
        truckstops = list(
            Truckstop.objects.filter(latitude__isnull=False, longitude__isnull=False)
        )

        try:
            projected = project_stations_onto_route(route.coordinates, truckstops)
            legs, total_cost = plan_fuel_stops(
                total_distance_miles=route.distance_miles,
                projected_stations=projected,
                mpg=settings.FUEL_MPG,
                max_range_miles=settings.FUEL_MAX_RANGE_MILES,
            )
        except Exception as e:
            # Improve error message with suggestion
            error_msg = str(e)
            if "No reachable gas station" in error_msg:
                error_msg += " - Please ensure route segments are within your vehicle's max fuel range or add more truckstop data."
            return Response(
                {"detail": f"Fuel planning failed: {error_msg}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        fuel_stops_payload = []
        for leg in legs:
            s = leg.station
            fuel_stops_payload.append({
                "truckstop_id": s.truckstop.id,
                "name": s.truckstop.name,
                "address": s.truckstop.address,
                "city": s.truckstop.city,
                "state": s.truckstop.state,
                "latitude": s.lat,
                "longitude": s.lon,
                "mile_marker": round(s.mile_marker, 2),
                "price": round(s.price, 3),
                "gallons_purchased": round(leg.gallons, 2),
                "cost_usd": round(leg.cost, 2),
            })

        response = {
            "start": {
                "address": start_address,
                "lat": start_lat,
                "lon": start_lon,
            },
            "end": {
                "address": end_address,
                "lat": end_lat,
                "lon": end_lon,
            },
            "route": {
                "distance_miles": round(route.distance_miles, 2),
                "duration_seconds": int(route.duration_seconds),
                "geometry": route.geometry,  # GeoJSON LineString
            },
            "vehicle": {
                "max_range_miles": settings.FUEL_MAX_RANGE_MILES,
                "mpg": settings.FUEL_MPG,
            },
            "fuel_stops": fuel_stops_payload,
            "total_fuel_cost_usd": round(total_cost, 2),
        }

        return Response(response, status=status.HTTP_200_OK)
