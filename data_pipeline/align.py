"""Simple sentence alignment utilities for elicitation & grammar bitext."""

from __future__ import annotations


def align_equal_length(
    source_lines: list[str],
    target_lines: list[str],
    *,
    source_lang: str = "hi",
    target_lang: str = "rongpo",
    dialect: str = "marchha",
    status: str = "unverified_seed",
    source_id: str = "manual",
) -> list[dict[str, str]]:
    """Align line-matched source and target lists; raise if counts mismatch."""
    if len(source_lines) != len(target_lines):
        raise ValueError(
            f"Line count mismatch: {len(source_lines)} source vs {len(target_lines)} target."
        )
    return [
        {
            "source_text": s.strip(),
            "target_text": t.strip(),
            "source_lang": source_lang,
            "target_lang": target_lang,
            "dialect": dialect,
            "status": status,
            "source_id": source_id,
        }
        for s, t in zip(source_lines, target_lines)
        if s.strip() and t.strip()
    ]
