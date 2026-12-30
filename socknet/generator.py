"""Planted ring generator. This is the validator ground truth.

Each round mixes planted wallet rings, planted social rings, decoy
innocents, and ordinary innocent controls. Decoys share one or two
strong signals with a ring or with each other, so a miner that
convicts on a single signal family will flag innocents and lose
score. Ring members are messy on purpose: varied funders, jittered
timing, noisy amounts, partial counterparty overlap, paraphrased
text, staggered posts, and some members with weak signals who are
genuinely hard to catch.

Node, funder, peer and shingle ids are opaque random hex. Nothing in
an id says whether a node is a ring member, a decoy, or innocent.

Difficulty levels, parameters in DIFFICULTY below:
- easy: one funder per ring, tight timing, near identical amounts
  and text. A good miner should score near perfect.
- medium: two funders, wider timing, noisy amounts, paraphrased
  text, one weak member per ring, decoys present.
- hard: three funders including popular exchanges shared with
  innocents, wide timing, heavy amount noise, partial overlap,
  two weak members per ring, quiet social members, strong decoys.
  A good miner should miss some members and score below 1.0 while
  keeping precision high.
"""
from __future__ import annotations

import random

from .protocol import Challenge, Node

POPULAR_FUNDERS = ["exchange-a", "exchange-b", "bridge-c"]
POPULAR_PEERS = ["peer-popular-a", "peer-popular-b", "peer-popular-c"]
TRENDING_SHINGLES = [f"trend-{i}" for i in range(6)]

DIFFICULTY = {
    "easy": dict(
        funders_per_ring=1, popular_funder_share=0.0,
        wallet_time_spread=25, social_time_spread=40,
        amount_noise=0.02, counterparty_pool=4, counterparty_pick=3,
        follow_pool=5, follow_pick=4,
        text_keep=0.85, unique_shingles=1, post_jitter=6,
        weak_members=0, quiet_members=0, decoys_per_ring=1,
    ),
    "medium": dict(
        funders_per_ring=2, popular_funder_share=0.25,
        wallet_time_spread=240, social_time_spread=600,
        amount_noise=0.09, counterparty_pool=7, counterparty_pick=3,
        follow_pool=8, follow_pick=3,
        text_keep=0.62, unique_shingles=3, post_jitter=30,
        weak_members=1, quiet_members=1, decoys_per_ring=2,
    ),
    "hard": dict(
        funders_per_ring=3, popular_funder_share=0.3,
        wallet_time_spread=450, social_time_spread=1200,
        amount_noise=0.13, counterparty_pool=8, counterparty_pick=3,
        follow_pool=9, follow_pick=3,
        text_keep=0.55, unique_shingles=4, post_jitter=55,
        weak_members=2, quiet_members=2, decoys_per_ring=3,
    ),
}


def _oid(rng: random.Random, prefix: str) -> str:
    return f"{prefix}-{rng.getrandbits(48):012x}"


def _wallet_amounts(rng, bases, noise, weak):
    count = rng.randrange(3, 8)
    if weak and rng.random() < 0.7:
        return [round(rng.uniform(0.01, 9.0), 3) for _ in range(count)]
    return [round(max(0.001, rng.choice(bases) * rng.gauss(1.0, noise)), 3)
            for _ in range(count)]


