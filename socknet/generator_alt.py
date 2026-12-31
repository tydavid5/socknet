"""Second planted ring style, used only to test detector overfit.

The main generator gives rings shared funders, a small counterparty
pool and a shared text template. A detector tuned only to that style
could look strong while failing on a differently built ring. This
generator builds rings the other way round:

- Wallet rings are chain funded, so members share no funder. They
  touch a wider counterparty pool, move similar amounts, and appear
  inside a wider time window.
- Social rings have unique signup sources, weaker text overlap, a
  wider follow pool, and looser post timing.
- Popular funders, popular counterparties and trending shingles are
  opaque ids like everything else. Nothing in an id marks them as
  popular. Only their frequency in the round gives them away.

Same shape as the main generator: 100 nodes, 4 rings, 24 members.
"""
from __future__ import annotations

import random

from .protocol import Challenge, Node


def _oid(rng: random.Random, prefix: str) -> str:
    return f"{prefix}-{rng.getrandbits(48):012x}"


def generate_alt_challenge(seed: int, challenge_id: str = "alt-1",
                           ring_size: int = 6, innocents: int = 76):
    rng = random.Random(f"socknet-alt-{seed}")
    popular_funders = [_oid(rng, "f") for _ in range(3)]
    popular_peers = [_oid(rng, "p") for _ in range(3)]
    trending = [_oid(rng, "t") for _ in range(6)]
    nodes: list[Node] = []
    truth: list[set] = []
    decoys: list[Node] = []

    for _ in range(2):  # wallet rings, chain funded
        base_time = rng.randrange(0, 3500)
        peers = [_oid(rng, "p") for _ in range(16)]
        bases = [rng.choice([0.25, 0.5, 1.0, 2.0, 5.0]) for _ in range(3)]
        members = set()
        prev_funder = _oid(rng, "f")
        for i in range(ring_size):
            nid = _oid(rng, "n")
            members.add(nid)
            cps = rng.sample(peers, 3)
            if rng.random() < 0.3:
                cps = cps + [rng.choice(popular_peers)]
            nodes.append(Node(
                node_id=nid, kind="wallet",
                funder=(rng.choice(popular_funders)
                        if rng.random() < 0.2 else prev_funder),
                first_seen=base_time + i * rng.randrange(100, 320),
                amounts=[round(max(0.001, rng.choice(bases)
                                   * rng.gauss(1.0, 0.12)), 3)
                         for _ in range(rng.randrange(3, 8))],
                counterparties=cps,
            ))
            prev_funder = _oid(rng, "f")
        truth.append(members)
        for _ in range(3):  # decoys share amounts and a popular peer
            decoys.append(Node(
                node_id=_oid(rng, "n"), kind="wallet",
                funder=rng.choice(popular_funders),
                first_seen=rng.randrange(0, 6000),
                amounts=[round(rng.choice(bases) * rng.gauss(1.0, 0.12), 3)
                         for _ in range(5)],
                counterparties=[rng.choice(popular_peers)]
                + [_oid(rng, "p") for _ in range(3)],
            ))

    for _ in range(2):  # social rings, unique signup, weak text
        base_time = rng.randrange(0, 3500)
        template = [_oid(rng, "t") for _ in range(10)]
        followees = [_oid(rng, "p") for _ in range(16)]
        members = set()
        for i in range(ring_size):
            nid = _oid(rng, "n")
            members.add(nid)
            shingles = [s for s in template if rng.random() < 0.38]
            shingles += [_oid(rng, "t") for _ in range(rng.randrange(0, 5))]
            nodes.append(Node(
                node_id=nid, kind="social",
                funder=_oid(rng, "f"),
                first_seen=base_time + rng.randrange(0, 1500),
                counterparties=rng.sample(followees, 3),
                text_shingles=shingles,
                post_times=[base_time + 240 * k + rng.randrange(0, 100)
                            for k in range(4)],
            ))
        truth.append(members)
        trend_time = rng.randrange(0, 5000)
        for _ in range(4):  # trending decoys, same text and busy time
            decoys.append(Node(
                node_id=_oid(rng, "n"), kind="social",
                funder=_oid(rng, "f"),
                first_seen=rng.randrange(0, 6000),
                counterparties=[_oid(rng, "p") for _ in range(3)],
                text_shingles=rng.sample(trending, 5),
                post_times=[trend_time + 240 * k + rng.randrange(0, 10)
                            for k in range(4)],
            ))

    decoys = decoys[:max(0, innocents)]
    nodes.extend(decoys)
    for i in range(innocents - len(decoys)):
        kind = "wallet" if i % 2 == 0 else "social"
        nodes.append(Node(
            node_id=_oid(rng, "n"), kind=kind,
            funder=(rng.choice(popular_funders) if rng.random() < 0.5
                    else _oid(rng, "f")),
            first_seen=rng.randrange(0, 6000),
            amounts=([round(rng.choice([0.5, 1.0, 2.0])
                             * rng.gauss(1.0, 0.15), 3)
                      if rng.random() < 0.4
                      else round(rng.uniform(0.01, 9.0), 3)
                      for _ in range(5)] if kind == "wallet" else []),
            counterparties=([rng.choice(popular_peers)]
                            if rng.random() < 0.3 else [])
            + [_oid(rng, "p") for _ in range(3)],
            text_shingles=([rng.choice(trending)]
                           + [_oid(rng, "t") for _ in range(4)]
                           if kind == "social" else []),
            post_times=([rng.randrange(0, 6000) for _ in range(4)]
                        if kind == "social" else []),
        ))

    rng.shuffle(nodes)
    return Challenge(challenge_id=challenge_id, nodes=nodes), truth
