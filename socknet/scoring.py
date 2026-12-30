"""Precision weighted scoring.

Flagging an innocent costs three times what missing a ring member
costs. Flagging everyone therefore scores zero, not full marks.
Exact duplicate answers after the first committer score zero, and
near duplicates are cut to a tenth, so answer copying earns nothing
even if it somehow beats the commitment check.
"""
from __future__ import annotations

from .protocol import Answer

FALSE_POSITIVE_PENALTY = 3.0
NEAR_DUPLICATE_JACCARD = 0.95
NEAR_DUPLICATE_FACTOR = 0.1


def score_answer(answer: Answer, truth_rings: list) -> dict:
    truth = set().union(*truth_rings) if truth_rings else set()
    flagged = answer.flagged()
    tp = len(flagged & truth)
    fp = len(flagged - truth)
    fn = len(truth - flagged)
    denom = tp + fn
    raw = (tp - FALSE_POSITIVE_PENALTY * fp) / denom if denom else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / denom if denom else 0.0
    return {
        "score": max(0.0, min(1.0, raw)),
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
    }


def apply_duplicate_rules(scored: list) -> list:
    """scored: list of dicts with miner, answer, score, commit_order.
    Earlier commitment wins. Returns new list with adjusted scores."""
    ordered = sorted(scored, key=lambda s: s["commit_order"])
    seen: list = []
    out = []
    for entry in ordered:
        flagged = entry["answer"].flagged()
        factor = 1.0
        for prev in seen:
            if flagged == prev:
                factor = 0.0
                break
            union = flagged | prev
            if union and len(flagged & prev) / len(union) >= NEAR_DUPLICATE_JACCARD:
                factor = min(factor, NEAR_DUPLICATE_FACTOR)
        seen.append(flagged)
        adjusted = dict(entry)
        adjusted["score"] = entry["score"] * factor
        adjusted["duplicate_factor"] = factor
        out.append(adjusted)
    return out


def weights_from_scores(scores: dict) -> dict:
    """Normalise miner scores into validator weights summing to 1.
    All zero scores give all zero weights, never a free payout."""
    total = sum(max(0.0, s) for s in scores.values())
    if total <= 0:
        return {m: 0.0 for m in scores}
    return {m: max(0.0, s) / total for m, s in scores.items()}
