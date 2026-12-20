"""Import native-speaker corrections from review CSV into verified JSONL training data."""

from __future__ import annotations

import csv
import json
from pathlib import Path


def import_corrections_to_jsonl(
    review_csv: str | Path,
    output_jsonl: str | Path,
    *,
    require_reviewer_id: bool = True,
) -> dict[str, int]:
    """Read completed review rows and append verified corrections to a JSONL file."""
    in_path = Path(review_csv)
    out_path = Path(output_jsonl)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    imported = 0
    skipped = 0
    records: list[dict[str, object]] = []
    with in_path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            corrected = (row.get("corrected_output") or "").strip()
            reviewer = (row.get("reviewer_id") or "").strip()
            if not corrected:
                skipped += 1
                continue
            if require_reviewer_id and not reviewer:
                skipped += 1
                continue
            records.append(
                {
                    "source_text": (row.get("source_text") or "").strip(),
                    "target_text": corrected,
                    "source_lang": (row.get("source_lang") or "hi").strip(),
                    "target_lang": (row.get("target_lang") or "rongpo").strip(),
                    "dialect": (row.get("dialect") or "marchha").strip(),
                    "script": (row.get("script") or "devanagari").strip(),
                    "status": "verified",
                    "synthetic": False,
                    "reviewer_id": reviewer,
                    "adequacy_1_5": row.get("adequacy_1_5", ""),
                    "fluency_1_5": row.get("fluency_1_5", ""),
                    "notes": (row.get("notes") or "").strip(),
                }
            )
            imported += 1

    with out_path.open("w", encoding="utf-8") as handle:
        for rec in records:
            handle.write(json.dumps(rec, ensure_ascii=False) + "\n")

    return {"imported_verified": imported, "skipped": skipped}
