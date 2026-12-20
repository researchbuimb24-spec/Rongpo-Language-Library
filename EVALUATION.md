# Evaluation Report — `rongpo_translate` (Honest Status)

> **Status: Baseline Framework Ready — Awaiting Native-Speaker-Reviewed Test Set**

## Current Measured Results (v0.1.0)
| Metric | Current Value | Notes |
| :--- | :--- | :--- |
| Native-verified lexicon entries | **0 / 1,136** | Templates populated with EN/HI prompts; Rongpo slots awaiting elicitation |
| Native-verified parallel test sentences | **0** | Target initial test set: **100–300 native-speaker-reviewed sentences** |
| chrF++ | **Not yet measured** | Requires native-speaker reference set (`review/evaluate.py`) |
| BLEU (smoothed corpus) | **Not yet measured** | Requires native-speaker reference set (`review/evaluate.py`) |
| Lexical coverage % (verified) | **0.0%** | Honestly reported by `rongpo-translate stats` and `TranslationResult.coverage` |
| Human adequacy / fluency (1–5) | **Not yet measured** | Sheet exported via `review/export_review.py` |

## Why No Accuracy Number Is Claimed Yet
Claiming BLEU or chrF++ on synthetic, self-generated, or unverified data would be misleading and harmful for an endangered language community. As soon as native-speaker-verified test data (100–300 sentences) is imported via `review/import_corrections.py`, run:

```python
from review.evaluate import evaluate_predictions
report = evaluate_predictions(hypotheses, references, lexical_coverages=coverages)
```

and record the measured scores, test set size, dialect breakdown (`marchha` vs `tolchha`), and evaluator notes here.

## Continuous Review Loop
1. Export draft translations: `review/export_review.py`
2. Collect native-speaker corrections and adequacy/fluency ratings (1–5)
3. Import verified rows: `review/import_corrections.py`
4. Re-split without leakage: `data_pipeline/split.py`
5. Re-evaluate honestly (`chrF++`, `BLEU`, lexical coverage, human adequacy/fluency) and optionally fine-tune NLLB-200 + LoRA (`scripts/finetune_nllb_lora.py`).
