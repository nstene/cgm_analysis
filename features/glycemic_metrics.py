import pandas as pd

from utils.constants import HYPOGLYCEMIC_THRESHOLD, HYPERGLYCEMIC_THRESHOLD

class GlycemicMetrics:

    @staticmethod
    def compute_time_in_range(glucose_series: pd.DataFrame):
        """Computes time in range (TIR), time above range (TAR) and time below range (TBR)."""
        return {
            "TBR": (glucose_series < HYPOGLYCEMIC_THRESHOLD).mean() * 100,
            "TIR": ((glucose_series >= HYPOGLYCEMIC_THRESHOLD) & (glucose_series <= HYPERGLYCEMIC_THRESHOLD)).mean() * 100,
            "TAR": (glucose_series > HYPERGLYCEMIC_THRESHOLD).mean() * 100
        }

    @staticmethod
    def compute_mage(glucose_series: pd.DataFrame):
        """Computes Mean Amplitude of Glycemic Excursions (MAGE)."""
        glucose_std = glucose_series.std()
        glucose_mean = glucose_series.mean()

        swings = glucose_series[
            (glucose_series > glucose_mean + glucose_std) |
            (glucose_series < glucose_mean - glucose_std)
            ]

        mage = swings.diff().abs().mean()

        return {"MAGE": mage}

    @staticmethod
    def compute_mean(glucose_series: pd.DataFrame):
        """Computes glucose mean."""
        return {"mean_glucose": glucose_series.mean()}

    @staticmethod
    def compute_std(glucose_series: pd.DataFrame):
        """Computes glucose standard deviation."""
        return {"std_glucose": glucose_series.std()}
