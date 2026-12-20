"""Tests for the public API of rongpo_translate."""

from __future__ import annotations

import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rongpo_translate import (
    TranslationResult,
    detect_language,
    supported_languages,
    translate,
    translate_async,
    translate_batch,
    translate_batch_async,
)


class TestPublicAPI(unittest.TestCase):
    def test_supported_languages_contains_rongpo_and_sisters(self) -> None:
        codes = {lang.code for lang in supported_languages()}
        self.assertIn("rongpo", codes)
        self.assertIn("hi", codes)
        self.assertIn("en", codes)
        self.assertIn("darma", codes)
        self.assertIn("byansi", codes)
        self.assertIn("chaudangsi", codes)

    def test_detect_language(self) -> None:
        self.assertEqual(detect_language("नमस्ते आप कैसे हैं"), "hi")
        self.assertEqual(detect_language("Hello how are you"), "en")
        self.assertEqual(detect_language("   "), "unknown")

    def test_translate_unknown_words_never_fabricated(self) -> None:
        res = translate("I drink water", source="auto", target="rongpo", script="devanagari")
        self.assertIsInstance(res, TranslationResult)
        self.assertEqual(res.source_lang, "en")
        self.assertEqual(res.target_lang, "rongpo")
        self.assertEqual(res.script, "devanagari")
        self.assertGreaterEqual(res.confidence, 0.0)
        self.assertLessEqual(res.confidence, 0.1)
        self.assertIn("[unknown:", res.text)
        self.assertTrue(any("Unknown" in w for w in res.warnings))
        self.assertTrue(any("endangered" in w.lower() for w in res.warnings))
        self.assertEqual(len(res.unknown_tokens), 3)

    def test_sister_language_dialect_emits_warning(self) -> None:
        res = translate("water", source="en", target="rongpo", script="latin", dialect="darma")
        self.assertEqual(res.dialect, "darma")
        self.assertTrue(any("sister language" in w for w in res.warnings))

    def test_invalid_script_or_dialect_raises(self) -> None:
        with self.assertRaises(ValueError):
            translate("water", script="cyrillic")
        with self.assertRaises(ValueError):
            translate("water", dialect="unknown_valley")

    def test_batch_and_async_variants(self) -> None:
        items = ["water", "fire"]
        batch_res = translate_batch(items, source="en", target="rongpo", script="latin")
        self.assertEqual(len(batch_res), 2)

        single_async = asyncio.run(translate_async("water", source="en", target="rongpo", script="latin"))
        self.assertIsInstance(single_async, TranslationResult)

        batch_async = asyncio.run(translate_batch_async(items, source="en", target="rongpo", script="latin"))
        self.assertEqual(len(batch_async), 2)

    def test_to_dict_has_required_fields(self) -> None:
        d = translate("पानी", source="hi", target="rongpo").to_dict()
        for key in ("text", "source_lang", "target_lang", "script", "confidence", "alternatives", "warnings"):
            self.assertIn(key, d)


if __name__ == "__main__":
    unittest.main()
