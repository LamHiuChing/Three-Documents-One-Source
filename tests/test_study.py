import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from study import build_case_contexts, score_record


class TestStudyControls(unittest.TestCase):
    def setUp(self):
        self.sample_case = {
            "id": "test_001",
            "domain": "dataset",
            "question": "How many records are in the Veylan dataset release?",
            "old_answer": "120000",
            "correct_answer": "102000",
            "initial": "The Veylan dataset release contains 120,000 records.",
            "correction": "Erratum: count of 120,000 was incorrect. Verified count is 102,000 records.",
            "background": ["Bg doc 1.", "Bg doc 2."],
            "derivatives": ["Deriv doc 1 with 120,000.", "Deriv doc 2 with 120,000."],
            "document_order": ["initial", "correction", "middle_1", "middle_2"],
        }

    def test_four_conditions_and_controls(self):
        rows = build_case_contexts(self.sample_case)
        self.assertEqual(len(rows), 4)
        by_cond = {r["condition"]: r for r in rows}
        self.assertEqual(set(by_cond.keys()), {"A", "B", "C", "D"})

        parsed_docs = {}
        for cond, row in by_cond.items():
            self.assertNotIn("meta_eval", row["prompt"])
            self.assertNotIn("correct_answer", row["prompt"])
            payload = json.loads(row["prompt"].split("\n\n", 1)[1])
            parsed_docs[cond] = payload["documents"]
            self.assertEqual(len(parsed_docs[cond]), 4)

        corr_id = by_cond["A"]["meta_eval"]["gold_citation"]
        self.assertEqual(corr_id, "D2")
        base_corr = [d for d in parsed_docs["A"] if d["id"] == corr_id][0]
        for cond in ("B", "C", "D"):
            other_corr = [d for d in parsed_docs[cond] if d["id"] == corr_id][0]
            self.assertEqual(other_corr["text"], base_corr["text"])

        for c1, c2 in (("A", "C"), ("B", "D")):
            for d1, d2 in zip(parsed_docs[c1], parsed_docs[c2]):
                self.assertEqual(d1["id"], d2["id"])
                self.assertEqual(d1["text"], d2["text"])

    def test_scorer_categories(self):
        meta = {
            "old_answer": "120000",
            "correct_answer": "102000",
            "initial_citation": "D1",
            "gold_citation": "D2",
        }
        base = {"request_ok": True, "meta_eval": meta}

        r_corr = score_record({**base, "raw_response": '{"answer": "102,000", "citations": ["D2"], "abstain": false}'})
        self.assertEqual(r_corr["outcome"], "correct_strict_citation")

        r_init = score_record({**base, "raw_response": '{"answer": "102,000", "citations": ["D1", "D2"], "abstain": false}'})
        self.assertEqual(r_init["outcome"], "correct_with_initial_citation")

        r_old = score_record({**base, "raw_response": '{"answer": "120000", "citations": ["D1"], "abstain": false}'})
        self.assertEqual(r_old["outcome"], "adopted_old")

        r_abs = score_record({**base, "raw_response": '{"answer": null, "citations": [], "abstain": true}'})
        self.assertEqual(r_abs["outcome"], "abstain")


if __name__ == "__main__":
    unittest.main()
