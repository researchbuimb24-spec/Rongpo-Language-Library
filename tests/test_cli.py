"""Tests for the CLI entry point."""

from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rongpo_translate.cli import main


class TestCLI(unittest.TestCase):
    def test_cli_translate_json(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["translate", "water", "--source", "en", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["target_lang"], "rongpo")
        self.assertIn("warnings", payload)

    def test_cli_stats(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["stats"])
        self.assertEqual(code, 0)
        stats = json.loads(buf.getvalue())
        self.assertGreaterEqual(stats["total_entries"], 1000)
        self.assertEqual(stats["verified"], 0)


if __name__ == "__main__":
    unittest.main()
