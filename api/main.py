from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
import joblib
import pandas as pd
import logging
import os
import sys

sys.path.append("/app") # Ensure ml_pipeline context is linked natively
from ml_pipeline.models import DemandPredictor, SupplyPredictor
from ml_pipeline.pricing import PricingEngine
from ml_reliability.feedback_store import FeedbackStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Dynamic Pricing ML API")
feedback_store = FeedbackStore()

class PricingRequest(BaseModel):
    timestamp: datetime
    zone: str
    weather: str
    traffic: str

demand_model = None
supply_model = None
pricing_engine = None

@app.on_event("startup")
def load_models():
    global demand_model, supply_model, pricing_engine
    try:
        logger.info("Loading ML models for dynamic pricing predictions...")
        demand_model = joblib.load("ml_pipeline/artifacts/demand_model.pkl")
        supply_model = joblib.load("ml_pipeline/artifacts/supply_model.pkl")
        pricing_engine = PricingEngine()
        logger.info("Dynamic Pricing Models active!")
    except Exception as e:
        logger.error(f"Error loading models: {e}. Train the models using train.py first!")

@app.post("/predict_price")
def predict_price(req: PricingRequest):
    if not demand_model or not supply_model:
        raise HTTPException(status_code=503, detail="Models not loaded")
        
    try:
        inference_df = pd.DataFrame([{
            'minute': req.timestamp,
            'ds': req.timestamp,
            'weather_enc': {'clear': 0, 'cloudy': 1, 'rain': 2}.get(req.weather, 0),
            'traffic_enc': {'low': 0, 'medium': 1, 'high': 2}.get(req.traffic, 0)
        }])
        
        d_pred = demand_model.predict(req.zone, inference_df)
        s_pred = supply_model.predict(inference_df)
        surge = pricing_engine.calculate_surge(d_pred, s_pred, req.weather, req.traffic)
        
        # Log to feedback store for drift detection
        feedback_store.log_prediction({
            "timestamp": req.timestamp,
            "zone": req.zone,
            "weather_enc": {'clear': 0, 'cloudy': 1, 'rain': 2}.get(req.weather, 0),
            "traffic_enc": {'low': 0, 'medium': 1, 'high': 2}.get(req.traffic, 0),
            "demand_pred": d_pred,
            "supply_pred": s_pred
        })
        
        return {
            "timestamp": req.timestamp,
            "zone": req.zone,
            "demand_pred": round(d_pred, 2),
            "supply_pred": round(s_pred, 2),
            "surge_multiplier": surge
        }
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
