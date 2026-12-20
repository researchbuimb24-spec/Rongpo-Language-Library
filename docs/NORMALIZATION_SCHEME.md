# Rongpo Orthography & Normalization Scheme

Rongpo (`rnp`) has **no standardized orthography**. Existing materials mix inconsistent Devanagari spellings, scholarly Latin diacritics (e.g., Zoller 1983), and informal Roman typing. This document defines the canonical normalization scheme used by `rongpo_translate`.

---

## 1. Script Hierarchy

1. **Primary script (`devanagari`):** Recommended for community readability in Uttarakhand (where Hindi/Garhwali use Devanagari) and compatibility with Indian keyboards.
2. **Secondary script (`latin`):** Clean, reversible transliteration for linguists, software APIs, and users without Devanagari input.
3. **Phonetic representation (`ipa`):** Included in `lexicon/` where phonetically documented; never guessed for unverified entries.

---

## 2. Canonicalization Rules

### 2.1 Unicode & Whitespace
- Apply **Unicode NFC** normalization to all input and lexicon strings.
- Collapse repeated ASCII/Unicode spaces and normalize ZWJ/ZWNJ inconsistently placed in Devanagari.
- Normalize punctuation variants (`|` / `।` -> Devanagari danda `।` in Devanagari mode; `.` in Latin mode).

### 2.2 Devanagari Normalization (`script="devanagari"`)
- Normalize visually identical nukta sequences (e.g. decompose -> canonical precomposed/standard form via NFC).
- Normalize Chandrabindu (`ँ`) vs. Anusvara (`ं`) consistently for lexical lookup while preserving original surface form in notes.
- Preserve **virama/halant** (`्`) for word-final consonants common in Tibeto-Burman syllables (unlike Hindi schwa-deletion assumptions).
- Map informal Latin digraphs (`kh`, `gh`, `ch`, `jh`, `th`, `dh`, `ph`, `bh`, `sh`, `ng`, `ny`) deterministically when transliterating fallback tokens.

### 2.3 Latin Transliteration Normalization (`script="latin"`)
- Canonical lowercase for lookup; preserve sentence-initial capitalization on output only if desired.
- Standardize scholarly diacritics to lossless canonical ASCII/IAST pairs during fuzzy matching:
  - `ā / aa` → `ā` (display) / `a` (folded lookup key)
  - `ī / ii` → `ī` / `i`
  - `ū / uu` → `ū` / `u`
  - `ṅ / ng` → `ṅ` / `ng`
  - `ɔ / o` → `o` (folded lookup key; note Zoller uses `ɔ` in *Raṅ Pɔ Bhāsa*)
  - `ṭ, ḍ, ṇ, ṣ, ś` → retroflex/palatal contrasts preserved in display, folded only for fuzzy lookup fallback.

---

## 3. Dialect Tagging Convention

| Dialect Code | Variety | Region | Status |
| :--- | :--- | :--- | :--- |
| `marchha` | Marchha (Marcha) Rongpo (`rnp`) | Mana & Niti valleys, Chamoli | Primary default |
| `tolchha` | Tolchha (Tolcha) Rongpo (`rnp`) | Niti Valley, Chamoli | Secondary dialect (mostly phonetic differences) |
| `darma` | Darma / Darmiya (`drd`) | Darma Valley, Pithoragarh | **Sister language** (cross-reference only; triggers warning) |
| `byansi` | Byansi / Byangsi (`bee`) | Byans Valley, Pithoragarh | **Sister language** (cross-reference only; triggers warning) |
| `chaudangsi` | Chaudangsi / Bangba (`cdn`) | Chaudans Valley, Pithoragarh | **Sister language** (cross-reference only; triggers warning) |

---

## 4. Transliteration Fallback Policy

When a source word is **not found** in the verified lexicon or TM:
1. Never invent a fake Rongpo translation.
2. Wrap or flag the unknown token in `unknown_tokens` and emit a warning.
3. For Devanagari output from English, transliterate deterministically via `latin_to_devanagari()` and mark as fallback; for Hindi input in Devanagari, keep the Hindi token as transliteration fallback and flag it explicitly as `[?word]` or preserve surface text with warning (configurable via `mark_unknown=True`).
