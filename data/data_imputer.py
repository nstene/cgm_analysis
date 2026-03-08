import pandas as pd
import numpy as np

from data.sensor_anomalies_detector import IS_ANOMALY_STR

class DataImputer:

    @staticmethod
    def impute_data(patient_df: pd.DataFrame):
        """Imputes missing or anomalous glucose measurements for a patient using linear interpolation."""
        df = patient_df.copy()

        clean_glucose_series = df["glucose"].copy()
        if IS_ANOMALY_STR in df.columns:
            clean_glucose_series[df[IS_ANOMALY_STR]] = np.nan

        missing = clean_glucose_series.isna()

        interp_glucose_series = clean_glucose_series.interpolate(method="linear")
        df["glucose_imputed"] = interp_glucose_series
        df["is_imputed"] = missing

        return df
