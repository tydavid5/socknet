"""Socknet wire protocol.

A validator sends one challenge per round. Miners first return a hash
commitment, then reveal the answer with a salt. A reveal that does not
match the earlier commitment scores zero, so copying another miner
after seeing their answer cannot work.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field


@dataclass
class Node:
    """One wallet or social account in a challenge graph."""

    node_id: str
    kind: str  # "wallet" or "social"
    funder: str = ""  # wallet: funding source id. social: signup source id.
    first_seen: int = 0  # bucketed timestamp, minutes since challenge start
    amounts: list = field(default_factory=list)  # wallet transfer sizes, rounded
    counterparties: list = field(default_factory=list)  # wallet peers or followees
    text_shingles: list = field(default_factory=list)  # social post fingerprints
    post_times: list = field(default_factory=list)  # social post minute buckets
    linked_wallet: str = ""  # social account that publicly posted a wallet


@dataclass
class Challenge:
    challenge_id: str
    nodes: list  # list[Node]
    commit_deadline_s: int = 30
    reveal_deadline_s: int = 30

    def to_json(self) -> str:
        return json.dumps(asdict(self), sort_keys=True)

    @classmethod
    def from_json(cls, raw: str) -> "Challenge":
        data = json.loads(raw)
        data["nodes"] = [Node(**n) for n in data["nodes"]]
        return cls(**data)


@dataclass
class Answer:
    """Miner answer: clusters of node ids claimed to be one ring each."""

    clusters: list  # list[list[str]]

    def flagged(self) -> set:
        out = set()
        for cluster in self.clusters:
            if len(cluster) >= 3:
                out.update(cluster)
        return out

    def canonical(self) -> str:
        norm = sorted(sorted(c) for c in self.clusters if len(c) >= 3)
        return json.dumps(norm, sort_keys=True)


def commitment_for(answer: Answer, salt: str, miner_hotkey: str) -> str:
    payload = f"{miner_hotkey}|{salt}|{answer.canonical()}"
    return hashlib.sha256(payload.encode()).hexdigest()


def verify_commitment(answer: Answer, salt: str, miner_hotkey: str, commitment: str) -> bool:
    return commitment_for(answer, salt, miner_hotkey) == commitment
