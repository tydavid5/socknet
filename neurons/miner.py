"""Miner neuron.

Serves the reference detector over plain HTTP. In Bittensor SDK 11 the
chain only stores the axon endpoint, running the service is the
miner's job, so publish this host and port with:
  btcli tx serve-axon --netuid <NETUID> --ip <PUBLIC_IP> --port 8091 -n test

Endpoints:
  POST /commit  body: challenge json, header X-Miner-Hotkey
                returns {"commitment": ..., "salt": ...} kept locally
  POST /reveal  body: {"challenge_id": ...}
                returns {"clusters": [...], "salt": ...}
The salt never leaves the miner before reveal.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer

from socknet.miner import detect
from socknet.protocol import Challenge, commitment_for

PENDING: dict = {}


class Handler(BaseHTTPRequestHandler):
    def _send(self, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:  # noqa: N802, stdlib name
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode()
        hotkey = self.headers.get("X-Miner-Hotkey", "miner")
        if self.path == "/commit":
            challenge = Challenge.from_json(raw)
            answer = detect(challenge)
            salt = secrets.token_hex(16)
            PENDING[challenge.challenge_id] = (answer, salt)
            self._send({"commitment": commitment_for(answer, salt, hotkey)})
        elif self.path == "/reveal":
            challenge_id = json.loads(raw)["challenge_id"]
            answer, salt = PENDING.pop(challenge_id)
            self._send({"clusters": answer.clusters, "salt": salt})
        else:
            self.send_response(404)
            self.end_headers()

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
