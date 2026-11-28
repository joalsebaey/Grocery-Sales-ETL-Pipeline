import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ENTRY = Path(__file__).resolve().parents[1] / "main.py"


class TestCLI(unittest.TestCase):
    def run_cli(self, directory):
        return subprocess.run([sys.executable, str(ENTRY)], cwd=directory,
                              capture_output=True, text=True)

    def test_missing_input_reports_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli(directory)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Input file not found", result.stdout)

    def test_cli_status_matches_output_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "data" / "raw"
            raw.mkdir(parents=True)
            pd.DataFrame({"index": [1], "CPI": [200]}).to_parquet(raw / "extra_data.parquet")
            for sales, expected in [(10000, 1), (11000, 0)]:
                with self.subTest(sales=sales):
                    pd.DataFrame({"index": [1], "Store_ID": [1], "Dept": [2],
                                  "Date": ["2023-01-15"], "Weekly_Sales": [sales]}).to_csv(
                        raw / "grocery_sales.csv", index=False)
                    result = self.run_cli(directory)
                    self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
