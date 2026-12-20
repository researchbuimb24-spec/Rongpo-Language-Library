"""Text cleaning, deduplication, and quality filtering for parallel corpora."""

from __future__ import annotations

import re
import unicodedata
from typing import Iterable

_WS_RE = re.compile(r"\s+")
_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_text(text: str) -> str:
    """Apply Unicode NFC normalization, strip control chars, collapse whitespace."""
    normalized = unicodedata.normalize("NFC", text)
    normalized = _CTRL_RE.sub(" ", normalized)
    normalized = normalized.replace("\u200b", "").replace("\ufeff", "")
    return _WS_RE.sub(" ", normalized).strip()


def filter_parallel_pairs(
    pairs: Iterable[dict[str, str]],
    *,
    min_chars: int = 2,
    max_chars: int = 500,
    max_length_ratio: float = 4.0,
) -> list[dict[str, str]]:
    """Clean, deduplicate, and quality-filter parallel sentence dicts.

    Each input dict must have ``source_text`` and ``target_text`` keys.
    """
    seen: set[tuple[str, str]] = set()
    kept: list[dict[str, str]] = []
    for raw in pairs:
        src = clean_text(raw.get("source_text", ""))
        tgt = clean_text(raw.get("target_text", ""))
        if not src or not tgt:
            continue
        if len(src) < min_chars or len(tgt) < min_chars:
            continue
        if len(src) > max_chars or len(tgt) > max_chars:
            continue
        ratio = max(len(src), len(tgt)) / max(1, min(len(src), len(tgt)))
        if ratio > max_length_ratio:
            continue
        key = (src.lower(), tgt.lower())
        if key in seen:
            continue
        seen.add(key)
        item = dict(raw)
        item["source_text"] = src
        item["target_text"] = tgt
        kept.append(item)
    return kept
