"""Tests for review export/import workflow and evaluation metrics."""

from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from review.evaluate import compute_bleu, compute_chrf_pp, evaluate_predictions
from review.export_review import export_review_csv
from review.import_corrections import import_corrections_to_jsonl
from rongpo_translate import translate


class TestReviewAndEvaluation(unittest.TestCase):
    def test_metrics_perfect_vs_disjoint(self) -> None:
        hyps = ["alpha beta gamma delta"]
        refs = ["alpha beta gamma delta"]
        self.assertEqual(compute_bleu(hyps, refs), 100.0)
        self.assertEqual(compute_chrf_pp(hyps, refs), 100.0)

        bad_hyps = ["xxxx yyyy"]
        self.assertLess(compute_chrf_pp(bad_hyps, refs), 5.0)
        report = evaluate_predictions(
            hyps,
            refs,
            lexical_coverages=[0.75],
            adequacy_scores=[4.0],
            fluency_scores=[3.5],
        )
        self.assertEqual(report["num_sentences"], 1)
        self.assertEqual(report["mean_lexical_coverage_pct"], 75.0)

    def test_export_and_import_corrections_roundtrip(self) -> None:
        res = translate("water", source="en", target="rongpo")
        with tempfile.TemporaryDirectory() as tmp:
            review_csv = Path(tmp) / "review.csv"
            export_review_csv([("water", res)], review_csv)
            with review_csv.open("r", encoding="utf-8", newline="") as h:
                rows = list(csv.DictReader(h))
            self.assertEqual(len(rows), 1)
            rows[0]["corrected_output"] = "verified_water_form"
            rows[0]["reviewer_id"] = "NATIVE_SPK_01"
            with review_csv.open("w", encoding="utf-8", newline="") as h:
                writer = csv.DictWriter(h, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            out_jsonl = Path(tmp) / "verified.jsonl"
            stats = import_corrections_to_jsonl(review_csv, out_jsonl)
            self.assertEqual(stats["imported_verified"], 1)
            self.assertTrue(out_jsonl.exists())


if __name__ == "__main__":
    unittest.main()
