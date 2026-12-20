"""Public functional API (sync, batch, and async) for ``rongpo_translate``."""

from __future__ import annotations

import asyncio
from collections.abc import Sequence

from rongpo_translate.language_id import supported_languages as _supported_languages
from rongpo_translate.pipeline import RongpoTranslator
from rongpo_translate.types import LanguageInfo, TranslationResult

_DEFAULT_TRANSLATOR: RongpoTranslator | None = None


def get_default_translator() -> RongpoTranslator:
    """Return a lazily initialized singleton :class:`RongpoTranslator`."""
    global _DEFAULT_TRANSLATOR
    if _DEFAULT_TRANSLATOR is None:
        _DEFAULT_TRANSLATOR = RongpoTranslator()
    return _DEFAULT_TRANSLATOR


def translate(
    text: str,
    source: str = "auto",
    target: str = "rongpo",
    script: str = "devanagari",
    dialect: str = "marchha",
) -> TranslationResult:
    """Translate ``text`` to or from Rongpo.

    Args:
        text: Input string in any language (source) or Rongpo (when translating out).
        source: Source language code or ``"auto"``.
        target: Target language code (default ``"rongpo"``).
        script: Output script (``"devanagari"``, ``"latin"``, or ``"ipa"``).
        dialect: Target/source dialect (``"marchha"``, ``"tolchha"``, or sister
            languages ``"darma"``, ``"byansi"``, ``"chaudangsi"``).

    Returns:
        :class:`TranslationResult` containing translated text, calibrated
        confidence (0–1), alternatives, and transparency warnings.
    """
    return get_default_translator().translate(
        text,
        source=source,
        target=target,
        script=script,
        dialect=dialect,
    )


def translate_batch(
    texts: Sequence[str],
    source: str = "auto",
    target: str = "rongpo",
    script: str = "devanagari",
    dialect: str = "marchha",
) -> list[TranslationResult]:
    """Translate a sequence of strings synchronously."""
    translator = get_default_translator()
    return [
        translator.translate(
            item,
            source=source,
            target=target,
            script=script,
            dialect=dialect,
        )
        for item in texts
    ]


async def translate_async(
    text: str,
    source: str = "auto",
    target: str = "rongpo",
    script: str = "devanagari",
    dialect: str = "marchha",
) -> TranslationResult:
    """Asynchronous wrapper around :func:`translate`."""
    return await asyncio.to_thread(
        translate,
        text,
        source,
        target,
        script,
        dialect,
    )


async def translate_batch_async(
    texts: Sequence[str],
    source: str = "auto",
    target: str = "rongpo",
    script: str = "devanagari",
    dialect: str = "marchha",
) -> list[TranslationResult]:
    """Translate a sequence of strings concurrently using asyncio threads."""
    return await asyncio.gather(
        *(
            translate_async(
                item,
                source=source,
                target=target,
                script=script,
                dialect=dialect,
            )
            for item in texts
        )
    )


def detect_language(text: str) -> str:
    """Detect the language of ``text`` using lexical knowledge and script heuristics."""
    return get_default_translator().detect_language(text)


def supported_languages() -> list[LanguageInfo]:
    """Return metadata describing all supported languages and dialects."""
    return _supported_languages()
