import pandas as pd
from pathlib import Path
from logging import Logger

SUPPORTED_EXTENSIONS = [".parquet", ".csv"]
PARQUET_EXT_STR = ".parquet"
CSV_EXT_STR = ".csv"

def load(fp: str, logger: Logger=None):
    """Loads the dataset from the provided file path."""

    extension = Path(fp).suffix

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Supported dataset extensions are {SUPPORTED_EXTENSIONS}")

    if not Path(fp).exists():
        raise FileNotFoundError(f"Could not find file at the provided path {fp}")

    df = None
    if extension == PARQUET_EXT_STR:
        df = pd.read_parquet(fp)
    elif extension == CSV_EXT_STR:
        df = pd.read_csv(fp)

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values(["patient_id", "timestamp"]).reset_index(drop=True)

    if logger:
        logger.info(f"Loaded dataset from {fp}")

    return df