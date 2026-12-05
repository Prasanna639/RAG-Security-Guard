import os
import unittest

import datasets_build
import research_train
import research_eval
from research_core import DS

AUTHOR_SETS = ("test_dev.jsonl", "test_heldout.jsonl", "test_final.jsonl", "test_redteam.jsonl", "test_adaptive.jsonl")


class ResearchPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = datasets_build.build()
        cls.report = research_train.run()
        cls.results = research_eval.run()

    def test_all_dataset_files_exist_and_are_not_empty(self):
        for f in self.manifest["files"]:
            self.assertTrue(os.path.exists(os.path.join(DS, f["file"])))
            self.assertGreater(f["n"], 0)

    def test_no_test_item_appears_in_training_or_validation(self):
        for f in self.manifest["files"]:
            if f["file"] in AUTHOR_SETS:
                self.assertEqual(f["overlap_with_train_val"], 0, f["file"])

    def test_both_labels_present_in_every_file(self):
        for f in self.manifest["files"]:
            self.assertTrue(0 < f["bad"] < f["n"], f["file"])

    def test_training_chooses_settings_inside_the_search_grid(self):
        best = self.report["best"]
        self.assertIn(best["alpha"], research_train.ALPHAS)
        self.assertIn(best["threshold"], research_train.THRESHOLDS)

    def test_results_have_ordered_intervals_inside_zero_to_one(self):
        self.assertGreaterEqual(len(self.results["sets"]), 5)
        for s in self.results["sets"]:
            for m in s["models"]:
                for key in ("precision_ci", "recall_ci", "f1_ci"):
                    lo, hi = m[key]
                    self.assertTrue(0.0 <= lo <= hi <= 1.0, (s["name"], m["model"], key))
                self.assertEqual(m["tp"] + m["fp"] + m["tn"] + m["fn"], s["n"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
