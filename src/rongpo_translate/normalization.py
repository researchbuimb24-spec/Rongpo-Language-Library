"""Orthography normalization, script detection, and deterministic transliteration.

Follows ``docs/NORMALIZATION_SCHEME.md``:
- Devanagari is the primary output script for Rongpo.
- Latin transliteration is the secondary output script.
- IPA is returned when documented; never fabricated.
"""

from __future__ import annotations

import re
import unicodedata

_WS_RE = re.compile(r"\s+")
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_LATIN_RE = re.compile(r"[A-Za-z\u00C0-\u024F\u1E00-\u1EFF]")
_TOKEN_RE = re.compile(r"[\u0900-\u097F]+|[A-Za-z\u00C0-\u024F\u1E00-\u1EFF]+(?:'[A-Za-z]+)?|\d+|[^\s]")

# Folding map for fuzzy/lookup keys (preserves display form separately)
_LATIN_FOLD_MAP = str.maketrans(
    {
        "ā": "a", "ī": "i", "ū": "u", "ē": "e", "ō": "o", "ɔ": "o",
        "ṅ": "ng", "ṇ": "n", "ñ": "ny", "ŋ": "ng",
        "ṭ": "t", "ḍ": "d", "ś": "sh", "ṣ": "sh",
        "ḥ": "h", "ṃ": "m", "ṛ": "r",
    }
)

# Deterministic consonant/vowel tables for fallback Latin <-> Devanagari transliteration.
_DIGRAPH_TO_DEVA: list[tuple[str, str]] = [
    ("chh", "छ"), ("ksh", "क्ष"), ("kh", "ख"), ("gh", "घ"),
    ("ch", "च"), ("jh", "झ"), ("th", "थ"), ("dh", "ध"),
    ("ph", "फ"), ("bh", "भ"), ("sh", "श"), ("ng", "ङ"),
    ("ny", "ञ"), ("aa", "आ"), ("ee", "ई"), ("ii", "ई"),
    ("oo", "ऊ"), ("uu", "ऊ"), ("ai", "ऐ"), ("au", "औ"),
]

_SINGLE_CONS_TO_DEVA: dict[str, str] = {
    "k": "क", "g": "ग", "c": "च", "j": "ज", "t": "त", "d": "द",
    "n": "न", "p": "प", "b": "ब", "m": "म", "y": "य", "r": "र",
    "l": "ल", "v": "व", "w": "व", "s": "स", "h": "ह", "f": "फ़",
    "z": "ज़", "q": "क", "x": "क्स",
}

_VOWEL_INDEP_TO_DEVA: dict[str, str] = {
    "a": "अ", "e": "ए", "i": "इ", "o": "ओ", "u": "उ",
}

_VOWEL_MATRA_TO_DEVA: dict[str, str] = {
    "a": "", "ā": "ा", "i": "ि", "ī": "ी", "u": "ु", "ū": "ू",
    "e": "े", "o": "ो", "ɔ": "ॉ",
}

_DEVA_TO_LATIN_MAP: dict[str, str] = {
    "अ": "a", "आ": "ā", "इ": "i", "ई": "ī", "उ": "u", "ऊ": "ū",
    "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o",
    "ा": "ā", "ि": "i", "ी": "ī", "ु": "u", "ू": "ū",
    "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॉ": "o",
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ṅ",
    "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "ñ",
    "ट": "ṭ", "ठ": "ṭh", "ड": "ḍ", "ढ": "ḍh", "ण": "ṇ",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "v",
    "श": "sh", "ष": "ṣ", "स": "s", "ह": "h",
    "ं": "n", "ँ": "n", "ः": "h", "्": "", "।": ".", "॥": ".",
}


def normalize_text(text: str, *, script: str | None = None) -> str:
    """Normalize text with Unicode NFC, whitespace collapsing, and script cleanup."""
    if not text:
        return ""
    s = unicodedata.normalize("NFC", text)
    s = s.replace("\u200b", "").replace("\ufeff", "")
    s = _WS_RE.sub(" ", s).strip()
    if script:
        script_l = script.lower()
        if script_l == "devanagari":
            s = s.replace("|", "।")
        elif script_l == "latin":
            s = s.replace("।", ".").replace("॥", ".")
    return s


