import pandas as pd
from scipy.stats import ks_2samp
import logging
import os
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)

class ModelMonitor:
    def __init__(self, reference_data_path: str):
        self.reference_data = pd.read_csv(reference_data_path)
        # Preprocess reference data to map correctly to feedback store categorical encodings
        self.reference_data['weather_enc'] = self.reference_data['weather'].map({'clear': 0, 'cloudy': 1, 'rain': 2})
        self.reference_data['traffic_enc'] = self.reference_data['traffic_level'].map({'low': 0, 'medium': 1, 'high': 2})
        self.features = ['weather_enc', 'traffic_enc']

    def check_drift(self, current_data: pd.DataFrame) -> dict:
        """
        Performs continuous Kolmogorov-Smirnov testing strictly via SciPy 
        to circumvent Python 3.14/Pydantic package errors.
        """
        if current_data.empty:
            return {"drift_detected": False, "score": 0.0}

        drifted_features = 0
        p_threshold = 0.05
        
        # Save visualization to prove it's working
        os.makedirs("output/reports", exist_ok=True)
        plt.figure(figsize=(12, 5))
        
        for i, feature in enumerate(self.features):
            ref_col = self.reference_data[feature].dropna()
            # If current real-time data lacks variation temporarily, KDE errors might pop up
            cur_col = current_data[feature].dropna()
            
            plt.subplot(1, 2, i+1)
            # Standard KDE plots overlaying ground truth vs new traffic
            sns.kdeplot(ref_col, label="Train Ref", fill=True, color="blue", warn_singular=False)
            sns.kdeplot(cur_col, label="Real-time Stream", fill=True, color="red", warn_singular=False)
            plt.title(f"{feature} Distribution")
            plt.legend()

            if len(ref_col) > 0 and len(cur_col) > 0:
                stat, p_value = ks_2samp(ref_col, cur_col)
                if p_value < p_threshold:
                    drifted_features += 1
                    logger.warning(f"Drift statistically validated on '{feature}' (p-value: {p_value:.4e})")
            
        plt.tight_layout()
        plt.savefig(f"output/reports/drift_KDE_report.png")
        plt.close()

        drift_share = drifted_features / len(self.features) if self.features else 0
        
        return {
            "drift_detected": drift_share >= 0.5, # Trigger alarm if 50% or more features drift
            "score": drift_share
        }
