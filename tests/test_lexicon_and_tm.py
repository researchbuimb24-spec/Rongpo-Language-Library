"""Tests for lexicon schema counts, morphology lookup, and Translation Memory."""

from __future__ import annotations

import csv
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rongpo_translate.lexicon import DEFAULT_LEXICON_DIR, RongpoLexicon
from rongpo_translate.memory import TranslationMemory
from rongpo_translate.pipeline import RongpoTranslator
from rongpo_translate.types import LexiconEntry, TranslationMemoryEntry


class TestLexiconAndTM(unittest.TestCase):
    def test_generated_lexicon_counts_and_honesty(self) -> None:
        with (DEFAULT_LEXICON_DIR / "swadesh_200.csv").open("r", encoding="utf-8") as h:
            swadesh = list(csv.DictReader(h))
        self.assertEqual(len(swadesh), 200)

        with (DEFAULT_LEXICON_DIR / "core_lexicon.csv").open("r", encoding="utf-8") as h:
            core = list(csv.DictReader(h))
        self.assertGreaterEqual(len(core), 1000)

        with (DEFAULT_LEXICON_DIR / "phrases.csv").open("r", encoding="utf-8") as h:
            phrases = list(csv.DictReader(h))
        self.assertGreaterEqual(len(phrases), 200)

        # Ensure zero fabricated verified entries in initial repo
        self.assertEqual(sum(1 for r in core if r["status"] == "verified"), 0)

    def test_morphology_lookup_and_verified_confidence(self) -> None:
        lex = RongpoLexicon()
        lex.add_entry(
            LexiconEntry(
                concept_id="T001",
                english="walk",
                hindi="चलना",
                rongpo_devanagari="टेस्ट_चल",
                rongpo_latin="test_chal",
                dialect="marchha",
                status="verified",
                source_id="UNIT_TEST_FIXTURE",
            )
        )
        # Morphological suffix stripping: "walking" -> "walk"
        hit = lex.lookup("walking", source_lang="en", target_lang="rongpo", dialect="marchha")
        self.assertIsNotNone(hit)
        assert hit is not None
        self.assertTrue(hit.is_verified)

        translator = RongpoTranslator(lexicon=lex, memory=TranslationMemory())
        res = translator.translate("walking", source="en", target="rongpo", script="latin")
        self.assertEqual(res.text, "test_chal")
        self.assertGreater(res.confidence, 0.8)
        self.assertEqual(res.verified_ratio, 1.0)

    def test_tm_exact_and_fuzzy_match(self) -> None:
        tm = TranslationMemory()
        tm.add(
            TranslationMemoryEntry(
                source_text="Good morning",
                target_text="टेस्ट_सुप्रभात",
                source_lang="en",
                target_lang="rongpo",
                dialect="marchha",
                script="devanagari",
                status="verified",
                source_id="UNIT_TEST_FIXTURE",
            )
        )
        translator = RongpoTranslator(memory=tm)
        exact = translator.translate("good morning", source="en", target="rongpo")
        self.assertEqual(exact.engine, "translation_memory_exact")
        self.assertEqual(exact.text, "टेस्ट_सुप्रभात")
        self.assertGreater(exact.confidence, 0.9)

        fuzzy = translator.translate("good mornin", source="en", target="rongpo")
        self.assertEqual(fuzzy.engine, "translation_memory_fuzzy")
        self.assertTrue(any("Fuzzy" in w for w in fuzzy.warnings))


if __name__ == "__main__":
    unittest.main()
