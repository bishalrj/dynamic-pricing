import json
import time
import random
from datetime import datetime
import logging
from kafka import KafkaProducer
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("KafkaProducer")

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:29092")
TOPIC = "ride_requests"

def get_producer():
    while True:
        try:
            producer = KafkaProducer(
                bootstrap_servers=[KAFKA_BROKER],
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            return producer
        except Exception as e:
            logger.warning(f"Waiting for Kafka at {KAFKA_BROKER}... {e}")
            time.sleep(5)

def run():
    producer = get_producer()
    logger.info("Connected to Kafka. Simulating streaming ride request events natively...")
    
    zones = ["Electronic City", "Whitefield", "Indiranagar", "Sarjapur"]
    weather_options = ["clear", "cloudy", "rain"]
    traffic_options = ["low", "medium", "high"]
    
    while True:
        payload = {
            "timestamp": datetime.now().isoformat(),
            "zone": random.choice(zones),
            "weather": random.choice(weather_options),
            "traffic": random.choice(traffic_options)
        }
        
        producer.send(TOPIC, payload)
        logger.info(f"Produced request -> Zone: {payload['zone']} | Weather: {payload['weather']}")
        
        time.sleep(random.uniform(0.5, 2.0))

if __name__ == "__main__":
    run()
