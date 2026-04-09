class PricingEngine:
    def __init__(self, max_surge: float = 3.0, smoothing_alpha: float = 0.2):
        self.max_surge = max_surge
        self.smoothing_alpha = smoothing_alpha
        self.last_surge = 1.0
        
    def calculate_surge(self, demand: float, supply: float, weather: str, traffic: str) -> float:
        """
        multiplier = f(demand/supply, weather, traffic)
        Capped at 3.0x, mathematically smoothed to avoid jerky transitions.
        """
        # Baseline ratio
        ratio = demand / max(1.0, supply)
        
        # Heuristics for environmental factors
        weather_multiplier = {
            "clear": 1.0, "cloudy": 1.1, "rain": 1.4
        }.get(weather, 1.0)
        
        traffic_multiplier = {
            "low": 0.9, "medium": 1.0, "high": 1.2
        }.get(traffic, 1.0)
        
        # Raw new surge target
        if ratio > 1.0:
            target_surge = 1.0 + (ratio - 1.0) * 0.5 
        else:
            target_surge = 1.0
            
        target_surge = target_surge * weather_multiplier * traffic_multiplier
        target_surge = min(self.max_surge, max(1.0, target_surge))
        
        # Smooth transition (Exponential Moving Average)
        smoothed_surge = (self.smoothing_alpha * target_surge) + ((1.0 - self.smoothing_alpha) * self.last_surge)
        self.last_surge = smoothed_surge
        
        return round(smoothed_surge, 2)
