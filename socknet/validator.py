"""Validator round logic, chain free so it can be tested locally.

One round: plant rings, collect commitments, collect reveals, verify
each reveal against its commitment, score, apply duplicate rules,
then turn scores into weights. The chain neuron wraps this and calls
set_weights once per tempo.
"""
from __future__ import annotations

from .generator import generate_challenge
from .protocol import Answer, verify_commitment
from .scoring import apply_duplicate_rules, score_answer, weights_from_scores


class Round:
    def __init__(self, seed: int, challenge_id: str = "round-1",
                 difficulty: str = "medium"):
        self.difficulty = difficulty
        self.challenge, self.truth = generate_challenge(
            seed, challenge_id, difficulty=difficulty)
        self.commitments: dict = {}
        self.commit_order: dict = {}
        self.reveals: dict = {}

    def commit(self, miner: str, commitment: str) -> bool:
        if miner in self.commitments:
            return False
        self.commit_order[miner] = len(self.commitments)
        self.commitments[miner] = commitment
        return True

    def reveal(self, miner: str, answer: Answer, salt: str) -> bool:
        self.reveals[miner] = (answer, salt)
        return miner in self.commitments and verify_commitment(
            answer, salt, miner, self.commitments[miner])

    def settle(self) -> dict:
        scored = []
        detail = {}
        for miner, (answer, salt) in self.reveals.items():
            valid = miner in self.commitments and verify_commitment(
                answer, salt, miner, self.commitments[miner])
            result = score_answer(answer, self.truth) if valid else {
                "score": 0.0, "true_positives": 0, "false_positives": 0,
                "false_negatives": 0, "precision": 0.0, "recall": 0.0}
            detail[miner] = {**result, "commitment_valid": valid}
            scored.append({
                "miner": miner, "answer": answer, "score": result["score"],
                "commit_order": self.commit_order.get(miner, 10 ** 9),
            })
        adjusted = apply_duplicate_rules(scored)
        final = {a["miner"]: a["score"] for a in adjusted}
        for a in adjusted:
            detail[a["miner"]]["duplicate_factor"] = a["duplicate_factor"]
            detail[a["miner"]]["final_score"] = round(a["score"], 4)
        return {"scores": final, "weights": weights_from_scores(final), "detail": detail}
