import pandas as pd

def load_and_preprocess_data(csv_path: str) -> pd.DataFrame:
    """Reads historical rides CSV and aggregates it to get true per-zone, per-minute market conditions."""
    df = pd.read_csv(csv_path)
    df['tpep_pickup_datetime'] = pd.to_datetime(df['tpep_pickup_datetime'])
    
    # We round pickup time to the nearest minute to get a demand series
    df['minute'] = df['tpep_pickup_datetime'].dt.floor('min')
    
    # Grouping by minute and zone.
    agg = df.groupby(['minute', 'PULocationName']).agg(
        true_demand=('demand', 'max'),
        true_supply=('driver_supply', 'max'),
        weather=('weather', 'first'),
        traffic_level=('traffic_level', 'first')
    ).reset_index()
    
    # Convert categorical to numerical for Regressors
    agg['weather_enc'] = agg['weather'].map({'clear': 0, 'cloudy': 1, 'rain': 2})
    agg['traffic_enc'] = agg['traffic_level'].map({'low': 0, 'medium': 1, 'high': 2})
    
    return agg
