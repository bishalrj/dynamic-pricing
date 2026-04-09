# main.py
import time
from datetime import datetime, timedelta
import logging
from ride_hailing_sim.simulator import RideHailingSimulator
from ride_hailing_sim.exporter import to_dataframe, save_dataset, kafka_batch_generator

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def generate_historical_data():
    """Generates 2 hours of historical dataset and saves it."""
    logger.info("Starting historical data generation...")
    start_time = datetime.now().replace(hour=7, minute=0, second=0, microsecond=0) # 7 AM start
    end_time = start_time + timedelta(hours=2) # Generate 2 hours (captures morning peak)
    
    simulator = RideHailingSimulator(start_time=start_time)
    
    trips = list(simulator.trip_generator(end_time=end_time))
    logger.info(f"Generated {len(trips)} total trips.")
    
    df = to_dataframe(trips)
    save_dataset(df, output_dir="output", prefix="historical_rides")
    
def simulate_streaming_data():
    """Simulates real-time generation in batches for streaming architectures."""
    logger.info("Starting streaming simulation...")
    # Start from now, simulate 1 hour into the future
    start_time = datetime.now()
    end_time = start_time + timedelta(hours=1)
    
    simulator = RideHailingSimulator(start_time=start_time)
    
    # We use a small batch size for demonstration
    batch_gen = kafka_batch_generator(simulator.trip_generator(end_time=end_time), batch_size=50)
    
    for i, batch in enumerate(batch_gen):
        logger.info(f"Yielding batch {i+1} with {len(batch)} records to Kafka stream...")
        # Here you would normally push to a Kafka producer:
        # producer.send('ride_topic', value=batch)
        time.sleep(0.5) # Fake delay
        if i >= 5: # Just run a few batches for demonstration
            break
            
    logger.info("Streaming simulation stopped.")

if __name__ == "__main__":
    generate_historical_data()
    simulate_streaming_data()
