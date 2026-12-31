"""Validator neuron.

Runs planted rounds against registered miners, keeps a moving
average score per UID, and sets weights once per tempo. Chain calls
use Bittensor SDK 11 and only run when --netuid is given. Without it,
the validator runs one local round against the reference miner so
the full loop can be checked with no chain and no wallet.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import time
import urllib.request

from socknet.miner import detect
from socknet.protocol import Answer, commitment_for
from socknet.validator import Round


def query_miner(base_url: str, hotkey: str, rnd: Round) -> None:
    def post(path: str, payload: str, headers=None) -> dict:
        req = urllib.request.Request(
            base_url + path, data=payload.encode(),
            headers={"Content-Type": "application/json", **(headers or {})})
        # Explicit http/https proxies only: an ALL_PROXY socks entry in
        # the environment otherwise breaks urllib on some hosts.
        proxies = {k: os.environ[k] for k in
                   ("https_proxy", "http_proxy", "HTTPS_PROXY", "HTTP_PROXY")
                   if os.environ.get(k)}
        proxies = {k.lower().replace("_proxy", ""): v
                   for k, v in proxies.items()}
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler(proxies))
        # Serverless miners can take about 100 seconds on a cold commit,
        # measured Dec 31, 2026, so 90 seconds is not enough.
        with opener.open(req, timeout=180) as resp:
            return json.loads(resp.read().decode())

    commit = post("/commit", rnd.challenge.to_json(), {"X-Miner-Hotkey": hotkey})
    rnd.commit(hotkey, commit["commitment"])
    # Stateless miners hold nothing between phases, so reveal re-sends
    # the challenge and the miner recomputes answer and salt.
    reveal = post("/reveal", json.dumps({
        "challenge_id": rnd.challenge.challenge_id,
        "challenge": json.loads(rnd.challenge.to_json()),
    }), {"X-Miner-Hotkey": hotkey})
    rnd.reveal(hotkey, Answer(clusters=reveal["clusters"]), reveal["salt"])


def local_round(seed: int) -> dict:
    rnd = Round(seed=seed)
    answer = detect(rnd.challenge)
    rnd.commit("reference", commitment_for(answer, "local-salt", "reference"))
    rnd.reveal("reference", answer, "local-salt")
    return rnd.settle()


async def fetch_metagraph(netuid: int, network: str):
    import bittensor as bt  # SDK 11, installed separately

    async with bt.Client(network) as client:
        return await client.subnets.metagraph(netuid)


def chain_loop(netuid: int, network: str, wallet: str, hotkey: str) -> None:
    import asyncio

    import bittensor as bt  # SDK 11, installed separately

    scores: dict = {}
    seed = int(time.time())
    while True:
        metagraph = asyncio.run(fetch_metagraph(netuid, network))
        if metagraph is None:
            raise SystemExit(f"netuid {netuid} not found on {network}")
        rnd = Round(seed=seed, challenge_id=f"netuid{netuid}-{seed}")
        seed += 1
        for neuron in metagraph.neurons:
            if not neuron.axon:
                continue
            # Axons on port 443 are HTTPS endpoints, others plain HTTP.
            scheme = "https" if str(neuron.axon).endswith(":443") else "http"
            try:
                query_miner(f"{scheme}://{neuron.axon}", neuron.hotkey, rnd)
            except Exception as exc:  # miner offline scores nothing this round
                print(f"miner {neuron.hotkey} unreachable: {exc}")
        result = rnd.settle()
        uid_by_hotkey = {n.hotkey: n.uid for n in metagraph.neurons}
        for miner_hotkey, score in result["scores"].items():
            uid = uid_by_hotkey.get(miner_hotkey)
            if uid is not None:
                scores[uid] = 0.8 * scores.get(uid, 0.0) + 0.2 * score
        if scores:
            bt.set_weights(netuid, scores, wallet=wallet, hotkey=hotkey, network=network)
            print(f"weights set for netuid {netuid}: {scores}")
        time.sleep(600)  # inside one tempo, rate limit safe


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--netuid", type=int, default=None)
    parser.add_argument("--network", default="test")
    parser.add_argument("--wallet", default="socknet-owner")
    parser.add_argument("--hotkey", default="validator")
    args = parser.parse_args()
    if args.netuid is None:
        print(json.dumps(local_round(seed=42)["detail"], indent=2))
    else:
        chain_loop(args.netuid, args.network, args.wallet, args.hotkey)


if __name__ == "__main__":
    main()
