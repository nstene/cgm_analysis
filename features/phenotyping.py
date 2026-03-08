import numpy as np
import pandas as pd

from utils.constants import (DAWN_RISE_THRESHOLD, DAWN_MIN_NIGHT_FRACTION, DAWN_END_HOUR, DAWN_START_HOUR, OVERNIGHT_END_HOUR,
                             OVERNIGHT_START_HOUR, NOCTURNAL_START_HOUR, NOCTURNAL_END_HOUR, NOCTURNAL_HYPO_MIN_NIGHTS,
                             MIN_CONSECUTIVE_EVENTS)

def detect_dawn_phenomenon(patient_df: pd.DataFrame, dawn_rise_threshold: float = DAWN_RISE_THRESHOLD):
    """Nocturnal glucose rise (default threshold 20mg/dL) between the first and the last hours of the night."""
    # TODO: Exclude Somogyi effect, the natural rebound hyperglycemia that follows nocturnal hypoglycemia.

    df = patient_df[["timestamp", "glucose_imputed"]].copy()
    df = df.dropna(subset=["glucose_imputed"])

    df["hour"] = df["timestamp"].dt.hour
    df["date"] = df["timestamp"].dt.date

    per_day = []
    for date, day_df in df.groupby("date"):
        overnight = day_df[
            (day_df["hour"] >= OVERNIGHT_START_HOUR) &
            (day_df["hour"] < OVERNIGHT_END_HOUR)
            ]["glucose_imputed"]

        dawn = day_df[
            (day_df["hour"] >= DAWN_START_HOUR) &
            (day_df["hour"] < DAWN_END_HOUR)
            ]["glucose_imputed"]

        overnight_mean = float(overnight.mean())
        dawn_mean = float(dawn.mean())
        rise = dawn_mean - overnight_mean

        per_day.append({
            "date": str(date),
            "overnight_mean": round(overnight_mean, 1),
            "dawn_mean": round(dawn_mean, 1),
            "rise_mg": round(rise, 1),
            "is_dawn_rise": rise >= dawn_rise_threshold,
        })

    if not per_day:
        return {"has_dawn_phenomenon": False, "dawn_rise_mean_mg": None, "per_day": per_day}

    n_dawn_days = sum(1 for d in per_day if d["is_dawn_rise"])
    dawn_fraction = n_dawn_days / len(per_day)
    qualifying = [d["rise_mg"] for d in per_day if d["is_dawn_rise"]]
    mean_rise = round(float(np.mean(qualifying)), 1) if qualifying else None

    return {
        "has_dawn_phenomenon": dawn_fraction >= DAWN_MIN_NIGHT_FRACTION,
        "dawn_rise_mean_mg": mean_rise,
        "per_day": per_day,
    }

def detect_nocturnal_hypo(patient_df: pd.DataFrame, min_consecutive_events: int=MIN_CONSECUTIVE_EVENTS):
    """Glycemia drops below 70mg/dL for at least N consecutive measures within the nocturnal window (00:00–06:00)."""

    df = patient_df[["timestamp", "glucose_imputed", "detected_event"]].copy()
    df = df.dropna(subset=["glucose_imputed"])

    df["hour"] = df["timestamp"].dt.hour
    df["date"] = df["timestamp"].dt.date

    per_day = []
    for date, day_df in df.groupby("date"):
        overnight = day_df[
            (day_df["hour"] >= NOCTURNAL_START_HOUR) &
            (day_df["hour"] < NOCTURNAL_END_HOUR)
            ]

        if len(overnight) < 1:
            continue

        nocturnal_hypo = (overnight['detected_event'].str.contains("hypo"))
        overnight['condition'] = nocturnal_hypo
        overnight['group'] = (overnight['condition'] != overnight['condition'].shift()).cumsum()

        valid_groups = overnight[overnight['condition']].groupby('group').filter(lambda x: len(x) >= min_consecutive_events)

        per_day.append({
            "date": str(date),
            "has_hypo_episodes": len(valid_groups) > 0,
            "n_hypo_episodes": len(valid_groups),
        })

    n_nights = len(per_day)
    return {
        "has_nocturnal_hypo": n_nights >= NOCTURNAL_HYPO_MIN_NIGHTS,
        "per_day": per_day,
    }