def generate_challenge(seed: int, challenge_id: str = "round-1",
                       wallet_rings: int = 2, social_rings: int = 2,
                       ring_size: int = 6, innocents: int = 76,
                       difficulty: str = "medium"):
    if difficulty not in DIFFICULTY:
        raise ValueError(f"unknown difficulty {difficulty!r}")
    p = DIFFICULTY[difficulty]
    rng = random.Random(f"socknet-{difficulty}-{seed}")
    nodes: list[Node] = []
    truth: list[set] = []
    decoy_budget = []

    for _ in range(wallet_rings):
        ring_funders = [_oid(rng, "f") for _ in range(p["funders_per_ring"])]
        base_time = rng.randrange(0, 4000)
        peers = [_oid(rng, "p") for _ in range(p["counterparty_pool"])]
        bases = [rng.choice([0.25, 0.5, 1.0, 2.0, 5.0]) for _ in range(3)]
        weak_idx = set(rng.sample(range(ring_size),
                                   min(p["weak_members"], ring_size)))
        members = set()
        for i in range(ring_size):
            weak = i in weak_idx
            if rng.random() < p["popular_funder_share"]:
                funder = rng.choice(POPULAR_FUNDERS)
            elif weak and rng.random() < 0.5:
                funder = _oid(rng, "f")
            else:
                funder = rng.choice(ring_funders)
            spread = p["wallet_time_spread"] * (3 if weak else 1)
            cps = rng.sample(peers, min(p["counterparty_pick"], len(peers)))
            if rng.random() < 0.35:
                cps = cps + [rng.choice(POPULAR_PEERS)]
            if weak and rng.random() < 0.5:
                cps = [_oid(rng, "p") for _ in range(3)]
            nid = _oid(rng, "n")
            members.add(nid)
            nodes.append(Node(
                node_id=nid, kind="wallet", funder=funder,
                first_seen=max(0, base_time + rng.randrange(0, spread)),
                amounts=_wallet_amounts(rng, bases, p["amount_noise"], weak),
                counterparties=cps,
            ))
        truth.append(members)
        # Decoys: innocents funded by a ring funder, nothing else shared.
        for _ in range(p["decoys_per_ring"]):
            decoy_budget.append(Node(
                node_id=_oid(rng, "n"), kind="wallet",
                funder=rng.choice(ring_funders),
                first_seen=rng.randrange(0, 6000),
                amounts=[round(rng.uniform(0.01, 9.0), 3) for _ in range(5)],
                counterparties=[_oid(rng, "p") for _ in range(3)],
            ))

    for _ in range(social_rings):
        signup_sources = [_oid(rng, "f") for _ in range(p["funders_per_ring"])]
        template = [_oid(rng, "t") for _ in range(8)]
        base_time = rng.randrange(0, 4000)
        followees = [_oid(rng, "p") for _ in range(p["follow_pool"])]
        weak_idx = set(rng.sample(range(ring_size),
                                   min(p["weak_members"], ring_size)))
        quiet_idx = set(rng.sample(range(ring_size),
                                    min(p["quiet_members"], ring_size)))
        members = set()
        for i in range(ring_size):
            weak = i in weak_idx
            keep = p["text_keep"] * (0.5 if weak else 1.0)
            shingles = [s for s in template if rng.random() < keep]
            shingles += [_oid(rng, "t")
                         for _ in range(rng.randrange(0, p["unique_shingles"] + 1))]
            spread = p["social_time_spread"] * (2 if weak else 1)
            posts = 2 if i in quiet_idx else 4
            jitter = p["post_jitter"] * (2 if weak else 1)
            nid = _oid(rng, "n")
            members.add(nid)
            nodes.append(Node(
                node_id=nid, kind="social",
                funder=(rng.choice(POPULAR_FUNDERS)
                        if rng.random() < p["popular_funder_share"] * 0.5
                        else rng.choice(signup_sources)),
                first_seen=max(0, base_time + rng.randrange(0, spread)),
                counterparties=rng.sample(
                    followees, min(p["follow_pick"], len(followees))),
                text_shingles=shingles,
                post_times=[base_time + 180 * k + rng.randrange(0, jitter)
                            for k in range(posts)],
            ))
        truth.append(members)
        # Decoys: innocents posting the same trending text at the same
        # busy time. Text and timing agree, follow graph does not.
        trend_time = rng.randrange(0, 5000)
        for _ in range(p["decoys_per_ring"] + 1):
            decoy_budget.append(Node(
                node_id=_oid(rng, "n"), kind="social",
                funder=_oid(rng, "f"),
                first_seen=rng.randrange(0, 6000),
                counterparties=[_oid(rng, "p") for _ in range(3)],
                text_shingles=rng.sample(TRENDING_SHINGLES, 5),
                post_times=[trend_time + 180 * k + rng.randrange(0, 8)
                            for k in range(4)],
            ))

    decoys = decoy_budget[:max(0, innocents)]
    nodes.extend(decoys)
    for i in range(innocents - len(decoys)):
        kind = "wallet" if i % 2 == 0 else "social"
        busy = rng.random() < 0.3
        nodes.append(Node(
            node_id=_oid(rng, "n"), kind=kind,
            funder=(rng.choice(POPULAR_FUNDERS) if rng.random() < 0.5
                    else _oid(rng, "f")),
            first_seen=rng.randrange(0, 6000),
            amounts=([round(rng.choice([0.5, 1.0, 2.0]) * rng.gauss(1.0, 0.15), 3)
                      if rng.random() < 0.4 else round(rng.uniform(0.01, 9.0), 3)
                      for _ in range(5)] if kind == "wallet" else []),
            counterparties=([rng.choice(POPULAR_PEERS)] if rng.random() < 0.3 else [])
            + [_oid(rng, "p") for _ in range(3)],
            text_shingles=([rng.choice(TRENDING_SHINGLES)]
                           + [_oid(rng, "t") for _ in range(4)]
                           if kind == "social" else []),
            post_times=([rng.randrange(0, 6000) // 180 * 180 + rng.randrange(0, 20)
                         for _ in range(4)] if kind == "social" and busy
                        else [rng.randrange(0, 6000) for _ in range(4)]
                        if kind == "social" else []),
        ))

    rng.shuffle(nodes)
    return Challenge(challenge_id=challenge_id, nodes=nodes), truth
