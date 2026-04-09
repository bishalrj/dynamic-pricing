import time
import logging
import subprocess
from ml_reliability.feedback_store import FeedbackStore
from ml_reliability.monitor import ModelMonitor

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("ReliabilityOrchestrator")

def run_orchestrator():
    logger.info("Starting ML Reliability Orchestrator...")
    store = FeedbackStore()
    
    # We need historical data to compare against
    ref_path = "output/historical_rides.csv"
    if not subprocess.os.path.exists(ref_path):
        logger.error(f"Reference data {ref_path} not found. Generate simulation data first.")
        return

    monitor = ModelMonitor(ref_path)

    while True:
        logger.info("Checking for data drift and performance degradation...")
        current_data = store.get_recent_data(n=100)
        
        if len(current_data) < 10:
            logger.info("Not enough feedback data yet. Waiting...")
        else:
            drift_status = monitor.check_drift(current_data)
            
            if drift_status["drift_detected"]:
                logger.warning("!!! DRIFT DETECTED !!! Triggering Automated Retraining Pipeline...")
                
                # Execute training script
                try:
                    result = subprocess.run(["python", "-m", "ml_pipeline.train"], capture_output=True, text=True)
                    if result.returncode == 0:
                        logger.info("Successfully retrained and deployed new model artifacts.")
                    else:
                        logger.error(f"Retraining failed: {result.stderr}")
                except Exception as e:
                    logger.error(f"Error during retraining trigger: {e}")
            else:
                logger.info("Model health is within normal parameters.")

        time.sleep(60) # Check every minute for this simulation

if __name__ == "__main__":
    run_orchestrator()
