"""Core data types and constants for ``rongpo_translate``."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

Script = Literal["devanagari", "latin", "ipa"]
Dialect = Literal["marchha", "tolchha", "darma", "byansi", "chaudangsi"]
VerificationStatus = Literal[
    "verified",
    "unverified_seed",
    "cross_ref_almora",
    "loanword",
    "needs_elicitation",
]

RONGPO_PROPER_DIALECTS: tuple[str, ...] = ("marchha", "tolchha")
SISTER_ALMORA_LANGUAGES: tuple[str, ...] = ("darma", "byansi", "chaudangsi")
ALL_SUPPORTED_DIALECTS: tuple[str, ...] = (
    RONGPO_PROPER_DIALECTS + SISTER_ALMORA_LANGUAGES
)
SUPPORTED_SCRIPTS: tuple[str, ...] = ("devanagari", "latin", "ipa")


@dataclass(slots=True)
class LanguageInfo:
    """Metadata describing a language or dialect supported by the library."""

    code: str
    name: str
    iso_639_3: str | None
    glottocode: str | None
    family: str
    native_scripts: tuple[str, ...]
    is_primary_target: bool = False
    dialects: tuple[str, ...] = ()
    notes: str = ""


@dataclass(slots=True)
class LexiconEntry:
    """A single bilingual/multilingual entry in the Rongpo lexicon."""

    concept_id: str
    english: str
    hindi: str
    rongpo_devanagari: str = ""
    rongpo_latin: str = ""
    ipa: str = ""
    pos: str = "unknown"
    domain: str = "general"
    dialect: str = "marchha"
    status: str = "needs_elicitation"
    source_id: str = "COMMUNITY_SEED_SCHEMA"
    notes: str = ""

    @property
    def has_rongpo_form(self) -> bool:
        """Return True if at least one non-empty Rongpo surface form exists."""
        return bool(self.rongpo_devanagari.strip() or self.rongpo_latin.strip())

    @property
    def is_verified(self) -> bool:
        """Return True only when native-speaker review has verified this entry."""
        return self.status == "verified" and self.has_rongpo_form

    def form_for_script(self, script: str) -> str:
        """Return the best available Rongpo surface form for the requested script."""
        script_l = script.lower()
        if script_l == "devanagari":
            return self.rongpo_devanagari.strip() or self.rongpo_latin.strip()
        if script_l == "latin":
            return self.rongpo_latin.strip() or self.rongpo_devanagari.strip()
        if script_l == "ipa":
            return (
                self.ipa.strip()
                or self.rongpo_latin.strip()
                or self.rongpo_devanagari.strip()
            )
        return self.rongpo_devanagari.strip() or self.rongpo_latin.strip()


@dataclass(slots=True)
class TranslationMemoryEntry:
    """A parallel sentence pair stored in the Translation Memory."""

    source_text: str
    target_text: str
    source_lang: str
    target_lang: str
    dialect: str = "marchha"
    script: str = "devanagari"
    status: str = "unverified_seed"
    source_id: str = "local"
    notes: str = ""


@dataclass(slots=True)
class TranslationResult:
    """Structured translation output returned by :func:`translate`.

    Required public attributes:
        text: The translated (or transliteration-fallback) text.
        source_lang: Detected or specified source language code.
        target_lang: Target language code.
        script: Output script (``devanagari``, ``latin``, or ``ipa``).
        confidence: Calibrated confidence score in ``[0.0, 1.0]``.
        alternatives: Optional alternative renderings / candidate glosses.
        warnings: Human-readable transparency warnings (e.g., unknown words,
            unverified entries, dialect cross-reference, endangered-language notice).
    """

    text: str
    source_lang: str
    target_lang: str
    script: str
    confidence: float
    alternatives: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    dialect: str = "marchha"
    engine: str = "dictionary+rules"
    coverage: float = 0.0
    verified_ratio: float = 0.0
    unknown_tokens: list[str] = field(default_factory=list)
    applied_rules: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Serialize this result to a JSON-compatible dictionary."""
        return {
            "text": self.text,
            "source_lang": self.source_lang,
            "target_lang": self.target_lang,
            "script": self.script,
            "confidence": round(float(self.confidence), 4),
            "alternatives": list(self.alternatives),
            "warnings": list(self.warnings),
            "dialect": self.dialect,
            "engine": self.engine,
            "coverage": round(float(self.coverage), 4),
            "verified_ratio": round(float(self.verified_ratio), 4),
            "unknown_tokens": list(self.unknown_tokens),
            "applied_rules": list(self.applied_rules),
            "metadata": dict(self.metadata),
        }
