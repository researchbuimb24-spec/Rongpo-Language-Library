"""Optional NLLB-200 distilled + LoRA neural translation layer.

By default this adapter is **inactive** unless the user supplies a verified
fine-tuned LoRA checkpoint path. It will never fabricate Rongpo text from an
untrained base model.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class NeuralConfig:
    """Configuration for an optional fine-tuned NLLB-200 + LoRA model."""

    base_model: str = "facebook/nllb-200-distilled-600M"
    adapter_path: str | None = None
    max_new_tokens: int = 128
    device: str = "cpu"


class NLLBLoRAAdapter:
    """Safe wrapper around a fine-tuned NLLB-200-distilled-600M + LoRA adapter."""

    def __init__(self, config: NeuralConfig | None = None) -> None:
        self.config = config or NeuralConfig()
        self._model = None
        self._tokenizer = None

    @property
    def is_available(self) -> bool:
        """Return True only when a local LoRA adapter directory exists."""
        if not self.config.adapter_path:
            return False
        return Path(self.config.adapter_path).exists()

    def load(self) -> None:
        """Lazily load base model + PEFT LoRA adapter when explicitly invoked."""
        if not self.is_available:
            raise RuntimeError(
                "No fine-tuned Rongpo LoRA adapter configured/found. "
                "Train one via scripts/finetune_nllb_lora.py on verified parallel data."
            )
        try:
            from peft import PeftModel  # type: ignore[import-not-found]
            from transformers import AutoModelForSeq2SeqLM, AutoTokenizer  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "Neural translation requires optional dependencies: "
                "pip install 'rongpo-translate[neural]'"
            ) from exc

        self._tokenizer = AutoTokenizer.from_pretrained(self.config.base_model)
        base = AutoModelForSeq2SeqLM.from_pretrained(self.config.base_model)
        self._model = PeftModel.from_pretrained(base, self.config.adapter_path)
        self._model.to(self.config.device)
        self._model.eval()

    def translate(self, text: str, *, source_lang: str, target_lang: str) -> str:
        """Run inference only when a verified LoRA checkpoint is loaded."""
        if self._model is None or self._tokenizer is None:
            self.load()
        assert self._model is not None and self._tokenizer is not None
        # Language tag prefixing follows scripts/finetune_nllb_lora.py convention.
        prompt = f"<src:{source_lang}> <tgt:{target_lang}> {text}"
        inputs = self._tokenizer(prompt, return_tensors="pt").to(self.config.device)
        outputs = self._model.generate(**inputs, max_new_tokens=self.config.max_new_tokens)
        return str(self._tokenizer.decode(outputs[0], skip_special_tokens=True)).strip()
