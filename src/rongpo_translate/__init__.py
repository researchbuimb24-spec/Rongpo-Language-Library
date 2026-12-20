"""rongpo_translate — transparent, dictionary-first MT for Rongpo (rnp)."""

from rongpo_translate.api import (
    detect_language,
    get_default_translator,
    supported_languages,
    translate,
    translate_async,
    translate_batch,
    translate_batch_async,
)
from rongpo_translate.lexicon import RongpoLexicon
from rongpo_translate.memory import TranslationMemory
from rongpo_translate.pipeline import RongpoTranslator
from rongpo_translate.types import (
    ALL_SUPPORTED_DIALECTS,
    RONGPO_PROPER_DIALECTS,
    SISTER_ALMORA_LANGUAGES,
    SUPPORTED_SCRIPTS,
    LanguageInfo,
    LexiconEntry,
    TranslationMemoryEntry,
    TranslationResult,
)

__version__ = "0.1.0"

__all__ = [
    "translate",
    "translate_batch",
    "translate_async",
    "translate_batch_async",
    "detect_language",
    "supported_languages",
    "get_default_translator",
    "TranslationResult",
    "LanguageInfo",
    "LexiconEntry",
    "TranslationMemoryEntry",
    "RongpoTranslator",
    "RongpoLexicon",
    "TranslationMemory",
    "ALL_SUPPORTED_DIALECTS",
    "RONGPO_PROPER_DIALECTS",
    "SISTER_ALMORA_LANGUAGES",
    "SUPPORTED_SCRIPTS",
    "__version__",
]
