"""Miner neuron.

Serves the reference detector over plain HTTP. In Bittensor SDK 11 the
chain only stores the axon endpoint, running the service is the
miner's job, so publish this host and port with:
  btcli tx serve-axon --netuid <NETUID> --ip <PUBLIC_IP> --port 8091 -n test

Endpoints, stateless, see socknet/miner_service.py:
  POST /commit  body: challenge json, header X-Miner-Hotkey
                returns {"commitment": ...}
  POST /reveal  body: {"challenge": <challenge json>}, header X-Miner-Hotkey
                returns {"clusters": [...], "salt": ...}
The salt is derived from SOCKNET_MINER_SECRET and never leaves the
miner before reveal. Without the env var an ephemeral secret is
generated per process, fine locally, but set it for any deployment
where commit and reveal may hit different instances.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer

from socknet.miner_service import (
    challenge_from_reveal_body,
    commit_payload,
    reveal_payload,
)
from socknet.protocol import Challenge

SECRET = os.environ.get("SOCKNET_MINER_SECRET") or secrets.token_hex(32)


class Handler(BaseHTTPRequestHandler):
    def _send(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802, stdlib name
        self._send({"service": "socknet-miner", "status": "ok", "strategy": os.environ.get("SOCKNET_MINER_STRATEGY", "full")})

    def do_POST(self) -> None:  # noqa: N802, stdlib name
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode()
        hotkey = self.headers.get("X-Miner-Hotkey", "miner")
        try:
            if self.path == "/commit":
                self._send(commit_payload(SECRET, hotkey, Challenge.from_json(raw), strategy=os.environ.get("SOCKNET_MINER_STRATEGY", "full")))
            elif self.path == "/reveal":
                challenge = challenge_from_reveal_body(raw)
                self._send(reveal_payload(SECRET, hotkey, challenge, strategy=os.environ.get("SOCKNET_MINER_STRATEGY", "full")))
            else:
                self._send({"error": "not found"}, 404)
        except Exception as exc:
            self._send({"error": str(exc)}, 400)

    def log_message(self, *args) -> None:
        pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8091)
    args = parser.parse_args()
    print(f"Socknet miner listening on port {args.port}")
    HTTPServer(("0.0.0.0", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
