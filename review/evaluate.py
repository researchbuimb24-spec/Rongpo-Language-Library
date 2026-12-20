"""Honest evaluation metrics: chrF++, corpus BLEU, lexical coverage, and human ratings.

Zero external dependencies required so metrics can always be reproduced cleanly.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence


def _ngrams(tokens: Sequence[str], n: int) -> Counter[tuple[str, ...]]:
    if len(tokens) < n:
        return Counter()
    return Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))


def compute_bleu(
    hypotheses: Sequence[str],
    references: Sequence[str],
    *,
    max_n: int = 4,
) -> float:
    """Compute smoothed corpus BLEU score in ``[0, 100]``."""
    if len(hypotheses) != len(references):
        raise ValueError("hypotheses and references must have the same length.")
    if not hypotheses:
        return 0.0

    hyp_len = 0
    ref_len = 0
    precisions: list[float] = []

    for n in range(1, max_n + 1):
        match_count = 0
        total_count = 0
        for hyp, ref in zip(hypotheses, references):
            h_toks = hyp.split()
            r_toks = ref.split()
            if n == 1:
                hyp_len += len(h_toks)
                ref_len += len(r_toks)
            h_ng = _ngrams(h_toks, n)
            r_ng = _ngrams(r_toks, n)
            total_count += sum(h_ng.values())
            for gram, count in h_ng.items():
                match_count += min(count, r_ng.get(gram, 0))
        # Add-1 smoothing for small test sets (100-300 sentences).
        precisions.append((match_count + 1.0) / (total_count + 1.0))

    if hyp_len == 0:
        return 0.0
    bp = 1.0 if hyp_len > ref_len else math.exp(1.0 - (ref_len / max(1, hyp_len)))
    geo_mean = math.exp(sum(math.log(p) for p in precisions) / max_n)
    return round(100.0 * bp * geo_mean, 2)


def compute_chrf_pp(
    hypotheses: Sequence[str],
    references: Sequence[str],
    *,
    char_order: int = 6,
    word_order: int = 2,
    beta: float = 2.0,
) -> float:
    """Compute corpus chrF++ score in ``[0, 100]`` (preferred for low-resource MT)."""
    if len(hypotheses) != len(references):
        raise ValueError("hypotheses and references must have the same length.")
    if not hypotheses:
        return 0.0

    total_p = 0.0
    total_r = 0.0
    orders = 0

    for n in range(1, char_order + 1):
        m = h_tot = r_tot = 0
        for hyp, ref in zip(hypotheses, references):
            h_chars = list(hyp.replace(" ", ""))
            r_chars = list(ref.replace(" ", ""))
            h_ng = _ngrams(h_chars, n)
            r_ng = _ngrams(r_chars, n)
            h_tot += sum(h_ng.values())
            r_tot += sum(r_ng.values())
            for gram, count in h_ng.items():
                m += min(count, r_ng.get(gram, 0))
        if h_tot > 0 and r_tot > 0:
            total_p += m / h_tot
            total_r += m / r_tot
            orders += 1

    for n in range(1, word_order + 1):
        m = h_tot = r_tot = 0
        for hyp, ref in zip(hypotheses, references):
            h_ng = _ngrams(hyp.split(), n)
            r_ng = _ngrams(ref.split(), n)
            h_tot += sum(h_ng.values())
            r_tot += sum(r_ng.values())
            for gram, count in h_ng.items():
                m += min(count, r_ng.get(gram, 0))
        if h_tot > 0 and r_tot > 0:
            total_p += m / h_tot
            total_r += m / r_tot
            orders += 1

    if orders == 0:
        return 0.0
    avg_p = total_p / orders
    avg_r = total_r / orders
    if avg_p + avg_r == 0.0:
        return 0.0
    beta_sq = beta * beta
    f_score = (1.0 + beta_sq) * (avg_p * avg_r) / (beta_sq * avg_p + avg_r)
    return round(100.0 * f_score, 2)


def evaluate_predictions(
    hypotheses: Sequence[str],
    references: Sequence[str],
    *,
    lexical_coverages: Sequence[float] | None = None,
    adequacy_scores: Sequence[float] | None = None,
    fluency_scores: Sequence[float] | None = None,
) -> dict[str, float | int | None]:
    """Aggregate automatic and optional human evaluation metrics honestly."""
    if len(hypotheses) != len(references):
        raise ValueError("hypotheses and references must have the same length.")
    return {
        "num_sentences": len(hypotheses),
        "chrf_pp": compute_chrf_pp(hypotheses, references) if hypotheses else None,
        "bleu": compute_bleu(hypotheses, references) if hypotheses else None,
        "mean_lexical_coverage_pct": (
            round(100.0 * sum(lexical_coverages) / len(lexical_coverages), 2)
            if lexical_coverages
            else None
        ),
        "mean_human_adequacy_1_5": (
            round(sum(adequacy_scores) / len(adequacy_scores), 2)
            if adequacy_scores
            else None
        ),
        "mean_human_fluency_1_5": (
            round(sum(fluency_scores) / len(fluency_scores), 2)
            if fluency_scores
            else None
        ),
    }
