#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model_card_check import check_card, main, score, split_frontmatter  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


class FrontmatterTests(unittest.TestCase):
    def test_parses_pairs(self):
        meta, body = split_frontmatter("---\nlicense: mit\nlanguage: [en]\n---\n# Hi\n")
        self.assertEqual(meta["license"], "mit")
        self.assertIn("# Hi", body)

    def test_no_frontmatter(self):
        meta, body = split_frontmatter("# Hi\n")
        self.assertEqual(meta, {})
        self.assertEqual(body, "# Hi\n")

    def test_unclosed_frontmatter(self):
        meta, _ = split_frontmatter("---\nlicense: mit\n# Hi\n")
        self.assertEqual(meta, {})


class CheckTests(unittest.TestCase):
    def test_complete_card_scores_100(self):
        text = (ROOT / "examples" / "complete_card.md").read_text(encoding="utf-8")
        self.assertEqual(score(check_card(text)), 100)

    def test_sparse_card_fails_license(self):
        text = (ROOT / "examples" / "sparse_card.md").read_text(encoding="utf-8")
        results = check_card(text)
        self.assertFalse(results["license"])
        self.assertLess(score(results), 60)

    def test_license_in_body_counts(self):
        results = check_card("# M\n\nReleased under the Apache 2.0 license.\n")
        self.assertTrue(results["license"])

    def test_empty_license_value_fails(self):
        results = check_card("---\nlicense:\n---\n# M\n")
        self.assertFalse(results["license"])

    def test_evaluation_needs_numbers(self):
        results = check_card("# M\n\n## Evaluation\n\nWe ran benchmarks and they look great.\n")
        self.assertFalse(results["evaluation"])

    def test_evaluation_with_percent_passes(self):
        results = check_card("# M\n\n## Evaluation\n\nBenchmark accuracy: 61.4%.\n")
        self.assertTrue(results["evaluation"])

    def test_context_variants(self):
        for text in ("128k tokens", "context of 4096 tokens", "1M token context"):
            self.assertTrue(check_card(text)["context"], text)

    def test_no_code_block_fails_usage(self):
        self.assertFalse(check_card("# M\n\nJust prose.\n")["usage"])

    def test_empty_card_scores_zero(self):
        self.assertEqual(score(check_card("")), 0)


class CliTests(unittest.TestCase):
    def test_complete_card_exit_zero(self):
        self.assertEqual(main([str(ROOT / "examples" / "complete_card.md")]), 0)

    def test_sparse_card_exit_one(self):
        self.assertEqual(main([str(ROOT / "examples" / "sparse_card.md")]), 1)

    def test_min_score_gate(self):
        self.assertEqual(main([str(ROOT / "examples" / "complete_card.md"), "--min-score", "101"]), 1)

    def test_missing_file_exit_two(self):
        self.assertEqual(main(["/nonexistent/card.md"]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
