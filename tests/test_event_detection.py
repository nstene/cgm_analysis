import os
import unittest
import numpy as np

from main import run_analysis

class TestEventDetection(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        cls.data_folder = os.path.join(base_dir, "cgm_data")
        cls.data_filename = "cgm_full_dataset.parquet"
        cls.data_fp = os.path.join(cls.data_folder, cls.data_filename)

    def test_event_detection(self):
        """Runs the analysis and tests the detected events match the provided events."""
        patients = run_analysis(fp=self.data_fp)

        # Check that all events detected for original glucose levels (= not imputed) are correct
        for patient in patients:
            df = patient.patient_df
            assert np.all(df[df["is_imputed"] == False]["event"] == df[df["is_imputed"] == False]["detected_event"])
