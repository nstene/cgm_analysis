import numpy as np
import pandas as pd
from utils.constants import HYPERGLYCEMIC_THRESHOLD, HYPOGLYCEMIC_THRESHOLD, SEVERE_HYPOGLYCEMIC_THRESHOLD, \
    SEVERE_HYPERGLYCEMIC_THRESHOLD, CRITICAL_HYPERGLYCEMIC_THRESHOLD


def detect_events(patient_df: pd.DataFrame):
    """Detect glycemic events from patient dataset.
    Normal: >= 70, <= 180, severity 0
    Hypo: < 70, severity 2
    Severe hypo: < 54, severity 3
    Hyper: level 1 > 180, severity 1
    Severe hyper: level 2 > 250, severity 2
    Critical hyper: level 3 > 350, severity 3
    """

    df = patient_df.copy()
    glucose_series = df["glucose_imputed"]

    conditions = [
        (glucose_series < SEVERE_HYPOGLYCEMIC_THRESHOLD),
        (glucose_series >= SEVERE_HYPOGLYCEMIC_THRESHOLD) & (glucose_series < HYPOGLYCEMIC_THRESHOLD),
        (glucose_series >= HYPOGLYCEMIC_THRESHOLD) & (glucose_series <= HYPERGLYCEMIC_THRESHOLD),
        (glucose_series > HYPERGLYCEMIC_THRESHOLD) & (glucose_series < SEVERE_HYPERGLYCEMIC_THRESHOLD),
        (glucose_series >= SEVERE_HYPERGLYCEMIC_THRESHOLD) & (glucose_series < CRITICAL_HYPERGLYCEMIC_THRESHOLD),
        (glucose_series >= CRITICAL_HYPERGLYCEMIC_THRESHOLD)
    ]

    event_names = ['severe_hypo', 'hypo', 'normal', 'hyper', 'severe_hyper', 'critical_hyper']
    severities = [3, 2, 0, 1, 2, 3]

    df['detected_event'] = np.select(conditions, event_names, default='normal')
    df['event_severity'] = np.select(conditions, severities, default=0)

    return df



if __name__ == "__main__":
    fp = r"cgm_data/cgm_full_dataset.parquet"