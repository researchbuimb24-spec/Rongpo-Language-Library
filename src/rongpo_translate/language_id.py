"""Language detection and supported-language registry."""

from __future__ import annotations

import re

from rongpo_translate.normalization import has_devanagari, has_latin, lookup_key
from rongpo_translate.types import LanguageInfo

_SUPPORTED_LANGUAGES: dict[str, LanguageInfo] = {
    "rongpo": LanguageInfo(
        code="rongpo",
        name="Rongpo (Rangpo / Raṅ Pɔ Bhāsa)",
        iso_639_3="rnp",
        glottocode="rong1264",
        family="Sino-Tibetan / West Himalayish",
        native_scripts=("devanagari", "latin"),
        is_primary_target=True,
        dialects=("marchha", "tolchha"),
        notes="Endangered language of Niti and Mana valleys, Chamoli, Uttarakhand.",
    ),
    "darma": LanguageInfo(
        code="darma",
        name="Darma (Darmiya)",
        iso_639_3="drd",
        glottocode="darm1243",
        family="Sino-Tibetan / West Himalayish (Almora)",
        native_scripts=("devanagari", "latin"),
        notes="Sister language of Darma Valley, Pithoragarh (kept separate from Rongpo proper).",
    ),
    "byansi": LanguageInfo(
        code="byansi",
        name="Byansi (Byangsi / Byangkho)",
        iso_639_3="bee",
        glottocode="byan1241",
        family="Sino-Tibetan / West Himalayish (Almora)",
        native_scripts=("devanagari", "latin"),
        notes="Sister language of Byans Valley, Pithoragarh (kept separate from Rongpo proper).",
    ),
    "chaudangsi": LanguageInfo(
        code="chaudangsi",
        name="Chaudangsi (Bangba)",
        iso_639_3="cdn",
        glottocode="chau1256",
        family="Sino-Tibetan / West Himalayish (Almora)",
        native_scripts=("devanagari", "latin"),
        notes="Sister language of Chaudans Valley, Pithoragarh (kept separate from Rongpo proper).",
    ),
    "hi": LanguageInfo(
        code="hi",
        name="Hindi",
        iso_639_3="hin",
        glottocode="hind1269",
        family="Indo-European / Indo-Aryan",
        native_scripts=("devanagari",),
    ),
    "en": LanguageInfo(
        code="en",
        name="English",
        iso_639_3="eng",
        glottocode="stan1293",
        family="Indo-European / Germanic",
        native_scripts=("latin",),
    ),
}

_LANGUAGE_ALIASES: dict[str, str] = {
    "rnp": "rongpo",
    "rangpo": "rongpo",
    "rongpa": "rongpo",
    "marchha": "rongpo",
    "tolchha": "rongpo",
    "drd": "darma",
    "darmiya": "darma",
    "bee": "byansi",
    "byangsi": "byansi",
    "cdn": "chaudangsi",
    "hin": "hi",
    "hindi": "hi",
    "eng": "en",
    "english": "en",
}

_HINDI_STOPWORDS = {
    "है", "हैं", "था", "थे", "थी", "मैं", "तुम", "आप", "हम", "वह", "वे",
    "यह", "ये", "का", "की", "के", "को", "में", "से", "पर", "और", "नहीं",
    "क्या", "कहाँ", "कब", "क्यों", "कैसे", "कौन", "मुझे", "मेरा", "मेरी",
    "नमस्ते", "धन्यवाद", "कृपया", "पानी", "खाना", "घर", "जाना", "आना",
}

_ENGLISH_STOPWORDS = {
    "the", "is", "are", "am", "was", "were", "i", "you", "he", "she", "we",
    "they", "it", "to", "in", "on", "at", "of", "for", "and", "or", "but",
    "not", "what", "where", "when", "why", "how", "who", "this", "that",
    "hello", "please", "thank", "water", "food", "house", "go", "come",
}

_NON_LATIN_NON_DEVA_SCRIPTS: list[tuple[str, re.Pattern[str]]] = [
    ("ar", re.compile(r"[\u0600-\u06FF]")),
    ("zh", re.compile(r"[\u4E00-\u9FFF]")),
    ("ja", re.compile(r"[\u3040-\u30FF]")),
    ("ko", re.compile(r"[\uAC00-\uD7AF]")),
    ("ru", re.compile(r"[\u0400-\u04FF]")),
    ("bo", re.compile(r"[\u0F00-\u0FFF]")),
    ("bn", re.compile(r"[\u0980-\u09FF]")),
    ("ta", re.compile(r"[\u0B80-\u0BFF]")),
]


def canonicalize_language(code: str) -> str:
    """Normalize a language name, ISO 639-3 code, or alias to its canonical code."""
    key = code.strip().lower()
    if key == "auto":
        return "auto"
    return _LANGUAGE_ALIASES.get(key, key)


def supported_languages() -> list[LanguageInfo]:
    """Return metadata for all languages supported by ``rongpo_translate``."""
    return list(_SUPPORTED_LANGUAGES.values())


def detect_language(text: str, *, known_rongpo_terms: set[str] | None = None) -> str:
    """Detect the language of ``text`` using lexical clues and script heuristics.

    Returns canonical codes such as ``"hi"``, ``"en"``, ``"rongpo"``, or a
    best-effort ISO code for other scripts (``"bo"``, ``"zh"``, ``"ar"``, etc.).
    """
    if not text or not text.strip():
        return "unknown"

    tokens = set(lookup_key(text).split())
    if known_rongpo_terms and tokens:
        rongpo_hits = len(tokens & known_rongpo_terms)
        if rongpo_hits >= max(1, len(tokens) // 2):
            return "rongpo"

    if has_devanagari(text):
        hi_hits = len(tokens & _HINDI_STOPWORDS)
        if hi_hits > 0:
            return "hi"
        # Default Devanagari fallback is Hindi unless Rongpo lexical matches exist.
        return "hi"

    for lang_code, pattern in _NON_LATIN_NON_DEVA_SCRIPTS:
        if pattern.search(text):
            return lang_code

    if has_latin(text):
        en_hits = len(tokens & _ENGLISH_STOPWORDS)
        if en_hits > 0:
            return "en"
        return "en"

    return "unknown"
