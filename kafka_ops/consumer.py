import json
import logging
import os
import time
import requests
from kafka import KafkaConsumer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("KafkaConsumer")

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:29092")
API_URL = os.getenv("API_URL", "http://localhost:8000/predict_price")
TOPIC = "ride_requests"

def run():
    consumer = None
    while not consumer:
        try:
            consumer = KafkaConsumer(
                TOPIC,
                bootstrap_servers=[KAFKA_BROKER],
                auto_offset_reset='latest',
                enable_auto_commit=True,
                value_deserializer=lambda m: json.loads(m.decode('utf-8'))
            )
            logger.info("Connected to Kafka Topics. Listening sequentially for ride requests...")
        except Exception as e:
            logger.warning(f"Waiting for Kafka at {KAFKA_BROKER}... {e}")
            time.sleep(5)

    for message in consumer:
        ride_data = message.value
        logger.info(f"Consumed request: {ride_data}")
        
        # Hit FastAPI Serving Gateway
        try:
            resp = requests.post(API_URL, json=ride_data)
            if resp.status_code == 200:
                pred = resp.json()
                logger.info(f"==> FASTAPI SERVED SURGE: {pred['surge_multiplier']}x | (Demand Prediction: {pred['demand_pred']}, Supply Prediction: {pred['supply_pred']})")
            else:
                logger.error(f"API Error: {resp.status_code} - {resp.text}")
        except Exception as e:
            logger.error(f"Failed to connect to API Server {API_URL}: {e}")

if __name__ == "__main__":
    run()
