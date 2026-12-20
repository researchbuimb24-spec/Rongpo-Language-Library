# Rongpo Machine Translation — Feasibility Report & Linguistic Assessment

> **Date:** 2026-12-20
> **Status:** Initial Research & Architecture Design
> **Target Language:** Rongpo (`rnp`, Glottocode: `rong1264`) and closely related West Himalayish Rang/Almora varieties

---

## 1. Critical Linguistic Distinction

Before designing any translation system, it is essential to clarify a widespread naming overlap in the user brief and literature:

| Language / Variety | ISO 639-3 | Glottocode | Region (Uttarakhand, India) | Relationship |
| :--- | :--- | :--- | :--- | :--- |
| **Rongpo** (*Raṅ Pɔ Bhāsa*, *Rangpo*) | `rnp` | `rong1264` | **Chamoli District** (Niti & Mana valleys, Joshimath tehsil) | Independent West Himalayish language. Two main dialects: **Marchha** (*Marcha*) and **Tolchha** (*Tolcha*). |
| **Darma** (*Darmiya*) | `drd` | `darm1243` | **Pithoragarh District** (Darma Valley, Dharchula) | Sister West Himalayish (Almora branch) language. |
| **Byansi** (*Byangsi*, *Byangkho*) | `bee` | `byan1241` | **Pithoragarh District** (Byans Valley, Dharchula, & Nepal border) | Sister West Himalayish (Almora branch) language. |
| **Chaudangsi** (*Bangba*) | `cdn` | `chau1256` | **Pithoragarh District** (Chaudans Valley, Dharchula) | Sister West Himalayish (Almora branch) language. |
| **Rangkas** (*Johari*, *Rangkhas*) | `rgk` | `rang1265` | **Pithoragarh District** (Johar Valley, Munsiyari) | Sister West Himalayish (Almora branch), **extinct**. |

**Shared identity terms:**
- **Rang** (*Ranglo*, *Rang boli*): Indigenous endonym used across these communities to refer to themselves and their speech varieties.
- **Shauka** / **Bhotia**: External (Indo-Aryan / administrative Scheduled Tribe) labels. Many community members distinguish between their specific valley language and the broader regional label.

**Engineering implication:** `rongpo_translate` **never silently conflates** Rongpo proper (`marchha`, `tolchha`) with Almora sister languages (`darma`, `byansi`, `chaudangsi`). It exposes `dialect` as an explicit parameter defaulting to `"marchha"`, keeps separate provenance metadata on every lexical entry, and marks any cross-referenced sister-language form with a warning and lower confidence.

---

## 2. Speaker Vitality & Written Resource Reality

- **Estimated speakers (Rongpo):** ~7,500 (mostly in Niti & Mana valleys of Chamoli; seasonal transhumance and out-migration have increased language shift toward Hindi and Garhwali).
- **Orthography:** **No standardized orthography.** Oral language; community members informally write using **Devanagari** or ad-hoc **Latin** transliterations.
- **Parallel bitext availability:** **Near-zero publicly available open-license parallel corpora** (0 sentences in OPUS/FLORES/NLLB-200/IndicTrans2/BPCC for `rnp`).
- **Pretrained neural MT coverage:** NLLB-200 does **not** include `rnp`, `drd`, `bee`, or `cdn`.

---

## 3. Survey of Existing Data Sources

All tracked sources are recorded in [SOURCES.csv](../SOURCES.csv).

### 3.1 Public-Domain / Open-Access Sources (Ingestible with attribution & license checks)
1. **Linguistic Survey of India (LSI), Vol. III, Part 1 (G. A. Grierson, 1909)** — Public domain via Internet Archive (`in.ernet.dli.2015.32103` and `in.ernet.dli.2015.107132`). Contains historical word lists and short specimens for Byangsi, Chaudangsi, Darmiya, Rangkas, and notes on Garhwal "Bhotia"/Marchha. *Caveat:* Grierson misclassified Rongpo as a Garhwal dialect of Tibetan; OCR requires careful manual correction.
2. **ELAR — Darma Documentation and Description Project (Christina Willis Oko)** — Open-access/registered archive for sister language Darma (`drd`). Valuable for comparative West Himalayish morphology, glossing conventions, and grammar design (must NOT be mixed silently into Rongpo proper).
3. **Glottolog & OLAC Metadata** — CC-BY metadata for bibliographic discovery and classification.
4. **CLDF / Zenodo / ASJP / WALS / PHOIBLE** — Open-access comparative wordlists and typological feature databases (check per-dataset license).
5. **Census of India (Language Tables)** — Government open data for speaker demographics and district distribution (no parallel text).

