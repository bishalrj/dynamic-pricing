# travel_time.py
import random
from typing import Tuple
from .config import DISTANCE_MATRIX, TIME_MATRIX

def estimate_trip(pickup_zone: str, dropoff_zone: str, weather: str, traffic: str) -> Tuple[float, float]:
    """
    Estimates the distance and duration of a trip between two zones.
    Adds variability based on weather and traffic conditions.
    
    Returns:
        tuple: (distance_in_miles, travel_time_in_minutes)
    """
    base_dist_km = DISTANCE_MATRIX[pickup_zone][dropoff_zone]
    base_time_min = TIME_MATRIX[pickup_zone][dropoff_zone]
    
    # Random Gaussian variability
    base_dist_km *= random.gauss(1.0, 0.05)
    base_time_min *= random.gauss(1.0, 0.1)
    
    # Traffic multipliers
    traffic_multiplier = {
        "low": 0.8,
        "medium": 1.0,
        "high": 1.6
    }.get(traffic, 1.0)
    
    # Weather multipliers
    weather_multiplier = {
        "clear": 1.0,
        "cloudy": 1.05,
        "rain": 1.3
    }.get(weather, 1.0)
    
    adjusted_time_min = base_time_min * traffic_multiplier * weather_multiplier
    
    # Convert km to miles to match NYC Taxi dataset standard
    dist_miles = base_dist_km * 0.621371
    
    return max(0.1, round(dist_miles, 2)), max(1.0, round(adjusted_time_min, 2))
