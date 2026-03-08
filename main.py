import sys
import argparse

from utils.logger import init_logger
from data import data_loader
from pipeline.patient_processor import process_all_patients


def run_analysis(fp: str):
    logger = init_logger()
    data = data_loader.load(fp=fp, logger=logger)
    return process_all_patients(df=data, logger=logger)

def main():
    """Command line entry point for CGM analysis.

    Parses command line arguments and executes the analysis.
    Expected command line format:
        python main.py --fp FILEPATH

    The function handles argument parsing and delegates to run_analysis() with the provided parameters.
    """
    parser = argparse.ArgumentParser(description='Run CGM analysis')
    parser.add_argument('--fp', required=True, help='Directory containing patient data')
    args = parser.parse_args()
    run_analysis(fp=args.fp)

if __name__ == "__main__":

    if len(sys.argv) > 1:
        main()
    else:
        fp = r"C:\Users\natha\Documents\projects\EnoHealth\cgm_data\cgm_full_dataset.csv"
        patient_id_cgm_malfunction = "P0012"
        patient_id_dawn = "P0008"
        patient_id_nocturnal_hypo = "P0009"
        run_analysis(fp=fp)