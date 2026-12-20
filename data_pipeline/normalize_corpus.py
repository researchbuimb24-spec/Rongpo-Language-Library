"""Orthography normalization step for corpus files."""

from __future__ import annotations

from typing import Iterable

from rongpo_translate.normalization import normalize_text


def normalize_corpus_records(
    records: Iterable[dict[str, str]],
    *,
    target_script: str = "devanagari",
) -> list[dict[str, str]]:
    """Normalize ``source_text`` and ``target_text`` across parallel corpus records."""
    normalized: list[dict[str, str]] = []
    for rec in records:
        item = dict(rec)
        if "source_text" in item:
            item["source_text"] = normalize_text(item["source_text"])
        if "target_text" in item:
            item["target_text"] = normalize_text(item["target_text"], script=target_script)
        normalized.append(item)
    return normalized
