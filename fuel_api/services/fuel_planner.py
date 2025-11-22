 
from dataclasses import dataclass
from typing import List, Tuple
from math import cos, radians, sqrt
from django.conf import settings
from ..models import Truckstop

@dataclass
class ProjectedStation:
    truckstop: Truckstop
    mile_marker: float   # approx miles from route start
    price: float         # USD per gallon
    lat: float
    lon: float

@dataclass
class FuelLeg:
    station: ProjectedStation
    leg_start_mile: float
    leg_end_mile: float
    gallons: float
    cost: float

def _approx_distance_miles(lat1, lon1, lat2, lon2) -> float:
    """
    Very rough planar distance for small areas. Enough for along-route projection.
    """
    x = (lon2 - lon1) * cos(radians((lat1 + lat2) / 2))
    y = (lat2 - lat1)
    return 69.0 * sqrt(x * x + y * y)  # 1 deg ~ 69 miles

def _cumulative_distances(coords: List[Tuple[float, float]]) -> List[float]:
    cum = [0.0]
    for i in range(1, len(coords)):
        lat1, lon1 = coords[i-1]
        lat2, lon2 = coords[i]
        d = _approx_distance_miles(lat1, lon1, lat2, lon2)
        cum.append(cum[-1] + d)
    return cum

def project_stations_onto_route(
    coordinates: List[Tuple[float, float]],
    stations: List[Truckstop],
) -> List[ProjectedStation]:
    """
    For each station, find the closest route vertex and take its cumulative
    distance as the mile marker.
    """
    cum_dists = _cumulative_distances(coordinates)
    projected: List[ProjectedStation] = []

    for ts in stations:
        if ts.latitude is None or ts.longitude is None:
            continue
        lat_s, lon_s = ts.latitude, ts.longitude

        best_idx = None
        best_dist = float("inf")
        for i, (lat, lon) in enumerate(coordinates):
            d = _approx_distance_miles(lat_s, lon_s, lat, lon)
            if d < best_dist:
                best_dist = d
                best_idx = i

        if best_idx is None:
            continue

        mile = cum_dists[best_idx]
        projected.append(
            ProjectedStation(
                truckstop=ts,
                mile_marker=mile,
                price=float(ts.retail_price),
                lat=ts.latitude,
                lon=ts.longitude,
            )
        )

    # sort along route
    projected.sort(key=lambda s: s.mile_marker)
    return projected

def plan_fuel_stops(
    total_distance_miles: float,
    projected_stations: List[ProjectedStation],
    mpg: float = None,
    max_range_miles: float = None,
) -> Tuple[List[FuelLeg], float]:
    """
    Simple greedy heuristic:
      - always choose the cheapest reachable station ahead within max_range
      - buy enough fuel at each stop to reach the next chosen stop.
    """
    if mpg is None:
        mpg = settings.FUEL_MPG
    if max_range_miles is None:
        max_range_miles = settings.FUEL_MAX_RANGE_MILES

    if not projected_stations:
        raise ValueError("No fuel stations available along route")

    # Filter stations that lie along the route
    stations = [s for s in projected_stations
                if 0.0 <= s.mile_marker <= total_distance_miles]

    if not stations:
        raise ValueError("No stations on the route corridor")

    legs: List[FuelLeg] = []
    total_cost = 0.0
    current_mile = 0.0

    # safety check: can we ever reach the end?
    if total_distance_miles > max_range_miles * 2 and len(stations) < 2:
        raise ValueError("Route too long for given range and available stations")

    while total_distance_miles - current_mile > max_range_miles:
        # stations reachable from current position
        reachable = [
            s for s in stations
            if current_mile < s.mile_marker <= current_mile + max_range_miles
        ]
        if not reachable:
            raise ValueError(
                f"No reachable gas station between {current_mile:.1f} and "
                f"{current_mile + max_range_miles:.1f} miles"
            )

        # pick the cheapest within range
        chosen = min(reachable, key=lambda s: s.price)

        leg_start = current_mile
        leg_end = chosen.mile_marker
        leg_distance = leg_end - leg_start

        gallons = leg_distance / mpg
        cost = gallons * chosen.price
        total_cost += cost

        legs.append(
            FuelLeg(
                station=chosen,
                leg_start_mile=leg_start,
                leg_end_mile=leg_end,
                gallons=gallons,
                cost=cost,
            )
        )

        current_mile = chosen.mile_marker

    # last leg from last stop (or start) to destination
    remaining = total_distance_miles - current_mile
    if remaining > 0:
        # buy at last chosen station (or cheapest station near end)
        if legs:
            last_station = legs[-1].station
        else:
            last_station = min(stations, key=lambda s: abs(s.mile_marker - total_distance_miles))

        gallons = remaining / mpg
        cost = gallons * last_station.price
        total_cost += cost

        legs.append(
            FuelLeg(
                station=last_station,
                leg_start_mile=current_mile,
                leg_end_mile=total_distance_miles,
                gallons=gallons,
                cost=cost,
            )
        )

    return legs, total_cost
