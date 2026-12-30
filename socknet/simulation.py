"""End to end local simulation, no chain needed.

Three miners enter one planted round:
- honest: runs the reference detector and commits before reveal.
- copycat: waits, copies the honest answer, reveals with no matching
  earlier commitment.
- flagger: flags every node as one giant ring.

Run: python3 -m socknet.simulation
Writes proof.json next to the working directory for the proof page.
"""
from __future__ import annotations

import json
import secrets

from .miner import detect
from .protocol import Answer, commitment_for
from .validator import Round


def run_simulation(seed: int = 42, difficulty: str = "hard") -> dict:
    rnd = Round(seed=seed, challenge_id=f"sim-{seed}", difficulty=difficulty)
    challenge = rnd.challenge

    honest_answer = detect(challenge)
    honest_salt = secrets.token_hex(8)
    rnd.commit("honest", commitment_for(honest_answer, honest_salt, "honest"))

    flagger_answer = Answer(clusters=[[n.node_id for n in challenge.nodes]])
    flagger_salt = secrets.token_hex(8)
    rnd.commit("flagger", commitment_for(flagger_answer, flagger_salt, "flagger"))

    # Copycat commits to a guess, then tries to reveal the honest answer.
    guess = Answer(clusters=[])
    rnd.commit("copycat", commitment_for(guess, "guess-salt", "copycat"))

    rnd.reveal("honest", honest_answer, honest_salt)
    rnd.reveal("flagger", flagger_answer, flagger_salt)
    rnd.reveal("copycat", honest_answer, "guess-salt")

    result = rnd.settle()
    proof = {
        "challenge_id": challenge.challenge_id,
        "seed": seed,
        "difficulty": difficulty,
        "nodes": len(challenge.nodes),
        "planted_ring_members": sum(len(r) for r in rnd.truth),
        "planted_rings": len(rnd.truth),
        "detail": result["detail"],
        "weights": {k: round(v, 4) for k, v in result["weights"].items()},
    }
    return proof


def main() -> None:
    proof = run_simulation()
    print(f"Socknet simulation {proof['challenge_id']}: "
          f"{proof['nodes']} nodes, {proof['planted_rings']} planted rings, "
          f"{proof['planted_ring_members']} ring members")
    for miner in ("honest", "copycat", "flagger"):
        d = proof["detail"][miner]
        print(f"{miner:8s} score={d['final_score']:.4f} weight={proof['weights'][miner]:.4f} "
              f"tp={d['true_positives']} fp={d['false_positives']} fn={d['false_negatives']} "
              f"precision={d['precision']} recall={d['recall']} "
              f"commitment_valid={d['commitment_valid']}")
    with open("proof.json", "w") as fh:
        json.dump(proof, fh, indent=2)
    print("Wrote proof.json")


if __name__ == "__main__":
    main()