### 3.2 Copyrighted / Restricted Academic Sources (Metadata-only / Citation-only unless permissioned)
1. **Claus Peter Zoller (1983)**, *Die Sprache der Rang Pas von Garhwal (Raṅ Pɔ Bhāsa): Grammatik, Texte, Wörterbuch* (Otto Harrassowitz, Wiesbaden). The definitive modern grammar, texts, and dictionary of Rongpo proper. **Copyrighted** — do NOT scrape or redistribute without publisher/author permission.
2. **Suhnu Ram Sharma** (papers & grammar sketches on Byangsi, Rongpo, and West Himalayish verbal morphology). Copyright varies by publisher; cite and request permission before ingesting text.
3. **Christina Willis (2007)**, *A Descriptive Grammar of Darma* (UT Austin dissertation). Check institutional repository license before reuse.
4. **CIIL (Central Institute of Indian Languages)** documentation entries — metadata/summaries; full corpora require institutional permission/requests.

### 3.3 Community & Future Primary Sources
- Oral histories, folk songs, and everyday dialogues recorded with **explicit, informed community consent** (see [CONSENT_FORM_TEMPLATE.md](CONSENT_FORM_TEMPLATE.md) and [SPEECH_COLLECTION_WORKFLOW.md](SPEECH_COLLECTION_WORKFLOW.md)).
- Direct elicitation of the structured **Swadesh-200**, **1,000+ core lexicon**, and **200+ phrasebook** templates included in `lexicon/`.

---

## 4. Realistic Coverage & Quality Targets

Because this is an extremely low-resource, endangered language with zero off-the-shelf parallel corpora, **honest engineering targets** are critical:

| Phase | Verified Lexical Entries | Verified Parallel Sentences | Expected Lexical Coverage (General Domain) | Expected MT Quality |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 0 (This Repo — Scaffolding & Open Framework)** | 0 native-verified (1,000+ structured core concepts, Swadesh-200, 200+ phrases ready for elicitation) | 0 native-verified (evaluation harness ready for 100–300 sentence test set) | 0% verified (fallback transliteration + explicit warnings) | Not yet measurable — **do NOT claim BLEU/chrF++** |
| **Phase 1 (Initial Fieldwork / Permissioned Zoller + LSI Extraction)** | 1,000–2,000 | 300–500 | 35–50% core daily vocabulary | Usable for glossary & simple phrase lookup |
| **Phase 2 (Community Review + Active Elicitation)** | 3,000–5,000 | 1,500–3,000 | 60–75% everyday speech | Usable draft MT for simple SOV sentences (with review) |
| **Phase 3 (Fine-Tuned NLLB-200-distilled-600M + LoRA + TM)** | 5,000+ | 5,000+ (verified) + labeled synthetic | 75–85% conversational | Assistive MT; **still requires native review** for important use |

---

## 5. Recommended Architecture

A pure neural MT model **will hallucinate** fluent-looking gibberish when trained on near-zero data. Therefore `rongpo_translate` uses a strictly layered, **transparency-first** hybrid architecture:

1. **Orthography Normalization Layer** (`normalization.py`) — Canonicalizes Devanagari (primary), Latin transliteration (secondary), and IPA representations; strips inconsistent nukta/halant/vowel-length variants.
2. **Translation Memory (TM)** (`memory.py`) — Exact and fuzzy lookup over verified sentence pairs (only verified pairs return high confidence).
3. **Dictionary-First Lexicon + Morphology Layer** (`lexicon.py`) — Bilingual lookup (`rongpo <-> hi/en`) with suffix stripping / postposition awareness. Distinguishes `verified`, `unverified_seed`, `cross_ref_almora`, `loanword`, and `needs_elicitation`.
4. **Rule-Based Tibeto-Burman Grammar Engine** (`grammar.py`) — Encodes documented West Himalayish structural features (SOV reordering, ergative/dative/locative/genitive postpositions, honorifics, verb agreement slots). Flags every transformation rule applied.
5. **Optional Neural Layer** (`neural.py` + `scripts/finetune_nllb_lora.py`) — Wraps NLLB-200-distilled-600M + LoRA adapter. **Disabled gracefully when no verified checkpoint exists**, and never used silently to fabricate output.
6. **Honest Fallback Policy** — Unknown tokens are NEVER invented. They are explicitly marked (e.g. `[unknown: <token>]` or flagged transliteration), `confidence` is capped low, and `warnings` explain exactly why.

---

## 6. Ethical Principles

- **Indigenous Data Sovereignty:** Follow CARE Principles (Collective Benefit, Authority to Control, Responsibility, Ethics).
- **No Unauthorized Redistribution:** Copyrighted grammars and unconsented recordings are never committed or redistributed.
- **Credit & Consent:** Native speakers and community elders are credited as knowledge holders; consent is revocable.
- **Safety:** Every output for important medical, legal, educational, or cultural use must be reviewed by a native speaker.
