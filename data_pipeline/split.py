"""Leak-free deterministic train/dev/test splitter."""

from __future__ import annotations

import hashlib
import re
from typing import Iterable

_PUNCT_RE = re.compile(r"[^\w\s\u0900-\u097f]+", re.UNICODE)


def _group_key(text: str) -> str:
    """Create a normalized grouping key so near-duplicates stay in one split."""
    cleaned = _PUNCT_RE.sub("", text.lower())
    cleaned = " ".join(cleaned.split())
    return cleaned


def leak_free_split(
    records: Iterable[dict[str, str]],
    *,
    train_ratio: float = 0.8,
    dev_ratio: float = 0.1,
    test_ratio: float = 0.1,
    seed: int = 42,
) -> dict[str, list[dict[str, str]]]:
    """Split parallel records into ``train``, ``dev``, and ``test`` without leakage.

    Grouping by normalized source text ensures identical or punctuation-variant
    sentences never appear across different splits.
    """
    total_ratio = train_ratio + dev_ratio + test_ratio
    if abs(total_ratio - 1.0) > 1e-6:
        raise ValueError(f"Split ratios must sum to 1.0, got {total_ratio:.4f}")

    splits: dict[str, list[dict[str, str]]] = {"train": [], "dev": [], "test": []}
    train_cut = train_ratio
    dev_cut = train_ratio + dev_ratio

    for rec in records:
        key = _group_key(rec.get("source_text", ""))
        digest = hashlib.sha256(f"{seed}:{key}".encode("utf-8")).hexdigest()
        bucket = int(digest[:12], 16) / float(0xFFFFFFFFFFFF)
        if bucket < train_cut:
            splits["train"].append(rec)
        elif bucket < dev_cut:
            splits["dev"].append(rec)
        else:
            splits["test"].append(rec)
    return splits
