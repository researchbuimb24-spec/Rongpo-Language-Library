"""Hybrid translation pipeline orchestrating TM -> Lexicon+Grammar -> Neural -> Fallback."""

from __future__ import annotations

from pathlib import Path

from rongpo_translate.grammar import RongpoGrammarEngine
from rongpo_translate.language_id import canonicalize_language, detect_language
from rongpo_translate.lexicon import DEFAULT_LEXICON_DIR, RongpoLexicon
from rongpo_translate.memory import TranslationMemory
from rongpo_translate.neural import NLLBLoRAAdapter
from rongpo_translate.normalization import (
    is_punctuation,
    normalize_text,
    render_in_script,
    tokenize,
)
from rongpo_translate.types import (
    ALL_SUPPORTED_DIALECTS,
    SISTER_ALMORA_LANGUAGES,
    SUPPORTED_SCRIPTS,
    TranslationResult,
)

ENDANGERED_LANG_WARNING = (
    "Rongpo (rnp) is an endangered, under-documented language with no standard orthography. "
    "Have a native speaker review outputs before important use."
)


class RongpoTranslator:
    """Dictionary-first, rule-based, transparency-preserving translator for Rongpo."""

    def __init__(
        self,
        *,
        lexicon: RongpoLexicon | None = None,
        memory: TranslationMemory | None = None,
        grammar: RongpoGrammarEngine | None = None,
        neural: NLLBLoRAAdapter | None = None,
        lexicon_dir: str | Path | None = None,
        mark_unknown: bool = True,
    ) -> None:
        base_dir = Path(lexicon_dir) if lexicon_dir else DEFAULT_LEXICON_DIR
        self.lexicon = lexicon or RongpoLexicon(base_dir)
        self.memory = memory or TranslationMemory()
        if memory is None:
            self.memory.load_phrases_csv(base_dir / "phrases.csv")
        self.grammar = grammar or RongpoGrammarEngine(base_dir / "grammar_rules.json")
        self.neural = neural or NLLBLoRAAdapter()
        self.mark_unknown = mark_unknown

    def detect_language(self, text: str) -> str:
        """Detect source language using lexical knowledge + script heuristics."""
        return detect_language(text, known_rongpo_terms=self.lexicon.known_rongpo_keys())

    def translate(
        self,
        text: str,
        source: str = "auto",
        target: str = "rongpo",
        script: str = "devanagari",
        dialect: str = "marchha",
    ) -> TranslationResult:
        """Translate ``text`` between any language and Rongpo (or vice versa)."""
        norm_text = normalize_text(text)
        target_script = script.strip().lower()
        if target_script not in SUPPORTED_SCRIPTS:
            raise ValueError(f"Unsupported script '{script}'. Choose from {SUPPORTED_SCRIPTS}.")

        dialect_l = dialect.strip().lower()
        if dialect_l not in ALL_SUPPORTED_DIALECTS:
            raise ValueError(f"Unsupported dialect '{dialect}'. Choose from {ALL_SUPPORTED_DIALECTS}.")

        src_lang = canonicalize_language(source)
        tgt_lang = canonicalize_language(target)
        if src_lang == "auto":
            src_lang = self.detect_language(norm_text)

        if not norm_text:
            return TranslationResult(
                text="",
                source_lang=src_lang,
                target_lang=tgt_lang,
                script=target_script,
                confidence=0.0,
                alternatives=[],
                warnings=["Empty input text."],
                dialect=dialect_l,
                engine="none",
            )

        warnings: list[str] = []
        alternatives: list[str] = []

        if dialect_l in SISTER_ALMORA_LANGUAGES:
            warnings.append(
                f"Dialect '{dialect_l}' is a closely related Almora sister language of Rongpo (rnp), "
                "kept distinct to avoid conflating separate varieties."
            )

        if src_lang == tgt_lang:
            rendered = render_in_script(norm_text, target_script)
            return TranslationResult(
                text=rendered,
                source_lang=src_lang,
                target_lang=tgt_lang,
                script=target_script,
                confidence=1.0,
                alternatives=[],
                warnings=[],
                dialect=dialect_l,
                engine="identity",
                coverage=1.0,
                verified_ratio=1.0,
            )

        # 1. Translation Memory (exact / fuzzy)
        tm_entry, tm_score = self.memory.lookup(
            norm_text,
            source_lang=src_lang,
            target_lang=tgt_lang,
            dialect=dialect_l,
        )
        if tm_entry is not None:
            is_verified = tm_entry.status == "verified"
            rendered = render_in_script(tm_entry.target_text, target_script)
            if not is_verified:
                warnings.append(
                    f"Translation Memory match has status '{tm_entry.status}' (not yet native-speaker verified)."
                )
            if tm_score < 1.0:
                warnings.append(f"Fuzzy Translation Memory match (similarity={tm_score:.2f}).")
            warnings.append(ENDANGERED_LANG_WARNING)
            confidence = tm_score * (0.95 if is_verified else 0.55)
            return TranslationResult(
                text=rendered,
                source_lang=src_lang,
                target_lang=tgt_lang,
                script=target_script,
                confidence=round(min(1.0, max(0.0, confidence)), 4),
                alternatives=alternatives,
                warnings=warnings,
                dialect=dialect_l,
                engine="translation_memory_exact" if tm_score == 1.0 else "translation_memory_fuzzy",
                coverage=1.0 if tm_score == 1.0 else tm_score,
                verified_ratio=1.0 if is_verified else 0.0,
                metadata={"source_id": tm_entry.source_id, "tm_status": tm_entry.status},
            )

        # 2. Dictionary-first + Rule-based Grammar Layer
        raw_tokens = tokenize(norm_text)
        applied_rules: list[str] = []
        if tgt_lang in {"rongpo", *SISTER_ALMORA_LANGUAGES}:
            reordered = self.grammar.apply_source_to_rongpo(raw_tokens, source_lang=src_lang)
            tokens = reordered.tokens
            applied_rules.extend(reordered.applied_rules)
            warnings.extend(reordered.notes)
        else:
            tokens = raw_tokens

        out_tokens: list[str] = []
        unknown_tokens: list[str] = []
        content_count = 0
        matched_count = 0
        verified_count = 0
        cross_ref_count = 0

        for tok in tokens:
            if is_punctuation(tok) or tok.isdigit():
                out_tokens.append(tok)
                continue
            content_count += 1
            entry = self.lexicon.lookup(
                tok,
                source_lang=src_lang,
                target_lang=tgt_lang,
                dialect=dialect_l,
            )
            if entry is not None:
                if tgt_lang in {"rongpo", *SISTER_ALMORA_LANGUAGES}:
                    if entry.has_rongpo_form:
                        matched_count += 1
                        if entry.is_verified:
                            verified_count += 1
                        if entry.dialect != dialect_l:
                            cross_ref_count += 1
                        form = entry.form_for_script(target_script)
                        out_tokens.append(form)
                        continue
                else:
                    gloss = entry.hindi if tgt_lang == "hi" else entry.english
                    if gloss:
                        matched_count += 1
                        if entry.is_verified:
                            verified_count += 1
                        out_tokens.append(gloss)
                        continue

            # Unknown or unpopulated entry -> NEVER fabricate!
            unknown_tokens.append(tok)
            fallback = render_in_script(tok, target_script)
            if self.mark_unknown:
                out_tokens.append(f"[unknown:{fallback}]")
            else:
                out_tokens.append(fallback)

        coverage = (matched_count / content_count) if content_count else 0.0
        verified_ratio = (verified_count / content_count) if content_count else 0.0

        # 3. Optional Neural Layer (only if explicitly configured AND verified checkpoint exists)
        if coverage < 0.5 and self.neural.is_available:
            try:
                neural_out = self.neural.translate(
                    norm_text, source_lang=src_lang, target_lang=tgt_lang
                )
                alternatives.append(" ".join(out_tokens))
                warnings.append(
                    "Generated by optional LoRA neural adapter due to low lexicon coverage; verify accuracy."
                )
                warnings.append(ENDANGERED_LANG_WARNING)
                return TranslationResult(
                    text=render_in_script(neural_out, target_script),
                    source_lang=src_lang,
                    target_lang=tgt_lang,
                    script=target_script,
                    confidence=0.35,
                    alternatives=alternatives,
                    warnings=warnings,
                    dialect=dialect_l,
                    engine="neural_nllb_lora",
                    coverage=coverage,
                    verified_ratio=verified_ratio,
                    unknown_tokens=unknown_tokens,
                    applied_rules=applied_rules,
                )
            except Exception as exc:
                warnings.append(f"Neural adapter unavailable ({exc}); fell back to dictionary+rules.")

        # Assemble spacing cleanly around punctuation
        assembled = _join_tokens(out_tokens)

        if unknown_tokens:
            warnings.append(
                f"Unknown or unverified-missing words ({len(unknown_tokens)}/{content_count}): "
                f"{', '.join(unknown_tokens[:10])}. Marked as unknown with transliteration fallback."
            )
        if matched_count > 0 and verified_count < matched_count:
            warnings.append(
                "One or more matched lexicon entries are not yet marked 'verified' by a native speaker."
            )
        if cross_ref_count > 0:
            warnings.append(
                f"Used {cross_ref_count} cross-dialect/sister-language fallback entry(s); verify for '{dialect_l}'."
            )
        if applied_rules:
            warnings.append(
                "Applied structural grammar rules without fabricating unverified affixes: "
                + ", ".join(applied_rules)
            )
        warnings.append(ENDANGERED_LANG_WARNING)

        # Conservative, honest confidence calibration.
        # Unverified lexicon matches cap below 0.5; unknown words drop further.
        if content_count == 0:
            confidence = 0.0
        elif matched_count == 0:
            confidence = 0.05
        else:
            base = 0.5 * coverage + 0.45 * verified_ratio
            confidence = min(0.92, max(0.05, base))
            if unknown_tokens:
                confidence = min(confidence, 0.45)

        return TranslationResult(
            text=assembled,
            source_lang=src_lang,
            target_lang=tgt_lang,
            script=target_script,
            confidence=round(confidence, 4),
            alternatives=alternatives,
            warnings=warnings,
            dialect=dialect_l,
            engine="dictionary+rules",
            coverage=round(coverage, 4),
            verified_ratio=round(verified_ratio, 4),
            unknown_tokens=unknown_tokens,
            applied_rules=applied_rules,
        )


def _join_tokens(tokens: list[str]) -> str:
    if not tokens:
        return ""
    out: list[str] = [tokens[0]]
    for tok in tokens[1:]:
        if tok in {".", ",", "!", "?", ";", ":", "।", "॥", ")", "]"}:
            out[-1] = out[-1] + tok
        elif out[-1] in {"(", "["}:
            out[-1] = out[-1] + tok
        else:
            out.append(tok)
    return " ".join(out)
