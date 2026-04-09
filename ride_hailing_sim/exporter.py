# exporter.py
import pandas as pd
from typing import List, Dict, Any, Generator
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def to_dataframe(trips: List[Dict[str, Any]]) -> pd.DataFrame:
    """Convert a list of trip dictionaries to a Pandas DataFrame."""
    df = pd.DataFrame(trips)
    if not df.empty:
        df['tpep_pickup_datetime'] = pd.to_datetime(df['tpep_pickup_datetime'])
        df['tpep_dropoff_datetime'] = pd.to_datetime(df['tpep_dropoff_datetime'])
    return df

def save_dataset(df: pd.DataFrame, output_dir: str, prefix: str = "ride_data") -> None:
    """Saves the DataFrame to CSV and Parquet formats."""
    os.makedirs(output_dir, exist_ok=True)
    
    csv_path = os.path.join(output_dir, f"{prefix}.csv")
    parquet_path = os.path.join(output_dir, f"{prefix}.parquet")
    
    df.to_csv(csv_path, index=False)
    logger.info(f"Saved CSV to {csv_path}")
    
    try:
        df.to_parquet(parquet_path, index=False)
        logger.info(f"Saved Parquet to {parquet_path}")
    except ImportError:
        logger.warning("pyarrow or fastparquet not installed. Skipping Parquet export.")

def kafka_batch_generator(trip_stream: Generator[Dict[str, Any], None, None], batch_size: int = 100) -> Generator[List[Dict[str, Any]], None, None]:
    """
    Simulates a streaming source yielding batches of trips, 
    suitable for pushing to Kafka.
    """
    batch = []
    for trip in trip_stream:
        batch.append(trip)
        if len(batch) >= batch_size:
            yield batch
            batch = []
    
    if batch:
        yield batch
