import pandas as pd

from data.sensor_anomalies_detector import (SensorAnomaliesDetector, NONE_STR, ANOMALY_TYPE_STR, IS_ANOMALY_STR)
from utils.constants import SENSOR_RELIABILITY_FRACTION_THRESHOLD
from data.data_imputer import DataImputer
from features.glycemic_metrics import GlycemicMetrics
from features import event_detector, phenotyping


class Patient:
    """Class that implements the Patient functionality."""
    def __init__(self, patient_df: pd.DataFrame):
        self.patient_id = patient_df["patient_id"].iloc[0]
        self.patient_df = patient_df
        self.patient_metrics = None
        self.phenotypes = {}
        self.poor_reliability = None

    def flag_anomalies(self):
        """Flags anomalies in the patient cgm_data."""
        df = self.patient_df.copy()

        df[IS_ANOMALY_STR] = False
        df[ANOMALY_TYPE_STR] = NONE_STR

        df = SensorAnomaliesDetector.flag_missing_glucose(df)
        df = SensorAnomaliesDetector.flag_impossible_values(df)
        df = SensorAnomaliesDetector.flag_spike(df)
        df = SensorAnomaliesDetector.flag_stuck_sensor(df)
        df = SensorAnomaliesDetector.flag_low_quality_score(df)
        df = SensorAnomaliesDetector.compute_confidence_score(df)
        sensor_reliability_fraction = SensorAnomaliesDetector.compute_sensor_reliability(df)
        self.poor_reliability = sensor_reliability_fraction < SENSOR_RELIABILITY_FRACTION_THRESHOLD
        self.patient_df = df
        return

    def impute_data(self):
        """Imputes missing or anomalous cgm_data using linear interpolation.
        This method creates two new columns in the patient dataframe: glucose_imputed and is_imputed.
        The former is the imputed glucose values, the latter flags the imputed values.
        """

        df = self.patient_df.copy()
        self.patient_df = DataImputer.impute_data(patient_df=df)
        return

    def compute_glycemic_metrics(self):
        """Computes the patient's glycemic metrics: TIR, TBR, TAR, MAGE."""

        # TODO: check original glucose series usage, we might need something in-between
        # TODO: Compute CV?
        imputed_glucose_series = self.patient_df["glucose_imputed"]
        original_glucose_series = self.patient_df["glucose"]

        patient_metrics = {}
        tir_metrics = GlycemicMetrics.compute_time_in_range(glucose_series=imputed_glucose_series)
        mage = GlycemicMetrics.compute_mage(glucose_series=original_glucose_series)
        std = GlycemicMetrics.compute_std(glucose_series=imputed_glucose_series)
        mean = GlycemicMetrics.compute_mean(glucose_series=imputed_glucose_series)

        patient_metrics.update(tir_metrics)
        patient_metrics.update(mage)
        patient_metrics.update(std)
        patient_metrics.update(mean)

        self.patient_metrics = patient_metrics

    def detect_events(self):
        """Detects hypoglycemic and hyperglycemic events."""
        df = self.patient_df.copy()
        self.patient_df = event_detector.detect_events(patient_df=df)

    def assign_phenotype(self):
        """Assigns patient phenotype."""
        df = self.patient_df.copy()
        self.phenotypes["dawn_phenomenon"] = phenotyping.detect_dawn_phenomenon(patient_df=df)
        self.phenotypes["nocturnal_hypo"] = phenotyping.detect_nocturnal_hypo(patient_df=df)
        return

if __name__ == "__main__":
    pass