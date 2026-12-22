import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.evaluate_reexport import FIELDS, evaluate


def row(clip, label, original, export):
    return dict(zip(FIELDS, (clip, label, str(original), str(export))))


class PairedEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            row("r1", "real", 0.1, 0.7),
            row("r2", "real", 0.7, 0.9),
            row("g1", "generated", 0.8, 0.4),
            row("g2", "generated", 0.4, 0.5),
        ]

    def test_error_rates_and_flips(self):
        result = evaluate(self.rows, 0.5, "test fixture")
        real, gen = (result["groups"][key] for key in ("real", "generated"))
        self.assertEqual((real["original_errors"], real["reexport_errors"]), (1, 2))
        self.assertEqual(real["error_rate_change_percentage_points"], 50)
        self.assertEqual(real["correct_to_wrong"], 1)
        self.assertEqual((gen["original_errors"], gen["reexport_errors"]), (1, 1))
        self.assertEqual((gen["correct_to_wrong"], gen["wrong_to_correct"]), (1, 1))

    def test_reject_invalid_inputs(self):
        for invalid in [
            self.rows[:2],
            self.rows + [self.rows[0]],
            self.rows + [row("x", "unknown", 0.2, 0.3)],
            self.rows + [row("x", "real", "nan", 0.2)],
            self.rows + [row("x", "real", 2, 0.2)],
        ]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    evaluate(invalid, 0.5, "test fixture")
        with self.assertRaises(ValueError):
            evaluate(self.rows, float("inf"), "test fixture")

    def test_cli_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.csv"
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(self.rows)
            run = subprocess.run(
                [sys.executable, "src/evaluate_reexport.py", str(path),
                 "--threshold", "0.5", "--model", "simulated test only"],
                check=True, capture_output=True, text=True,
            )
            result = json.loads(run.stdout)
            self.assertEqual(result["groups"]["real"]["reexport_error_rate"], 1)
            self.assertNotIn(str(path), run.stdout)


if __name__ == "__main__":
    unittest.main()
