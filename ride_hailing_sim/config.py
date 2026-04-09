# config.py
from dataclasses import dataclass
from typing import List, Dict

ZONES = ["Electronic City", "Whitefield", "Indiranagar", "Sarjapur"]

WEATHER_CONDITIONS = ["clear", "cloudy", "rain"]
TRAFFIC_LEVELS = ["low", "medium", "high"]

# Probabilities for weather
WEATHER_PROBS = [0.6, 0.3, 0.1]

# Base matrix distances (in km) and durations (in minutes) under normal conditions
# Assuming a simple symmetric matrix for simplicity
DISTANCE_MATRIX = {
    "Electronic City": {"Electronic City": 3.0, "Whitefield": 22.0, "Indiranagar": 18.0, "Sarjapur": 14.0},
    "Whitefield": {"Electronic City": 22.0, "Whitefield": 3.0, "Indiranagar": 12.0, "Sarjapur": 15.0},
    "Indiranagar": {"Electronic City": 18.0, "Whitefield": 12.0, "Indiranagar": 2.0, "Sarjapur": 16.0},
    "Sarjapur": {"Electronic City": 14.0, "Whitefield": 15.0, "Indiranagar": 16.0, "Sarjapur": 4.0},
}

TIME_MATRIX = {
    "Electronic City": {"Electronic City": 10.0, "Whitefield": 60.0, "Indiranagar": 45.0, "Sarjapur": 35.0},
    "Whitefield": {"Electronic City": 60.0, "Whitefield": 12.0, "Indiranagar": 30.0, "Sarjapur": 40.0},
    "Indiranagar": {"Electronic City": 45.0, "Whitefield": 30.0, "Indiranagar": 8.0, "Sarjapur": 45.0},
    "Sarjapur": {"Electronic City": 35.0, "Whitefield": 40.0, "Indiranagar": 45.0, "Sarjapur": 15.0},
}

# Peak hours (0-23 hours format)
MORNING_PEAK = (8, 11)   # 8 AM to 11 AM
EVENING_PEAK = (17, 21)  # 5 PM to 9 PM
