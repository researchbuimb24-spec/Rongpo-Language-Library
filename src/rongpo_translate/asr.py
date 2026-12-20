"""Whisper-based ASR fine-tuning stub for future Rongpo speech transcription.

Requires optional dependencies (``torch``, ``transformers``, ``datasets``) and
at least 5–10 hours of consented, verified audio (see
``docs/SPEECH_COLLECTION_WORKFLOW.md`` and ``docs/CONSENT_FORM_TEMPLATE.md``).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class WhisperFineTuneConfig:
    """Configuration for future Whisper LoRA/full fine-tuning on Rongpo audio."""

    base_model: str = "openai/whisper-small"
    manifest_jsonl: str = "data/audio_manifest.jsonl"
    output_dir: str = "models/whisper-rongpo"
    dialect: str = "marchha"
    sample_rate: int = 16000
    learning_rate: float = 1e-5
    num_train_epochs: int = 5
    batch_size: int = 8


class WhisperASRStub:
    """Safe stub for Rongpo ASR transcription and training readiness checks."""

    def __init__(self, config: WhisperFineTuneConfig | None = None) -> None:
        self.config = config or WhisperFineTuneConfig()

    def check_readiness(self) -> dict[str, object]:
        """Inspect whether consented audio manifest and checkpoint are present."""
        manifest_exists = Path(self.config.manifest_jsonl).exists()
        model_exists = Path(self.config.output_dir).exists()
        return {
            "base_model": self.config.base_model,
            "manifest_exists": manifest_exists,
            "checkpoint_exists": model_exists,
            "ready_for_inference": model_exists,
            "notes": (
                "No verified Rongpo speech checkpoint is bundled yet. "
                "Follow docs/SPEECH_COLLECTION_WORKFLOW.md to collect consented audio."
            ),
        }

    def transcribe(self, audio_path: str | Path) -> str:
        """Placeholder transcription method raising a clear RuntimeError until trained."""
        if not Path(self.config.output_dir).exists():
            raise RuntimeError(
                f"No Rongpo Whisper checkpoint found at {self.config.output_dir!r}. "
                "Collect consented speech data and fine-tune before transcribing."
            )
        raise NotImplementedError(
            "Hook up transformers.pipeline('automatic-speech-recognition') once checkpoint is trained."
        )
