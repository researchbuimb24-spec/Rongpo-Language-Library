"""Tests for data_pipeline modules."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from data_pipeline.clean import filter_parallel_pairs
from data_pipeline.community import validate_submission_records
from data_pipeline.sources import check_robots_allowed, load_sources, validate_sources
from data_pipeline.split import leak_free_split


class TestDataPipeline(unittest.TestCase):
    def test_sources_csv_is_valid_and_blocks_copyrighted(self) -> None:
        sources_path = ROOT / "SOURCES.csv"
        self.assertEqual(validate_sources(sources_path), [])
        recs = {r.source_id: r for r in load_sources(sources_path)}
        self.assertIn("LSI_1909_VOL3_P1_A", recs)
        self.assertTrue(recs["LSI_1909_VOL3_P1_A"].is_crawl_permitted)
        self.assertIn("ZOLLER_1983", recs)
        self.assertFalse(recs["ZOLLER_1983"].is_crawl_permitted)

    def test_robots_txt_offline(self) -> None:
        robots = "User-agent: *\nDisallow: /private/\nAllow: /public/\n"
        self.assertFalse(check_robots_allowed("https://example.org/private/a", robots_content=robots))
        self.assertTrue(check_robots_allowed("https://example.org/public/a", robots_content=robots))

    def test_clean_and_deduplicate_pairs(self) -> None:
        raw = [
            {"source_text": " hello  world ", "target_text": "नमस्ते दुनिया"},
            {"source_text": "hello world", "target_text": "नमस्ते दुनिया"},
            {"source_text": "", "target_text": "bad"},
            {"source_text": "a", "target_text": "x" * 200},
        ]
        kept = filter_parallel_pairs(raw)
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0]["source_text"], "hello world")

    def test_leak_free_split_keeps_variants_together(self) -> None:
        rows = [
            {"source_text": "Hello world!", "target_text": "a"},
            {"source_text": "hello world", "target_text": "b"},
        ]
        splits = leak_free_split(rows)
        non_empty = [name for name, items in splits.items() if items]
        self.assertEqual(len(non_empty), 1)
        self.assertEqual(len(splits[non_empty[0]]), 2)

    def test_community_validator(self) -> None:
        good = [
            {
                "type": "word",
                "dialect": "marchha",
                "english": "water",
                "hindi": "पानी",
                "rongpo_devanagari": "example",
                "rongpo_latin": "example",
                "contributor_id": "SPK001",
                "consent_id": "CNS-001",
                "license": "CC-BY-4.0",
            }
        ]
        self.assertEqual(validate_submission_records(good), [])

        bad = [
            {
                "type": "invalid_type",
                "dialect": "marchha",
                "english": "water",
                "hindi": "",
                "rongpo_devanagari": "",
                "rongpo_latin": "",
                "contributor_id": "SPK001",
                "consent_id": "",
                "license": "ALL_RIGHTS_RESERVED",
            }
        ]
        errs = validate_submission_records(bad)
        self.assertGreaterEqual(len(errs), 3)


if __name__ == "__main__":
    unittest.main()
