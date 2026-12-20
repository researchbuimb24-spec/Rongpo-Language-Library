"""Community contribution CSV/JSON schema and validator."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from rongpo_translate.types import ALL_SUPPORTED_DIALECTS

VALID_SUBMISSION_TYPES: tuple[str, ...] = ("word", "phrase", "sentence", "correction")
VALID_LICENSES: tuple[str, ...] = ("CC-BY-4.0", "CC-BY-NC-4.0", "CC0-1.0", "community-restricted")
REQUIRED_FIELDS: tuple[str, ...] = (
    "type",
    "dialect",
    "english",
    "hindi",
    "rongpo_devanagari",
    "rongpo_latin",
    "contributor_id",
    "consent_id",
    "license",
)


def validate_submission_records(records: list[dict[str, Any]]) -> list[str]:
    """Validate community submission dicts and return a list of errors."""
    errors: list[str] = []
    for idx, row in enumerate(records, start=1):
        for field_name in REQUIRED_FIELDS:
            if field_name not in row:
                errors.append(f"Row {idx}: missing field '{field_name}'")
        sub_type = str(row.get("type", "")).strip().lower()
        if sub_type and sub_type not in VALID_SUBMISSION_TYPES:
            errors.append(f"Row {idx}: invalid type '{sub_type}' (allowed: {VALID_SUBMISSION_TYPES})")
        dialect = str(row.get("dialect", "")).strip().lower()
        if dialect and dialect not in ALL_SUPPORTED_DIALECTS:
            errors.append(f"Row {idx}: invalid dialect '{dialect}' (allowed: {ALL_SUPPORTED_DIALECTS})")
        if not str(row.get("rongpo_devanagari", "")).strip() and not str(row.get("rongpo_latin", "")).strip():
            errors.append(f"Row {idx}: at least one of rongpo_devanagari or rongpo_latin is required")
        if not str(row.get("english", "")).strip() and not str(row.get("hindi", "")).strip():
            errors.append(f"Row {idx}: at least one of english or hindi gloss is required")
        if not str(row.get("consent_id", "")).strip():
            errors.append(f"Row {idx}: consent_id is required for ethical provenance tracking")
        lic = str(row.get("license", "")).strip()
        if lic and lic not in VALID_LICENSES:
            errors.append(f"Row {idx}: license '{lic}' must be one of {VALID_LICENSES}")
    return errors


def validate_submission_file(path: str | Path) -> list[str]:
    """Validate a community contribution CSV or JSON/JSONL file."""
    file_path = Path(path)
    if not file_path.exists():
        return [f"File not found: {file_path}"]
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        with file_path.open("r", encoding="utf-8", newline="") as handle:
            records = list(csv.DictReader(handle))
    elif suffix == ".json":
        raw = json.loads(file_path.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            return ["JSON submission must be a list of objects."]
        records = raw
    elif suffix == ".jsonl":
        records = [
            json.loads(line)
            for line in file_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    else:
        return [f"Unsupported file format: {suffix} (use .csv, .json, or .jsonl)"]
    return validate_submission_records(records)
