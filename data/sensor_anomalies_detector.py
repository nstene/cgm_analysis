import numpy as np
import pandas as pd

from utils.constants import (GLUC_MIN, GLUC_MAX, MAX_GLUC_CHANGE_RATE, SAMPLING_INTERVAL_MINUTES)

# TODO: drift, compression artifacts (false lows from sleeping on sensor), calibration errors and offset drifts

MISSING_STR = "missing_glucose"
NONE_STR = "none"
IMPOSSIBLE_STR = "impossible_glucose"
SPIKE_STR = "spike"
ANOMALY_TYPE_STR = "anomaly_type"
IS_ANOMALY_STR = "is_anomaly"
LOW_QUALITY_STR = "low_quality"


class SensorAnomaliesDetector:

    @staticmethod
    def flag_missing_glucose(df: pd.DataFrame):
        """Flags NaN glucose"""
        mask = df["glucose"].isna()
        df.loc[mask, IS_ANOMALY_STR] = True
        df.loc[mask, ANOMALY_TYPE_STR] = MISSING_STR
        return df

    @staticmethod
    def flag_impossible_values(df: pd.DataFrame, gluc_min: float = GLUC_MIN, gluc_max: float = GLUC_MAX):
        """Flags glucose values outside of credible range"""
        valid_glucose = df["glucose"].notna()
        mask = valid_glucose & (
                (df["glucose"] < gluc_min) |
                (df["glucose"] > gluc_max)
        )

        new = mask & (df[ANOMALY_TYPE_STR] == NONE_STR)
        df.loc[new, IS_ANOMALY_STR] = True
        df.loc[new, ANOMALY_TYPE_STR] = IMPOSSIBLE_STR
        return df

    @staticmethod
    def flag_spike(df: pd.DataFrame, max_rate_of_change: float = MAX_GLUC_CHANGE_RATE):
        """Flags glucose spike artifact. Since max_rate_of_change is per minute, *5 to have per 5 minutes."""
        interval = SAMPLING_INTERVAL_MINUTES
        max_delta = max_rate_of_change * interval

        valid_mask = df[ANOMALY_TYPE_STR] == NONE_STR
        glucose_valid = df["glucose"].copy()
        glucose_valid[~valid_mask] = np.nan

        delta = glucose_valid.diff().abs()
        spike_mask = (delta > max_delta) & valid_mask

        new = spike_mask & (df[ANOMALY_TYPE_STR] == NONE_STR)
        df.loc[new, IS_ANOMALY_STR] = True
        df.loc[new, ANOMALY_TYPE_STR] = SPIKE_STR

        return df

    @staticmethod
    def flag_stuck_sensor(df: pd.DataFrame, stuck_tolerance: float = 1, consecutive_stuck: int = 3):
        """Flag stuck sensor measurements. Detected as N consecutive measurements within a certain value range."""
        valid_glucose = df[df[ANOMALY_TYPE_STR] == NONE_STR]["glucose"]

        rolling_range = (
            valid_glucose
            .rolling(window=consecutive_stuck, min_periods=consecutive_stuck)
            .apply(lambda x: x.max() - x.min(), raw=True)
        )
        stuck_end_mask = rolling_range <= stuck_tolerance

        stuck_mask = stuck_end_mask.copy()
        for i in range(1, consecutive_stuck):
            stuck_mask = stuck_mask | stuck_end_mask.shift(-i, fill_value=False)

        stuck_mask = stuck_mask.fillna(False).astype(bool)
        new = stuck_mask & (df[ANOMALY_TYPE_STR] == NONE_STR)
        df.loc[new, IS_ANOMALY_STR] = True
        df.loc[new, ANOMALY_TYPE_STR] = NONE_STR
        return df

    @staticmethod
    def flag_low_quality_score(df: pd.DataFrame, min_quality: float = 0.7):
        """Flags low quality measurements."""
        mask = (
                df["quality_score"].notna() &
                (df["quality_score"] < min_quality) &
                (df[ANOMALY_TYPE_STR] == NONE_STR)
        )
        df.loc[mask, IS_ANOMALY_STR] = True
        df.loc[mask, "ANOMALY_TYPE_STR"] = LOW_QUALITY_STR
        return df

    @staticmethod
    def compute_confidence_score(patient_df: pd.DataFrame, anomaly_penalty: float=0.2):
        """Computes a confidence score [0, 1] for each glucose measurement.
        Takes into account sensor quality score and anomaly flags."""

        df = patient_df.copy()

        default_confidence_score = df["quality_score"].fillna(0.0).clip(0.0, 1.0)

        # penalty where there is an anomaly, otherwise 1
        anomaly_factor = np.where(df[IS_ANOMALY_STR], anomaly_penalty, 1.0)

        df["confidence_score"] = (default_confidence_score * anomaly_factor).clip(0.0, 1.0)

        return df

    @staticmethod
    def compute_sensor_reliability(patient_df: pd.DataFrame):
        """Computes a sensor reliability score."""
        total = len(patient_df)
        n_anom = int(patient_df[IS_ANOMALY_STR].sum())
        return (total - n_anom) / total if total > 0 else 0.0