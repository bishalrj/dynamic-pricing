import pandas as pd
from prophet import Prophet
from sklearn.ensemble import RandomForestRegressor
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class DemandPredictor:
    def __init__(self):
        # Dictionary of prophet models per zone
        self.models: Dict[str, Prophet] = {}
        
    def fit(self, df: pd.DataFrame):
        for zone in df['PULocationName'].unique():
            zone_df = df[df['PULocationName'] == zone].copy()
            
            # Prophet requires 'ds' and 'y' columns
            prophet_df = zone_df.rename(columns={'minute': 'ds', 'true_demand': 'y'})
            
            m = Prophet(yearly_seasonality=False, weekly_seasonality=False, daily_seasonality=True)
            m.add_regressor('weather_enc')
            m.add_regressor('traffic_enc')
            
            # Suppress excessive Prophet logs
            import logging as plogging
            plogging.getLogger('cmdstanpy').setLevel(plogging.ERROR)
            
            m.fit(prophet_df[['ds', 'y', 'weather_enc', 'traffic_enc']])
            self.models[zone] = m
            logger.info(f"Trained DemandPredictor (Prophet) for zone: {zone}")
            
    def predict(self, zone: str, future_df: pd.DataFrame) -> float:
        """Predicts for given future dataframe which MUST contain ds, weather_enc, traffic_enc."""
        m = self.models.get(zone)
        if not m:
            raise ValueError(f"No model found for zone {zone}")
            
        forecast = m.predict(future_df)
        return max(1.0, forecast['yhat'].values[-1])

    def predict_bulk(self, zone: str, future_df: pd.DataFrame) -> pd.DataFrame:
        """Bulk predictions for evaluation"""
        m = self.models.get(zone)
        return m.predict(future_df)[['ds', 'yhat']]

class SupplyPredictor:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=50, max_depth=5, random_state=42)
        
    def _extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        X = pd.DataFrame()
        X['hour'] = df['minute'].dt.hour
        X['minute_of_hour'] = df['minute'].dt.minute
        X['weather_enc'] = df['weather_enc']
        X['traffic_enc'] = df['traffic_enc']
        return X
        
    def fit(self, df: pd.DataFrame):
        X = self._extract_features(df)
        y = df['true_supply']
        self.model.fit(X, y)
        logger.info("Trained SupplyPredictor (RandomForestRegressor)")
        
    def predict(self, input_df: pd.DataFrame) -> float:
        X = self._extract_features(input_df)
        return max(5.0, self.model.predict(X)[0])
        
    def predict_bulk(self, input_df: pd.DataFrame) -> pd.Series:
        X = self._extract_features(input_df)
        return pd.Series(self.model.predict(X)).clip(lower=5.0)
