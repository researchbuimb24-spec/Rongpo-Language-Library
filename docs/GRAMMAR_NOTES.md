# Rongpo Grammar Notes (Typological & Structural Overview)

> **Important:** These notes summarize high-level **typological features** documented for Rongpo (`rnp`, e.g., Zoller 1983) and sister West Himalayish languages (Darma, Byansi, Chaudangsi). **Exact morphs/suffixes** must be populated and confirmed by native speakers or permissioned primary grammars before being marked `verified` in `lexicon/grammar_rules.json`.

---

## 1. Word Order (Syntax)
- **Strict SOV** (Subject–Object–Verb) basic clause order.
- **Head-final** tendencies:
  - Postpositions rather than prepositions (`house in` rather than `in house`).
  - Genitive/possessor precedes the possessed noun (`my house`).
  - Question markers/particles and finite verbs typically occupy clause-final position.
  - Negation attaches closely to the verb complex (varies between prefixal and suffixal patterns across West Himalayish).

## 2. Case Marking & Postpositions
West Himalayish languages exhibit a rich system of nominal postpositions/clitics:
- **Absolutive / Nominative:** Typically unmarked for intransitive subjects and direct objects.
- **Ergative / Instrumental:** Marks agentive subjects of transitive verbs (often conditioned by tense/aspect — split ergativity is common).
- **Dative / Recipient:** Marks recipients, experiencers, and animate objects.
- **Genitive:** Marks possession.
- **Locative / Allative / Ablative:** Encode static location, motion toward, and motion from (mountain/valley spatial deixis — *uphill*, *downhill*, *across* — is culturally prominent in Himalayan languages).

## 3. Verbal Morphology & Agreement
- West Himalayish languages are well known for **pronominalization / verb agreement** (person and number indexing on the verb, especially 1st/2nd person vs. 3rd person distinctions).
- **Tense–Aspect–Mood (TAM):** Distinguishes past/perfective, non-past/imperfective, imperative, and evidential/mirative nuances in several related varieties.
- **Honorifics & Politeness:** Influenced by both Tibeto-Burman conventions and long-term contact with Garhwali/Kumauni/Hindi; polite 2nd-person forms should be tagged separately in the lexicon and phrasebook.

## 4. Classifiers & Numerals
- Unlike eastern Tibeto-Burman languages with elaborate numeral classifier systems, West Himalayish languages have relatively limited classifier usage; numerals often modify nouns directly with optional measure words (for herd animals, loads, vessels, land).
- Traditional counting systems and Indo-Aryan loan numerals coexist in everyday speech.

## 5. Contact & Loanwords
Due to centuries of trans-Himalayan trade and modern schooling:
- **Tibetan loanwords** appear in religious, pastoral, and trade vocabulary.
- **Garhwali / Kumauni / Hindi loanwords** appear increasingly in modern, administrative, and younger-speaker vocabulary.
- In `lexicon/`, loanwords should be tagged `status="loanword"` with `origin="hindi" | "garhwali" | "tibetan" | "english"`.

## 6. How `grammar.py` Uses These Notes
`rongpo_translate.grammar` implements **structural, non-fabricating transformations**:
1. **SVO → SOV reordering** for English inputs (`[Subject] [Verb] [Object]` → `[Subject] [Object] [Verb]`).
2. **Preposition → Postposition inversion** for English inputs (`in house` → `house in`).
3. **Rule-table lookup** from `lexicon/grammar_rules.json` for case markers, honorifics, and tense slots.
4. Any rule whose Rongpo surface affix is still `null` / `unverified` leaves an explicit gloss marker (e.g., `<LOC>`, `<ERG>`, `<PST>`) or preserves the stem with a warning — **never fabricating a fake affix**.
