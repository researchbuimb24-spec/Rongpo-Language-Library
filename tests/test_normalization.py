"""Tests for orthography normalization and transliteration helpers."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rongpo_translate.normalization import (
    devanagari_to_latin,
    has_devanagari,
    latin_to_devanagari,
    lookup_key,
    normalize_text,
    render_in_script,
)


class TestNormalization(unittest.TestCase):
    def test_normalize_whitespace_and_danda(self) -> None:
        self.assertEqual(normalize_text("  hello   world | ", script="devanagari"), "hello world ।")
        self.assertEqual(normalize_text("नमस्ते।", script="latin"), "नमस्ते.")

    def test_lookup_key_folds_diacritics(self) -> None:
        self.assertEqual(lookup_key("Raṅ Pɔ Bhāsa"), "rang po bhasa")

    def test_latin_to_devanagari_and_back(self) -> None:
        deva = latin_to_devanagari("pani")
        self.assertTrue(has_devanagari(deva))
        latin = devanagari_to_latin("नमस्ते")
        self.assertIn("n", latin)
        self.assertIn("m", latin)

    def test_render_in_script(self) -> None:
        self.assertTrue(has_devanagari(render_in_script("namaste", "devanagari")))
        self.assertEqual(render_in_script("पानी", "latin"), "pānī")


if __name__ == "__main__":
    unittest.main()
