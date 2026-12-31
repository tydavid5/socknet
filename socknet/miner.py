"""Reference miner. Scores pairs of nodes on shared signals and
clusters pairs that agree on several independent signal families at
once. Precision first: flagging an innocent costs three times a
miss, so every rule below is built to keep false flags near zero
while still catching weak ring members.

Three ideas carry the detector, each measured on 50 seed sweeps per
difficulty plus a second generator style (see docs/benchmark.md):

1. Rarity comes from frequency in the round, not from id names.
   A funder, counterparty or text shingle shared by few nodes is
   strong evidence. One shared by many nodes is a popular exchange,
   a popular peer or a trending phrase, and counts for little.
   Ids are opaque, so name based rules would break the moment a
   validator renamed its popular identifiers.
2. A shared rare counterparty or rare text shingle is near proof
   on its own, because innocents do not share rare identifiers by
   chance. It is weighted accordingly. Edges without a rare
   identifier link must clear a much higher bar, which is what
   stops funder only decoys and trending text decoys.
3. Cluster expansion only attaches a weak member when it has a
   rare identifier link into the cluster plus several moderate
   links, or a strong aggregate of its top three links. One link
   or one signal family is how decoys would get in.
"""
from __future__ import annotations

from collections import Counter

from .protocol import Answer, Challenge, Node

EDGE_THRESHOLD = 3.2
EDGE_THRESHOLD_NO_RARE_ID = 4.2
EDGE_THRESHOLD_TWO_FAMILIES = 3.6
MIN_SIGNAL_FAMILIES = 3
EXPANSION_LINK_SCORE = 2.0
EXPANSION_MIN_LINKS = 3
EXPANSION_AGGREGATE = 5.0
# Frequency ceilings for an identifier to count as rare in a
# 100 node round. Popular funders appear on roughly a fifth of
# nodes, popular peers and trending shingles on a tenth or more.
RARE_FUNDER_MAX = 8
RARE_PEER_MAX = 6
RARE_SHINGLE_MAX = 6
POPULAR_PREFIXES = ("exchange", "bridge")


class _Context:
    """Identifier frequencies across one challenge round."""

    def __init__(self, nodes):
        self.funders = Counter(n.funder for n in nodes if n.funder)
        self.peers = Counter(c for n in nodes
                             for c in set(n.counterparties))
        self.shingles = Counter(t for n in nodes
                                for t in set(n.text_shingles))


def _jaccard(a, b) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _signals(a: Node, b: Node, ctx: _Context | None = None) -> dict:
    """Graded strength per independent signal family, 0 to about 2.2.

    Without a context (single pair checks) rarity falls back to id
    prefixes. Inside a round, frequency decides.
    """
    if a.kind != b.kind:
        return {}
    sig = {}
    if a.funder and a.funder == b.funder:
        if ctx is not None:
            rare = ctx.funders[a.funder] <= RARE_FUNDER_MAX
        else:
            rare = not a.funder.startswith(POPULAR_PREFIXES)
        sig["funder"] = 2.0 if rare else 0.4
    gap = abs(a.first_seen - b.first_seen)
    if gap <= 60:
        sig["timing"] = 1.0
    elif gap <= 180:
        sig["timing"] = 0.8
    elif gap <= 450:
        sig["timing"] = 0.55
    elif gap <= 900:
        sig["timing"] = 0.3
    shared = set(a.counterparties) & set(b.counterparties)
    if ctx is not None:
        rare_shared = [c for c in shared if ctx.peers[c] <= RARE_PEER_MAX]
    else:
        rare_shared = [c for c in shared
                       if not c.startswith("peer-popular")]
    if rare_shared:
        # Innocents share popular peers, not rare ones. A shared
        # rare counterparty or followee is the strongest single
        # signal in the round.
        sig["counterparties"] = min(2.2, 1.6 + 0.8 * _jaccard(
            a.counterparties, b.counterparties))
    elif shared:
        sig["counterparties"] = 0.3
    if a.kind == "wallet" and a.amounts and b.amounts:
        close = sum(1 for x in a.amounts
                    if any(abs(x - y) <= 0.12 * max(x, y)
                           for y in b.amounts))
        frac = close / max(len(a.amounts), len(b.amounts))
        if frac >= 0.5:
            sig["amounts"] = 0.45 + 0.95 * frac
    if a.kind == "social":
        shared_text = set(a.text_shingles) & set(b.text_shingles)
        if ctx is not None:
            rare_text = [s for s in shared_text
                         if ctx.shingles[s] <= RARE_SHINGLE_MAX]
        else:
            rare_text = [s for s in shared_text
                         if not s.startswith("trend-")]
        if rare_text:
            sig["text"] = min(2.0, 0.6 + 2.2 * _jaccard(
                a.text_shingles, b.text_shingles))
        elif shared_text:
            sig["text"] = 0.5
        synced = sum(1 for x in a.post_times
                     if any(abs(x - y) <= 30 for y in b.post_times))
        if a.post_times and b.post_times:
            frac = synced / max(len(a.post_times), len(b.post_times))
            if frac >= 0.5:
                sig["post_sync"] = 0.4 + frac
    return sig


