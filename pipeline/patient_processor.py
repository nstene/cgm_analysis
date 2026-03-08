import time
import pandas as pd
import logging
from concurrent.futures import ProcessPoolExecutor, as_completed

from model.patient import Patient

default_logger = logging.getLogger(__name__)


def process_single_patient(patient_df: pd.DataFrame):
    """Process a single patient's time series through the full pipeline."""
    this_patient = Patient(patient_df=patient_df)
    this_patient.flag_anomalies()
    this_patient.impute_data()
    this_patient.compute_glycemic_metrics()
    this_patient.detect_events()
    this_patient.assign_phenotype()
    return this_patient

def process_all_patients(
    df: pd.DataFrame,
    logger: logging.Logger,
    patient_batch_size: int=10,
    num_workers: int=8,
) -> list:
    """Process all patients in the dataset in parallel."""
    patient_ids = sorted(df["patient_id"].unique())
    n_patients  = len(patient_ids)

    logger.info(
        f"Starting parallel processing: {n_patients} patients, {num_workers} workers",
    )

    start_time = time.perf_counter()

    batches = _partition_patients(df=df, patient_ids=patient_ids, batch_size=patient_batch_size)

    results = []
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        futures = {
            executor.submit(_process_patient_batch, batch): i
            for i, batch in enumerate(batches)
        }
        for future in as_completed(futures):
            try:
                batch_results = future.result()
                results.extend(batch_results)
            except Exception as exc:
                logger.error("Batch %d failed: %s", futures[future], exc)

    elapsed = time.perf_counter() - start_time

    logger.info(
        f"Processing complete: {n_patients} in {elapsed} seconds."
    )

    return results

def _partition_patients(df: pd.DataFrame, patient_ids: list, batch_size: int) -> list:
    """Split the dataset into batches of patients for the worker pool."""
    grouped = {pid: grp.reset_index(drop=True) for pid, grp in df.groupby("patient_id")}

    batches = []
    current_batch = []
    for pid in patient_ids:
        current_batch.append((pid, grouped[pid]))
        if len(current_batch) == batch_size:
            batches.append(current_batch)
            current_batch = []
    if current_batch:
        batches.append(current_batch)

    return batches

def _process_patient_batch(batch: list) -> list:
    """Worker function: process a batch of (patient_id, patient_df) tuples."""
    results = []
    for patient_id, patient_df in batch:
        try:
            result = process_single_patient(patient_df=patient_df)
            results.append(result)
        except Exception as exc:
            default_logger.error("Failed processing patient %s: %s", patient_id, exc)
            results.append({
                "patient_id": patient_id,
                "error"     : str(exc),
            })
    return results

