# Speech Corpus Collection & ASR Workflow (Future Transcription)

This document defines the standardized workflow for recording, archiving, and preparing Rongpo speech data for future **Whisper-based ASR** fine-tuning (`rongpo_translate.asr`).

## 1. Recording Standards
- **Format:** Uncompressed **WAV (PCM 16-bit or 24-bit), mono, 48 kHz** for archival master; downsample to **16 kHz mono** for Whisper fine-tuning.
- **Environment:** Quiet room or sheltered outdoor spot away from wind and river noise; pop filter if available.
- **Naming convention:**
  `{lang_code}_{dialect}_{speaker_id}_{YYYYMMDD}_{session}_{item}.wav`
  Example: `rnp_marchha_SPK001_20270115_swadesh_001.wav`
- **Consent:** Every session **must** link to a signed or orally recorded consent entry (see [CONSENT_FORM_TEMPLATE.md](CONSENT_FORM_TEMPLATE.md)).

## 2. Prioritized Recording Types
1. **Isolated Lexicon (Swadesh-200 + Core 1,000):** Each word spoken slowly twice, followed by Hindi/English gloss.
2. **Elicited Sentences (200+ Phrasebook + Test Set 100–300):** Natural speed, then clear slow speed.
3. **Natural Speech / Narratives:** Folk tales, pastoral stories, greetings, oral histories (segment into 5–15 second utterances for ASR).

## 3. Metadata Manifest (`audio_manifest.jsonl`)
Each row contains:
```json
{
  "audio_path": "raw_audio/rnp_marchha_SPK001_20270115_swadesh_001.wav",
  "duration_sec": 3.42,
  "dialect": "marchha",
  "speaker_id": "SPK001",
  "transcript_devanagari": null,
  "transcript_latin": null,
  "ipa": null,
  "translation_hi": "पानी",
  "translation_en": "water",
  "consent_id": "CNS-2027-001",
  "license": "community-permissioned",
  "verified": false
}
```

## 4. ASR Fine-Tuning Stub
See `src/rongpo_translate/asr.py` for the `WhisperASRStub` interface and training configuration dataclass designed to plug directly into Hugging Face `transformers` (`openai/whisper-small` / `openai/whisper-medium`) once at least **5–10 hours** of transcribed, consented audio are collected.
