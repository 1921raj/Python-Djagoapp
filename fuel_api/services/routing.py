 
import requests
from dataclasses import dataclass
from typing import List, Tuple
from django.conf import settings

@dataclass
class RouteResult:
    distance_miles: float
    duration_seconds: float
    geometry: dict          # GeoJSON LineString
    coordinates: List[Tuple[float, float]]  # (lat, lon) ordered

def get_route(start_lat: float, start_lon: float,
              end_lat: float, end_lon: float) -> RouteResult:
    """
    Uses OSRM public server to get a route.
    Returns distance (miles), duration (seconds), and geojson geometry.
    """
    base = settings.OSRM_BASE_URL.rstrip("/")
    coords = f"{start_lon},{start_lat};{end_lon},{end_lat}"
    url = f"{base}/route/v1/driving/{coords}"
    params = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "false",
        "annotations": "distance",
    }
    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    if not data.get("routes"):
        raise ValueError("No route found")
    route = data["routes"][0]

    distance_meters = route["distance"]
    duration_seconds = route["duration"]
    distance_miles = distance_meters / 1609.344

    geometry = route["geometry"]
    # OSRM geojson coords: [lon, lat]
    coordinates = [(lat, lon) for lon, lat in geometry["coordinates"]]

    return RouteResult(
        distance_miles=distance_miles,
        duration_seconds=duration_seconds,
        geometry=geometry,
        coordinates=coordinates,
    )
