# Dataset Card — `rongpo_translate` Lexicon & Corpus Templates

## Summary
This repository contains **structured elicitation templates** and an **ethical data pipeline** for Rongpo (`rnp`) and closely related West Himalayish languages. All external sources are cataloged in [SOURCES.csv](SOURCES.csv).

## Included Files (`lexicon/`)
| File | Count | Content | Verification Status |
| :--- | :--- | :--- | :--- |
| `swadesh_200.csv` | 200 | Standard Swadesh-200 concept list (EN/HI + blank Rongpo slots) | `needs_elicitation` (0 verified) |
| `core_lexicon.csv` | 1,136 | Core vocabulary across Swadesh, numbers, kinship, body, colors, greetings, verbs, Himalayan nature, pastoralism, food, home, time, adjectives | `needs_elicitation` (0 verified) |
| `phrases.csv` | 200 | Everyday greetings, travel, trade, pastoral, health, and documentation elicitation phrases | `needs_elicitation` (0 verified) |
| `phonology.json` | 1 schema | Typological phoneme inventory & script mapping | Pending fieldwork verification |
| `verbs_conjugation.json` | 20 verbs | Verbal agreement & TAM elicitation template | Pending fieldwork verification |
| `grammar_rules.json` | 1 ruleset | Structural SOV/postposition rules & case labels | Surface morphs pending elicitation |

## Data Ethics, Consent & Indigenous Data Sovereignty
- **Informed Consent:** All community recordings, wordlists, and narratives MUST follow [docs/CONSENT_FORM_TEMPLATE.md](docs/CONSENT_FORM_TEMPLATE.md) and carry a valid `consent_id`.
- **Credit:** Native speakers and community elders are credited as knowledge holders (or anonymized via speaker ID if preferred).
- **Revocability:** Contributors can update restrictions or withdraw their contributions at any time.
- **Copyright Respect:** Copyrighted academic grammars (e.g., Zoller 1983) are cataloged as `citation_only_no_scraping` in `SOURCES.csv` and are **not** copied or redistributed here.
- **Zero Fabrication:** No AI-generated or guessed Rongpo words are placed in `lexicon/` or marked `verified`.

## Splitting & Leakage Prevention
`data_pipeline/split.py` performs deterministic hash-based splitting grouped by normalized source text so identical or punctuation-variant sentences never leak between `train`, `dev`, and `test`.
