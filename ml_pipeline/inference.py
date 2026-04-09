import pandas as pd
from datetime import datetime
import joblib
from ml_pipeline.models import DemandPredictor, SupplyPredictor
from ml_pipeline.pricing import PricingEngine
import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DynamicPricingPipeline:
    def __init__(self, demand_model_path: str, supply_model_path: str):
        logger.info("Initializing inference pipeline...")
        if not os.path.exists(demand_model_path) or not os.path.exists(supply_model_path):
            raise FileNotFoundError("Models not found! Please run 'python -m ml_pipeline.train' first.")
            
        self.demand_model: DemandPredictor = joblib.load(demand_model_path)
        self.supply_model: SupplyPredictor = joblib.load(supply_model_path)
        self.pricing_engine = PricingEngine()
        
    def generate_price(self, timestamp: datetime, zone: str, weather: str, traffic: str) -> float:
        # Build DataFrame for inference
        inference_df = pd.DataFrame([{
            'minute': timestamp,
            'ds': timestamp,
            'weather_enc': {'clear': 0, 'cloudy': 1, 'rain': 2}.get(weather, 0),
            'traffic_enc': {'low': 0, 'medium': 1, 'high': 2}.get(traffic, 0)
        }])
        
        # Demand prediction
        demand_pred = self.demand_model.predict(zone, inference_df)
        
        # Supply prediction
        supply_pred = self.supply_model.predict(inference_df)
        
        # Predict price multiplier
        surge = self.pricing_engine.calculate_surge(demand_pred, supply_pred, weather, traffic)
        
        logger.info(f"[{zone} | {timestamp.strftime('%H:%M')}] Demand: {demand_pred:.1f}, Supply: {supply_pred:.1f} -> SURGE: {surge}x")
        return surge

if __name__ == "__main__":
    import random
    from datetime import timedelta
    
    # Try initializing
    try:
        pipeline = DynamicPricingPipeline(
            demand_model_path="ml_pipeline/artifacts/demand_model.pkl",
            supply_model_path="ml_pipeline/artifacts/supply_model.pkl"
        )
    except FileNotFoundError as e:
        logger.error(e)
        exit(1)
        
    # Simulate a stream of 10 incoming requests
    now = datetime.now()
    logger.info("Starting real-time dynamic pricing simulation stream...")
    for i in range(10):
        t = now + timedelta(minutes=i*2)
        zone = random.choice(["Electronic City", "Whitefield", "Indiranagar", "Sarjapur"])
        weather = random.choice(["clear", "cloudy", "rain"])
        traffic = random.choice(["low", "medium", "high"])
        
        surge = pipeline.generate_price(t, zone, weather, traffic)
