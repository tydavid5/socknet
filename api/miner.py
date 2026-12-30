"""Socknet miner as a Vercel serverless function.

Stateless by design, see socknet/miner_service.py. Requires the
SOCKNET_MINER_SECRET environment variable. Routes, via vercel.json
rewrites: POST /commit and POST /reveal, GET /health.
"""
from __future__ import annotations

import json
import os
import sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from socknet.miner_service import (
    challenge_from_reveal_body,
    commit_payload,
    reveal_payload,
)
from socknet.protocol import Challenge


class handler(BaseHTTPRequestHandler):
    def _send(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _route(self) -> str:
        parsed = urlparse(self.path)
        route = parse_qs(parsed.query).get("route", [""])[0]
        return route or parsed.path.strip("/").split("/")[-1]

    def do_GET(self) -> None:  # noqa: N802, stdlib name
        self._send({"service": "socknet-miner", "status": "ok", "netuid": 825, "strategy": os.environ.get("SOCKNET_MINER_STRATEGY", "full")})

    def do_POST(self) -> None:  # noqa: N802, stdlib name
        secret = os.environ.get("SOCKNET_MINER_SECRET", "")
        if not secret:
            self._send({"error": "miner secret not configured"}, 500)
            return
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode()
        hotkey = self.headers.get("X-Miner-Hotkey", "miner")
        try:
            route = self._route()
            if route == "commit":
                self._send(commit_payload(secret, hotkey, Challenge.from_json(raw), strategy=os.environ.get("SOCKNET_MINER_STRATEGY", "full")))
            elif route == "reveal":
                challenge = challenge_from_reveal_body(raw)
                self._send(reveal_payload(secret, hotkey, challenge, strategy=os.environ.get("SOCKNET_MINER_STRATEGY", "full")))
            else:
                self._send({"error": "not found"}, 404)
        except Exception as exc:
            self._send({"error": str(exc)}, 400)

    def log_message(self, *args) -> None:
        pass
