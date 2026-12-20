"""Tests for the rule-based Tibeto-Burman grammar engine."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rongpo_translate.grammar import RongpoGrammarEngine


class TestGrammarEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = RongpoGrammarEngine()

    def test_english_svo_to_sov(self) -> None:
        res = self.engine.apply_source_to_rongpo(["I", "drink", "water", "."], source_lang="en")
        self.assertEqual(res.tokens, ["I", "water", "drink", "."])
        self.assertIn("en_svo_to_sov", res.applied_rules)

    def test_preposition_to_postposition(self) -> None:
        res = self.engine.apply_source_to_rongpo(["in", "house"], source_lang="en")
        self.assertEqual(res.tokens, ["house", "in"])
        self.assertIn("prep_to_postpos:in->LOC", res.applied_rules)

    def test_hindi_case_detection(self) -> None:
        res = self.engine.apply_source_to_rongpo(["राम", "ने", "पानी", "पिया"], source_lang="hi")
        self.assertEqual(res.tokens, ["राम", "ने", "पानी", "पिया"])
        self.assertIn("hi_case_detected:ERG", res.applied_rules)


if __name__ == "__main__":
    unittest.main()
