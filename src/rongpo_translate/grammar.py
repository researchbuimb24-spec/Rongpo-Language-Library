"""Rule-based Tibeto-Burman grammar layer for Rongpo.

Applies structural, non-fabricating transformations derived from
``lexicon/grammar_rules.json``:
- English SVO -> SOV clause reordering.
- English preposition -> postposition inversion with case-role labels.
- Hindi case-marker / postposition annotation.
- Never invents unverified surface affixes.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from rongpo_translate.normalization import is_punctuation, lookup_key

DEFAULT_RULES_PATH = Path(__file__).resolve().parent.parent.parent / "lexicon" / "grammar_rules.json"


@dataclass(slots=True)
class ReorderResult:
    """Output of the structural rule engine."""

    tokens: list[str]
    applied_rules: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


class RongpoGrammarEngine:
    """Applies documented West Himalayish structural transformations."""

    def __init__(self, rules_path: str | Path | None = None) -> None:
        self.rules_path = Path(rules_path) if rules_path else DEFAULT_RULES_PATH
        data = (
            json.loads(self.rules_path.read_text(encoding="utf-8"))
            if self.rules_path.exists()
            else {}
        )
        self.english_prepositions: dict[str, str] = data.get("english_prepositions", {})
        self.english_subjects: set[str] = set(data.get("english_subject_pronouns", []))
        self.english_verbs: set[str] = set(data.get("english_auxiliaries_and_verbs", []))
        self.hindi_case_markers: dict[str, str] = {}
        for case_label, info in data.get("case_markers", {}).items():
            for hi_equiv in info.get("hindi_equivalents", []):
                self.hindi_case_markers[hi_equiv] = case_label
        self.hi_questions: set[str] = set(data.get("hindi_question_words", []))
        self.en_questions: set[str] = set(data.get("english_question_words", []))

    def apply_source_to_rongpo(
        self,
        tokens: list[str],
        *,
        source_lang: str,
    ) -> ReorderResult:
        """Transform source token order toward Rongpo SOV / head-final structure."""
        applied: list[str] = []
        notes: list[str] = []

        # Separate trailing punctuation so SOV verb moves *before* punctuation.
        trailing_punct: list[str] = []
        core = list(tokens)
        while core and is_punctuation(core[-1]):
            trailing_punct.insert(0, core.pop())

        if source_lang == "en" and len(core) >= 2:
            # 1. Preposition -> Postposition inversion (e.g. "in house" -> "house in")
            i = 0
            inverted: list[str] = []
            while i < len(core):
                low = lookup_key(core[i])
                if low in self.english_prepositions and i + 1 < len(core):
                    prep = core[i]
                    obj_word = core[i + 1]
                    case_tag = self.english_prepositions[low]
                    inverted.append(obj_word)
                    inverted.append(prep)
                    applied.append(f"prep_to_postpos:{low}->{case_tag}")
                    i += 2
                    continue
                inverted.append(core[i])
                i += 1
            core = inverted

            # 2. Simple English SVO -> SOV reorder: [Subject] [Verb] [Object...] -> [Subject] [Object...] [Verb]
            if len(core) >= 3:
                first_low = lookup_key(core[0])
                second_low = lookup_key(core[1])
                if first_low in self.english_subjects and second_low in self.english_verbs:
                    subj = core[0]
                    verb = core[1]
                    rest = core[2:]
                    core = [subj, *rest, verb]
                    applied.append("en_svo_to_sov")

        elif source_lang == "hi":
            # Hindi is already SOV and postpositional — preserve order and note case roles.
            for tok in core:
                if tok in self.hindi_case_markers:
                    applied.append(f"hi_case_detected:{self.hindi_case_markers[tok]}")
            if any(tok in self.hi_questions for tok in core):
                applied.append("hi_interrogative_clause")
                notes.append("Question particle placement varies by dialect; verify with native speaker.")

        if source_lang == "en" and any(lookup_key(t) in self.en_questions for t in core):
            applied.append("en_interrogative_clause")

        return ReorderResult(
            tokens=[*core, *trailing_punct],
            applied_rules=applied,
            notes=notes,
        )
