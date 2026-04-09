import mlflow
import mlflow.sklearn
import mlflow.prophet
import pandas as pd
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
import matplotlib.pyplot as plt
import os
import logging
import joblib

from ml_pipeline.data_loader import load_and_preprocess_data
from ml_pipeline.models import DemandPredictor, SupplyPredictor

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def train_pipeline(csv_path: str):
    logger.info("Loading training data...")
    df = load_and_preprocess_data(csv_path)
    
    # Train / Test split (80% / 20% temporally)
    df = df.sort_values('minute')
    split_idx = int(len(df) * 0.8)
    train_df = df.iloc[:split_idx]
    test_df = df.iloc[split_idx:]
    
    mlflow.set_tracking_uri("file:./mlruns")
    mlflow.set_experiment("DynamicPricing_Models")
    
    with mlflow.start_run():
        logger.info("Training models...")
        demand_model = DemandPredictor()
        demand_model.fit(train_df)
        
        supply_model = SupplyPredictor()
        supply_model.fit(train_df)
        
        logger.info("Evaluating predictions...")
        # Evaluate Demand
        mae_demand = 0
        rmse_demand = 0
        os.makedirs("ml_pipeline/artifacts", exist_ok=True)
        
        for zone in df['PULocationName'].unique():
            zone_test = test_df[test_df['PULocationName'] == zone].copy()
            if zone_test.empty: continue
            
            future_df = zone_test[['minute', 'weather_enc', 'traffic_enc']].rename(columns={'minute': 'ds'})
            preds = demand_model.predict_bulk(zone, future_df)
            
            y_true = zone_test['true_demand'].values
            y_pred = preds['yhat'].values
            
            zone_mae = mean_absolute_error(y_true, y_pred)
            zone_rmse = root_mean_squared_error(y_true, y_pred)
            
            mae_demand += zone_mae
            rmse_demand += zone_rmse
            
            # Plot
            plt.figure(figsize=(10, 5))
            plt.plot(zone_test['minute'], y_true, label='Actual Demand')
            plt.plot(zone_test['minute'], y_pred, label='Predicted Demand')
            plt.title(f'Demand Prediction - {zone}')
            plt.legend()
            plot_path = f"ml_pipeline/artifacts/demand_plot_{zone}.png"
            plt.savefig(plot_path)
            mlflow.log_artifact(plot_path)
            plt.close()
            
        n_zones = len(df['PULocationName'].unique())
        mlflow.log_metric("demand_avg_mae", mae_demand / n_zones)
        mlflow.log_metric("demand_avg_rmse", rmse_demand / n_zones)
        
        # Evaluate supply
        supply_preds = supply_model.predict_bulk(test_df)
        mlflow.log_metric("supply_mae", mean_absolute_error(test_df['true_supply'], supply_preds))
        mlflow.log_metric("supply_rmse", root_mean_squared_error(test_df['true_supply'], supply_preds))
        
        # Save models internally
        joblib.dump(demand_model, "ml_pipeline/artifacts/demand_model.pkl")
        mlflow.log_artifact("ml_pipeline/artifacts/demand_model.pkl")
        
        joblib.dump(supply_model, "ml_pipeline/artifacts/supply_model.pkl")
        mlflow.log_artifact("ml_pipeline/artifacts/supply_model.pkl")
        
        logger.info("Training and evaluation completed successfully. Artifacts logged to MLflow.")

if __name__ == "__main__":
    train_pipeline("output/historical_rides.csv")
