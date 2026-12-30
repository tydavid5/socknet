"""Stateless miner service logic, shared by the local neuron and the
serverless deployment.

The answer is deterministic from the challenge, and the salt is an
HMAC of the server secret over the hotkey, challenge id and a hash of
the full challenge. Commit and reveal can therefore land on different
instances with no stored state: reveal re-sends the challenge, the
miner recomputes the same answer and salt, and the validator verifies
the reveal against the earlier commitment exactly as before. The
secret never leaves the server, so nobody else can derive the salt
early or forge a matching reveal for a different answer.
"""
from __future__ import annotations

import hashlib
import hmac
import json

from .miner import STRATEGIES, detect
from .protocol import Challenge, commitment_for


def derive_salt(secret: str, hotkey: str, challenge: Challenge) -> str:
    challenge_hash = hashlib.sha256(challenge.to_json().encode()).hexdigest()
    payload = f"{hotkey}|{challenge.challenge_id}|{challenge_hash}"
    return hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()[:32]


def commit_payload(secret: str, hotkey: str, challenge: Challenge,
                   strategy: str = "full") -> dict:
    answer = detect(challenge, strategy=strategy)
    salt = derive_salt(secret, hotkey, challenge)
    return {"commitment": commitment_for(answer, salt, hotkey)}


def reveal_payload(secret: str, hotkey: str, challenge: Challenge,
                   strategy: str = "full") -> dict:
    answer = detect(challenge, strategy=strategy)
    salt = derive_salt(secret, hotkey, challenge)
    return {"clusters": answer.clusters, "salt": salt}


def challenge_from_reveal_body(raw: str) -> Challenge:
    """Reveal body must carry the challenge again, stateless miners
    hold nothing between commit and reveal."""
    data = json.loads(raw)
    if "challenge" not in data:
        raise ValueError("reveal body must include the challenge")
    return Challenge.from_json(json.dumps(data["challenge"]))