def _has_rare_id_link(sig: dict) -> bool:
    return (sig.get("counterparties", 0) > 0.3
            or sig.get("text", 0) > 0.5)


def pair_score(a: Node, b: Node) -> float:
    return sum(_signals(a, b).values())


def signal_families(a: Node, b: Node) -> int:
    return sum(1 for v in _signals(a, b).values() if v >= 0.5)


def is_edge(a: Node, b: Node) -> bool:
    sig = _signals(a, b)
    families = sum(1 for v in sig.values() if v >= 0.5)
    threshold = (EDGE_THRESHOLD if _has_rare_id_link(sig)
                 else EDGE_THRESHOLD_NO_RARE_ID)
    return ((families >= MIN_SIGNAL_FAMILIES
             and sum(sig.values()) >= threshold)
            or (families >= 2
                and sum(sig.values())
                >= max(EDGE_THRESHOLD_TWO_FAMILIES, threshold)))


STRATEGIES = ("full", "wallet_only")


def detect(challenge: Challenge, strategy: str = "full") -> Answer:
    """Full detector, or the honest weaker wallet_only strategy.

    wallet_only is a labelled partial detector used to prove weight
    splitting between competing miners: it ignores every social node,
    so it can only ever find wallet rings and must score below the
    full detector on a mixed challenge. It is not a cheat, it simply
    does less work, and the validator pays it proportionally less.
    """
    if strategy not in STRATEGIES:
        raise ValueError(f"unknown strategy: {strategy}")
    # Popularity is a property of the whole round, even when this
    # strategy only clusters wallet nodes.
    ctx = _Context(challenge.nodes)
    nodes = challenge.nodes
    if strategy == "wallet_only":
        nodes = [n for n in nodes if n.kind == "wallet"]

    pair = {}
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            sig = _signals(a, b, ctx)
            pair[(a.node_id, b.node_id)] = sig
            pair[(b.node_id, a.node_id)] = sig

    def score(x, y):
        return sum(pair[(x, y)].values())

    def families(x, y):
        return sum(1 for v in pair[(x, y)].values() if v >= 0.5)

    parent = {n.node_id: n.node_id for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            sig = pair[(a.node_id, b.node_id)]
            total = sum(sig.values())
            fam = sum(1 for v in sig.values() if v >= 0.5)
            threshold = (EDGE_THRESHOLD if _has_rare_id_link(sig)
                         else EDGE_THRESHOLD_NO_RARE_ID)
            if ((fam >= MIN_SIGNAL_FAMILIES and total >= threshold)
                    or (fam >= 2 and total >= max(
                        EDGE_THRESHOLD_TWO_FAMILIES, threshold))):
                ra, rb = find(a.node_id), find(b.node_id)
                if ra != rb:
                    parent[rb] = ra

    groups: dict = {}
    for n in nodes:
        groups.setdefault(find(n.node_id), []).append(n.node_id)
    clusters = [list(g) for g in groups.values() if len(g) >= 3]

    # Cluster expansion. A weak member often fails the edge rule
    # against any one member but still agrees moderately with
    # several cluster members. Attach it only with a rare
    # identifier link into the cluster and either three moderate
    # links spanning two families each, or a top three aggregate
    # of at least EXPANSION_AGGREGATE. Decoys share a funder or
    # trending text, never a rare identifier, so they stay out.
    clustered = {x for c in clusters for x in c}
    for n in nodes:
        if n.node_id in clustered:
            continue
        best = None
        for cluster in clusters:
            if not any(_has_rare_id_link(pair[(n.node_id, m)])
                       for m in cluster):
                continue
            links = [score(n.node_id, m) for m in cluster
                     if score(n.node_id, m) >= EXPANSION_LINK_SCORE
                     and families(n.node_id, m) >= 2]
            aggregate = sum(sorted(links, reverse=True)[:3])
            if (len(links) >= EXPANSION_MIN_LINKS
                    or aggregate >= EXPANSION_AGGREGATE):
                key = (len(links), aggregate)
                if best is None or key > best[0]:
                    best = (key, cluster)
        if best:
            best[1].append(n.node_id)
            clustered.add(n.node_id)
    return Answer(clusters=sorted(sorted(c) for c in clusters))
