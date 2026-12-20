"""Translation Memory (TM) with exact and fuzzy matching."""

from __future__ import annotations

import csv
from difflib import SequenceMatcher
from pathlib import Path

from rongpo_translate.normalization import lookup_key
from rongpo_translate.types import TranslationMemoryEntry


class TranslationMemory:
    """Stores parallel sentences for exact and fuzzy retrieval."""

    def __init__(self, entries: list[TranslationMemoryEntry] | None = None) -> None:
        self.entries: list[TranslationMemoryEntry] = list(entries) if entries else []
        self._exact_index: dict[tuple[str, str, str, str], TranslationMemoryEntry] = {}
        for entry in self.entries:
            self._index(entry)

    def _index(self, entry: TranslationMemoryEntry) -> None:
        key = (
            entry.source_lang,
            entry.target_lang,
            entry.dialect,
            lookup_key(entry.source_text),
        )
        # Prefer verified entries over unverified ones for the same key.
        existing = self._exact_index.get(key)
        if existing is None or (entry.status == "verified" and existing.status != "verified"):
            self._exact_index[key] = entry

    def add(self, entry: TranslationMemoryEntry) -> None:
        """Add a sentence pair to the TM."""
        self.entries.append(entry)
        self._index(entry)

    def load_phrases_csv(self, path: str | Path) -> int:
        """Load populated (non-blank) phrases from ``lexicon/phrases.csv`` into TM."""
        csv_path = Path(path)
        if not csv_path.exists():
            return 0
        loaded = 0
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                deva = row.get("rongpo_devanagari", "").strip()
                lat = row.get("rongpo_latin", "").strip()
                if not deva and not lat:
                    continue
                dialect = row.get("dialect", "marchha").strip().lower()
                status = row.get("status", "unverified_seed").strip()
                source_id = row.get("source_id", "phrases_csv").strip()
                target_form = deva or lat
                script = "devanagari" if deva else "latin"
                for src_lang, src_col in (("en", "english"), ("hi", "hindi")):
                    src_text = row.get(src_col, "").strip()
                    if not src_text:
                        continue
                    self.add(
                        TranslationMemoryEntry(
                            source_text=src_text,
                            target_text=target_form,
                            source_lang=src_lang,
                            target_lang="rongpo",
                            dialect=dialect,
                            script=script,
                            status=status,
                            source_id=source_id,
                        )
                    )
                    self.add(
                        TranslationMemoryEntry(
                            source_text=target_form,
                            target_text=src_text,
                            source_lang="rongpo",
                            target_lang=src_lang,
                            dialect=dialect,
                            script="devanagari" if src_lang == "hi" else "latin",
                            status=status,
                            source_id=source_id,
                        )
                    )
                    loaded += 2
        return loaded

    def lookup(
        self,
        text: str,
        *,
        source_lang: str,
        target_lang: str,
        dialect: str = "marchha",
        fuzzy_threshold: float = 0.84,
    ) -> tuple[TranslationMemoryEntry | None, float]:
        """Return ``(entry, similarity_score)`` for the best exact or fuzzy match."""
        q_key = lookup_key(text)
        if not q_key:
            return None, 0.0

        exact = self._exact_index.get((source_lang, target_lang, dialect, q_key))
        if exact is not None:
            return exact, 1.0

        best_entry: TranslationMemoryEntry | None = None
        best_score = 0.0
        for entry in self.entries:
            if entry.source_lang != source_lang or entry.target_lang != target_lang:
                continue
            if entry.dialect != dialect:
                continue
            cand_key = lookup_key(entry.source_text)
            if not cand_key:
                continue
            score = SequenceMatcher(None, q_key, cand_key).ratio()
            if score >= fuzzy_threshold and score > best_score:
                best_score = score
                best_entry = entry
        return best_entry, best_score
