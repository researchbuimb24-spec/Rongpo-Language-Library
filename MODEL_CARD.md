# Model Card — `rongpo_translate` (v0.1.0)

## Model Details
- **Type:** Hybrid rule-based + dictionary-first MT system with Translation Memory and optional **NLLB-200-distilled-600M + LoRA** neural adapter (inactive until a verified checkpoint is supplied).
- **Target Language:** Rongpo (`rnp`, Glottocode `rong1264`; dialects `marchha`, `tolchha`). Separate dialect tags for sister Almora languages (`darma`, `byansi`, `chaudangsi`).
- **Source Languages:** Hindi (`hi`), English (`en`), and basic script/fallback handling for any language; reverse translation from Rongpo to Hindi/English.
- **Scripts:** Devanagari (primary), Latin transliteration (secondary), IPA (when documented).

## Intended Use
- Language documentation, community elicitation, educational glossaries, and human-in-the-loop assistive translation for Rongpo / Rang communities and linguists.
- **NOT intended for** unreviewed high-stakes translation (medical, legal, safety-critical, or official government documents).

## Limitations & Failure Modes
1. **No Verified Parallel Corpus Bundled:** In Phase 0 (`v0.1.0`), `0` lexicon entries and `0` parallel sentences are native-speaker verified. Every unpopulated word triggers `[unknown:...]` fallback, low confidence (`<= 0.05` when unmatched), and explicit warnings.
2. **No Standard Orthography:** Informal Devanagari and Latin spellings vary across villages and speakers.
3. **Rule Engine Scope:** Structural SVO→SOV and preposition→postposition rules do not yet generate unverified morphological suffixes (verb agreement, evidentials, honorifics).
4. **Neural Adapter Guardrail:** `scripts/finetune_nllb_lora.py` refuses to train on zero verified sentences or unlabeled synthetic data.

## Ethical Considerations
- Follows CARE Principles for Indigenous Data Governance.
- Never fabricates fluent-looking Rongpo text to mask low resource coverage.
- Always surfaces confidence scores, unknown tokens, and review warnings.
