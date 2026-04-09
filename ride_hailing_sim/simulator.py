# simulator.py
import random
from datetime import datetime, timedelta
from typing import Dict, Any, Generator, List
from .config import ZONES, WEATHER_CONDITIONS, WEATHER_PROBS, TRAFFIC_LEVELS, MORNING_PEAK, EVENING_PEAK
from .travel_time import estimate_trip

class RideHailingSimulator:
    def __init__(self, start_time: datetime = None):
        """Initialize the simulator."""
        self.current_time = start_time or datetime.now()
        # Initialize zone mapping internally for NYC schema (1, 2, 3, 4)
        self.zone_mapping = {zone: i + 1 for i, zone in enumerate(ZONES)}
        self.current_weather = random.choices(WEATHER_CONDITIONS, weights=WEATHER_PROBS)[0]
        
    def _is_peak_hour(self) -> bool:
        """Check if current time is within peak hours."""
        hour = self.current_time.hour
        return (MORNING_PEAK[0] <= hour < MORNING_PEAK[1]) or (EVENING_PEAK[0] <= hour < EVENING_PEAK[1])
        
    def _update_environmental_factors(self):
        """Update weather and traffic periodically."""
        # 5% chance weather changes every minute
        if random.random() < 0.05:
            self.current_weather = random.choices(WEATHER_CONDITIONS, weights=WEATHER_PROBS)[0]
            
    def _generate_market_conditions(self) -> Dict[str, Any]:
        """Generate demand, supply, and resulting traffic/surge for the current minute."""
        is_peak = self._is_peak_hour()
        
        # Base demand and supply
        base_demand_rate = random.gauss(50, 10) if is_peak else random.gauss(20, 5)
        base_supply = random.gauss(40, 5) if is_peak else random.gauss(25, 5)
        
        # Weather impact
        if self.current_weather == "rain":
            base_demand_rate *= 1.5
            base_supply *= 0.8
            
        demand = max(1, int(base_demand_rate))
        driver_supply = max(1, int(base_supply))
        
        # Surge multiplier: if demand > supply, surge goes up
        ratio = demand / driver_supply
        if ratio > 1.2:
            surge_multiplier = min(3.0, round(1.0 + (ratio - 1.2) * 0.5, 2))
        else:
            surge_multiplier = 1.0
            
        # Traffic level based on demand and weather
        traffic_score = demand * (1.5 if self.current_weather == 'rain' else 1.0)
        if traffic_score > 60:
            traffic_level = "high"
        elif traffic_score > 30:
            traffic_level = "medium"
        else:
            traffic_level = "low"
            
        return {
            "demand": demand,
            "driver_supply": driver_supply,
            "surge_multiplier": surge_multiplier,
            "traffic_level": traffic_level,
            "weather": self.current_weather
        }
        
    def generate_trips_for_minute(self) -> List[Dict[str, Any]]:
        """Generates all trips that occurred in the current simulation minute."""
        self._update_environmental_factors()
        market = self._generate_market_conditions()
        
        trips = []
        # Generate number of actual rides (bounded by supply)
        num_rides = min(market["demand"], market["driver_supply"])
        num_rides = max(0, int(num_rides * random.uniform(0.8, 1.0))) # Not all requests resulted in rides
        
        for _ in range(num_rides):
            pickup_zone = random.choice(ZONES)
            dropoff_zone = random.choice(ZONES) # Simplification: uniform routing vs weighted routing
            
            # Trip features
            pickup_time = self.current_time + timedelta(seconds=random.randint(0, 59))
            dist_miles, duration_min = estimate_trip(pickup_zone, dropoff_zone, market["weather"], market["traffic_level"])
            dropoff_time = pickup_time + timedelta(minutes=duration_min)
            
            # Fare calculation (simplified NYC logic)
            base_fare = 2.50
            per_mile_rate = 2.50
            per_min_rate = 0.50
            fare_amount = round((base_fare + (dist_miles * per_mile_rate) + (duration_min * per_min_rate)) * market["surge_multiplier"], 2)
            
            tip_amount = round(random.uniform(0, 0.2) * fare_amount, 2) if random.random() > 0.4 else 0.0
            total_amount = round(fare_amount + tip_amount + 0.5, 2) # 0.5 generic surcharge
            
            trip = {
                # Standard NYC Columns
                "VendorID": random.choice([1, 2]),
                "tpep_pickup_datetime": pickup_time.strftime("%Y-%m-%d %H:%M:%S"),
                "tpep_dropoff_datetime": dropoff_time.strftime("%Y-%m-%d %H:%M:%S"),
                "passenger_count": random.choices([1, 2, 3, 4, 5, 6], weights=[0.7, 0.15, 0.05, 0.05, 0.025, 0.025])[0],
                "trip_distance": dist_miles,
                "PULocationID": self.zone_mapping[pickup_zone],
                "PULocationName": pickup_zone,
                "DOLocationID": self.zone_mapping[dropoff_zone],
                "DOLocationName": dropoff_zone,
                "payment_type": random.choice([1, 2]), # 1: CC, 2: Cash
                "fare_amount": fare_amount,
                "tip_amount": tip_amount,
                "total_amount": total_amount,
                
                # Synthetic Extensions
                "demand": market["demand"],
                "driver_supply": market["driver_supply"],
                "surge_multiplier": market["surge_multiplier"],
                "weather": market["weather"],
                "traffic_level": market["traffic_level"],
            }
            trips.append(trip)
            
        # Advance time by 1 minute
        self.current_time += timedelta(minutes=1)
        return trips

    def trip_generator(self, end_time: datetime) -> Generator[Dict[str, Any], None, None]:
        """A generator yielding trips until an end time is reached."""
        while self.current_time < end_time:
            trips = self.generate_trips_for_minute()
            for trip in trips:
                yield trip
