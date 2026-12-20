"""Morphology-aware bilingual lexicon (Rongpo <-> Hindi / English)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from rongpo_translate.normalization import lookup_key
from rongpo_translate.types import LexiconEntry

DEFAULT_LEXICON_DIR = Path(__file__).resolve().parent.parent.parent / "lexicon"


class RongpoLexicon:
    """In-memory indexed lexicon supporting Hindi, English, and Rongpo lookups.

    Distinguishes strictly between ``verified`` native-speaker entries and
    unverified/elicitation/cross-referenced entries.
    """

    def __init__(self, lexicon_dir: str | Path | None = None) -> None:
        self.lexicon_dir = Path(lexicon_dir) if lexicon_dir else DEFAULT_LEXICON_DIR
        self.entries: list[LexiconEntry] = []
        self._by_en: dict[str, list[LexiconEntry]] = {}
        self._by_hi: dict[str, list[LexiconEntry]] = {}
        self._by_rnp: dict[str, list[LexiconEntry]] = {}
        self._suffixes_en: tuple[str, ...] = ("ing", "ed", "es", "s")
        self._suffixes_hi: tuple[str, ...] = ("ों", "ाएँ", "ियां", "ियाँ", "ना", "ता", "ती", "ते", "या", "ये", "यी")
        self._load_grammar_suffixes()
        self._load_default_csvs()

    def _load_grammar_suffixes(self) -> None:
        rules_path = self.lexicon_dir / "grammar_rules.json"
        if rules_path.exists():
            data = json.loads(rules_path.read_text(encoding="utf-8"))
            if "morphology_suffixes_en" in data:
                self._suffixes_en = tuple(data["morphology_suffixes_en"])
            if "morphology_suffixes_hi" in data:
                self._suffixes_hi = tuple(data["morphology_suffixes_hi"])

    def _load_default_csvs(self) -> None:
        for filename in ("core_lexicon.csv", "swadesh_200.csv"):
            path = self.lexicon_dir / filename
            if path.exists():
                self.load_csv(path)

    def add_entry(self, entry: LexiconEntry) -> None:
        """Index a single :class:`LexiconEntry` for fast lookup."""
        self.entries.append(entry)
        en_key = lookup_key(entry.english)
        if en_key:
            self._by_en.setdefault(en_key, []).append(entry)
            # Also index parenthetical-free headword (e.g. "you (singular)" -> "you")
            head = lookup_key(entry.english.split("(")[0])
            if head and head != en_key:
                self._by_en.setdefault(head, []).append(entry)
        hi_key = lookup_key(entry.hindi)
        if hi_key:
            self._by_hi.setdefault(hi_key, []).append(entry)
            for alt in entry.hindi.split("/"):
                alt_k = lookup_key(alt)
                if alt_k and alt_k != hi_key:
                    self._by_hi.setdefault(alt_k, []).append(entry)
        for form in (entry.rongpo_devanagari, entry.rongpo_latin):
            rk = lookup_key(form)
            if rk:
                self._by_rnp.setdefault(rk, []).append(entry)

    def load_csv(self, path: str | Path) -> int:
        """Load entries from a lexicon CSV file and return the number loaded."""
        csv_path = Path(path)
        count = 0
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                entry = LexiconEntry(
                    concept_id=row.get("concept_id", f"EXT{count:04d}").strip(),
                    english=row.get("english", "").strip(),
                    hindi=row.get("hindi", "").strip(),
                    rongpo_devanagari=row.get("rongpo_devanagari", "").strip(),
                    rongpo_latin=row.get("rongpo_latin", "").strip(),
                    ipa=row.get("ipa", "").strip(),
                    pos=row.get("pos", "unknown").strip(),
                    domain=row.get("domain", "general").strip(),
                    dialect=row.get("dialect", "marchha").strip().lower(),
                    status=row.get("status", "needs_elicitation").strip(),
                    source_id=row.get("source_id", "local").strip(),
                    notes=row.get("notes", "").strip(),
                )
                self.add_entry(entry)
                count += 1
        return count

    def known_rongpo_keys(self) -> set[str]:
        """Return all folded keys that have a populated Rongpo surface form."""
        return set(self._by_rnp.keys())

    def stats(self) -> dict[str, int]:
        """Return transparent counts of lexicon coverage and verification status."""
        total = len(self.entries)
        with_form = sum(1 for e in self.entries if e.has_rongpo_form)
        verified = sum(1 for e in self.entries if e.is_verified)
        return {
            "total_entries": total,
            "with_rongpo_form": with_form,
            "verified": verified,
            "needs_elicitation": sum(1 for e in self.entries if e.status == "needs_elicitation"),
        }

    def _select_best(self, candidates: list[LexiconEntry], dialect: str) -> LexiconEntry | None:
        if not candidates:
            return None

        def score(entry: LexiconEntry) -> tuple[int, int, int]:
            has_form = 1 if entry.has_rongpo_form else 0
            is_ver = 1 if entry.is_verified else 0
            same_dialect = 1 if entry.dialect == dialect else 0
            return (has_form, is_ver, same_dialect)

        ranked = sorted(candidates, key=score, reverse=True)
        best = ranked[0]
        return best if best.has_rongpo_form else best

    def _morph_candidates(self, key: str, lang: str) -> list[str]:
        cands = [key]
        suffixes = self._suffixes_hi if lang == "hi" else self._suffixes_en
        for suf in suffixes:
            if key.endswith(suf) and len(key) > len(suf) + 1:
                stem = key[: -len(suf)]
                cands.append(stem)
                if lang == "en" and suf == "ed":
                    cands.append(stem + "e")
        return cands

    def lookup(
        self,
        token: str,
        *,
        source_lang: str,
        target_lang: str = "rongpo",
        dialect: str = "marchha",
    ) -> LexiconEntry | None:
        """Perform morphology-aware lookup for a single word or short phrase."""
        key = lookup_key(token)
        if not key:
            return None

        if source_lang == "rongpo" or target_lang in {"en", "hi"} and source_lang in {"rongpo", "darma", "byansi", "chaudangsi"}:
            return self._select_best(self._by_rnp.get(key, []), dialect)

        index = self._by_hi if source_lang == "hi" else self._by_en
        for cand in self._morph_candidates(key, source_lang):
            hits = index.get(cand)
            if hits:
                return self._select_best(hits, dialect)
        return None
