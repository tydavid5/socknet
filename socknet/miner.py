"""Reference miner. Scores pairs of nodes on shared signals and
clusters pairs that agree on several independent signal families at
once. Precision first: an edge needs at least three signal families
and a graded score over the threshold, so decoys that share only a
funder, or only trending text and timing, never form a cluster.
Weak ring members with fewer agreeing signals are missed on purpose.
Missing one costs less than flagging an innocent.
"""
from __future__ import annotations

from .protocol import Answer, Challenge, Node

EDGE_THRESHOLD = 3.0
MIN_SIGNAL_FAMILIES = 3
POPULAR_PREFIXES = ("exchange", "bridge")


def _jaccard(a, b) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _signals(a: Node, b: Node) -> dict:
    """Graded strength per independent signal family, 0 to about 2."""
    if a.kind != b.kind:
        return {}
    sig = {}
    if a.funder and a.funder == b.funder:
        sig["funder"] = 0.4 if a.funder.startswith(POPULAR_PREFIXES) else 2.0
    gap = abs(a.first_seen - b.first_seen)
    if gap <= 60:
        sig["timing"] = 1.0
    elif gap <= 300:
        sig["timing"] = 0.6
    elif gap <= 900:
        sig["timing"] = 0.3
    jac = _jaccard(a.counterparties, b.counterparties)
    # Popular peers are shared by innocents, so they count for less.
    shared = set(a.counterparties) & set(b.counterparties)
    rare_shared = [c for c in shared if not c.startswith("peer-popular")]
    if rare_shared:
        sig["counterparties"] = min(1.5, 0.6 + 1.2 * jac)
    elif shared:
        sig["counterparties"] = 0.3
    if a.kind == "wallet" and a.amounts and b.amounts:
        close = sum(1 for x in a.amounts
                    if any(abs(x - y) <= 0.10 * max(x, y) for y in b.amounts))
        frac = close / max(len(a.amounts), len(b.amounts))
        if frac >= 0.55:
            sig["amounts"] = 0.45 + 0.95 * frac
    if a.kind == "social":
        tjac = _jaccard(a.text_shingles, b.text_shingles)
        shared_text = set(a.text_shingles) & set(b.text_shingles)
        rare_text = [s for s in shared_text if not s.startswith("trend-")]
        if rare_text:
            sig["text"] = min(2.0, 0.6 + 2.2 * tjac)
        elif shared_text:
            sig["text"] = 0.5
        synced = sum(1 for x in a.post_times
                     if any(abs(x - y) <= 30 for y in b.post_times))
        if a.post_times and b.post_times:
            frac = synced / max(len(a.post_times), len(b.post_times))
            if frac >= 0.5:
                sig["post_sync"] = 0.4 + frac
    return sig


def pair_score(a: Node, b: Node) -> float:
    return sum(_signals(a, b).values())


def signal_families(a: Node, b: Node) -> int:
    return sum(1 for v in _signals(a, b).values() if v >= 0.5)


def is_edge(a: Node, b: Node) -> bool:
    sig = _signals(a, b)
    families = sum(1 for v in sig.values() if v >= 0.5)
    return families >= MIN_SIGNAL_FAMILIES and sum(sig.values()) >= EDGE_THRESHOLD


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
    nodes = challenge.nodes
    if strategy == "wallet_only":
        nodes = [n for n in nodes if n.kind == "wallet"]
    parent = {n.node_id: n.node_id for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if is_edge(a, b):
                ra, rb = find(a.node_id), find(b.node_id)
                if ra != rb:
                    parent[rb] = ra

    groups: dict = {}
    for n in nodes:
        groups.setdefault(find(n.node_id), []).append(n.node_id)
    clusters = [list(g) for g in groups.values() if len(g) >= 3]

    # Cluster expansion, tuned on 50 seed sweeps per difficulty.
    # A weak member often fails the strict edge rule against any one
    # member but still agrees moderately with several cluster members.
    # Attach it only with at least three such links, each spanning at
    # least two signal families. One link or one family is how decoys
    # would get in, so both stay blocked.
    by_id = {n.node_id: n for n in nodes}
    clustered = {x for c in clusters for x in c}
    for n in nodes:
        if n.node_id in clustered:
            continue
        best = None
        for cluster in clusters:
            links = sum(1 for m in cluster
                        if pair_score(n, by_id[m]) >= 2.0
                        and signal_families(n, by_id[m]) >= 2)
            if links >= 3 and (best is None or links > best[0]):
                best = (links, cluster)
        if best:
            best[1].append(n.node_id)
            clustered.add(n.node_id)
    return Answer(clusters=sorted(sorted(c) for c in clusters))
