"""Export translation outputs to CSV for native-speaker review and correction."""

from __future__ import annotations

import csv
from pathlib import Path
from collections.abc import Iterable

from rongpo_translate.types import TranslationResult

REVIEW_COLUMNS: tuple[str, ...] = (
    "id",
    "source_lang",
    "target_lang",
    "dialect",
    "script",
    "source_text",
    "system_output",
    "confidence",
    "coverage",
    "unknown_tokens",
    "warnings",
    "corrected_output",
    "adequacy_1_5",
    "fluency_1_5",
    "reviewer_id",
    "status",
    "notes",
)


def export_review_csv(
    items: Iterable[tuple[str, TranslationResult]],
    output_csv: str | Path,
) -> Path:
    """Write ``(source_text, TranslationResult)`` pairs to a review CSV sheet."""
    out = Path(output_csv)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REVIEW_COLUMNS)
        writer.writeheader()
        for idx, (src_text, res) in enumerate(items, start=1):
            writer.writerow(
                {
                    "id": f"REV{idx:04d}",
                    "source_lang": res.source_lang,
                    "target_lang": res.target_lang,
                    "dialect": res.dialect,
                    "script": res.script,
                    "source_text": src_text,
                    "system_output": res.text,
                    "confidence": f"{res.confidence:.4f}",
                    "coverage": f"{res.coverage:.4f}",
                    "unknown_tokens": ";".join(res.unknown_tokens),
                    "warnings": " | ".join(res.warnings),
                    "corrected_output": "",
                    "adequacy_1_5": "",
                    "fluency_1_5": "",
                    "reviewer_id": "",
                    "status": "pending_review",
                    "notes": "",
                }
            )
    return out
