import pandas as pd
import os
import csv
from datetime import datetime

class FeedbackStore:
    def __init__(self, file_path: str = "output/realtime_feedback.csv"):
        self.file_path = file_path
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "zone", "weather_enc", "traffic_enc", "demand_pred", "supply_pred", "actual_demand"])

    def log_prediction(self, data: dict):
        with open(self.file_path, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                data.get("timestamp"),
                data.get("zone"),
                data.get("weather_enc"),
                data.get("traffic_enc"),
                data.get("demand_pred"),
                data.get("supply_pred"),
                data.get("actual_demand", 0) # Ground truth usually arrives later, so we placeholder it
            ])

    def get_recent_data(self, n: int = 1000) -> pd.DataFrame:
        if not os.path.exists(self.file_path):
            return pd.DataFrame()
        return pd.read_csv(self.file_path).tail(n)