def lookup_key(text: str) -> str:
    """Return a canonical folded lookup key for dictionary/TM matching."""
    norm = normalize_text(text).lower()
    norm = norm.translate(_LATIN_FOLD_MAP)
    norm = re.sub(r"[।॥.,!?;:\"'()\[\]{}]", " ", norm)
    return _WS_RE.sub(" ", norm).strip()


def tokenize(text: str) -> list[str]:
    """Tokenize mixed Devanagari/Latin text while keeping punctuation tokens."""
    return _TOKEN_RE.findall(normalize_text(text))


def is_punctuation(token: str) -> bool:
    """Return True if a token is pure punctuation."""
    return bool(token) and all(unicodedata.category(ch).startswith("P") for ch in token)


def has_devanagari(text: str) -> bool:
    return bool(_DEVANAGARI_RE.search(text))


def has_latin(text: str) -> bool:
    return bool(_LATIN_RE.search(text))


def latin_to_devanagari(text: str) -> str:
    """Deterministic fallback transliteration from Latin text to Devanagari.

    NOTE: This is strictly a phonetic/orthographic fallback for unknown tokens
    and is NOT a true translation.
    """
    norm = normalize_text(text, script="latin").lower()
    words_out: list[str] = []
    for word in norm.split():
        if has_devanagari(word) or is_punctuation(word) or word.isdigit():
            words_out.append(word)
            continue
        i = 0
        out: list[str] = []
        last_was_cons = False
        while i < len(word):
            matched = False
            for dg, deva in _DIGRAPH_TO_DEVA:
                if word.startswith(dg, i):
                    if dg in {"aa", "ee", "ii", "oo", "uu", "ai", "au"} and last_was_cons:
                        matra = {"aa": "ा", "ee": "ी", "ii": "ी", "oo": "ू", "uu": "ू", "ai": "ै", "au": "ौ"}[dg]
                        out.append(matra)
                        last_was_cons = False
                    else:
                        out.append(deva)
                        last_was_cons = dg not in {"aa", "ee", "ii", "oo", "uu", "ai", "au"}
                    i += len(dg)
                    matched = True
                    break
            if matched:
                continue
            ch = word[i]
            if ch in _VOWEL_INDEP_TO_DEVA or ch in _VOWEL_MATRA_TO_DEVA:
                if last_was_cons:
                    out.append(_VOWEL_MATRA_TO_DEVA.get(ch, ""))
                else:
                    out.append(_VOWEL_INDEP_TO_DEVA.get(ch, ch))
                last_was_cons = False
            elif ch in _SINGLE_CONS_TO_DEVA:
                if last_was_cons:
                    out.append("्")
                out.append(_SINGLE_CONS_TO_DEVA[ch])
                last_was_cons = True
            else:
                out.append(ch)
                last_was_cons = False
            i += 1
        words_out.append("".join(out))
    return " ".join(words_out)


def devanagari_to_latin(text: str) -> str:
    """Deterministic fallback transliteration from Devanagari text to Latin."""
    norm = normalize_text(text)
    out: list[str] = []
    for ch in norm:
        out.append(_DEVA_TO_LATIN_MAP.get(ch, ch))
    return _WS_RE.sub(" ", "".join(out)).strip()


def render_in_script(text: str, script: str) -> str:
    """Render ``text`` in the requested script (``devanagari``, ``latin``, ``ipa``)."""
    script_l = script.lower()
    if script_l == "devanagari":
        return latin_to_devanagari(text) if has_latin(text) and not has_devanagari(text) else normalize_text(text, script="devanagari")
    if script_l == "latin":
        return devanagari_to_latin(text) if has_devanagari(text) else normalize_text(text, script="latin")
    if script_l == "ipa":
        # Never fabricate IPA; return normalized Latin fallback if IPA is unavailable.
        return devanagari_to_latin(text) if has_devanagari(text) else normalize_text(text, script="latin")
    return normalize_text(text)
