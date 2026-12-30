# Socknet testnet reachability

Checked Dec 30, 2026, between 15:46 and 15:51 UTC, which is 16:46 to 16:51 WAT, from this build machine. Read only checks only. No wallet was created, no key was used, nothing was spent, and no transaction was sent.

## Short answer

The official testnet endpoint answers from this machine now. The earlier failure looks like a timeout that was too short, a transient stall, or both. A plain websocket handshake took about 1.2 seconds, but a full btcli read took 8 to 14 seconds, so a 10 second limit can fail even when the endpoint is healthy. Give btcli at least 90 seconds.

There is one useful alternate official host. The host `test.chain.opentensor.ai` is documented by Bittensor as the testnet EVM RPC host, and it also answered substrate websocket and HTTPS JSON-RPC reads here. It returned the same genesis hash, the same head block, the same peer count, and the same EVM chain id as the documented testnet host, so it is the same test chain, not a different network. Bittensor docs do not list it as a substrate websocket endpoint, so treat it as a fallback route, and recheck the genesis hash before trusting it for anything that signs.

There is no other official public testnet endpoint in the docs. The installed SDK source says the same thing in plain words: networks without public alternatives, naming test and local, have no fallbacks. The devnet endpoint is a different chain and must not be used for the Discord faucet subnet.

## Official endpoints found

Sources were the Bittensor docs network page, the Bittensor docs running a node page, the Bittensor docs EVM page, and the installed `bittensor` 11.3.18 package source in `.venv`, which matches the docs.

| Name | Endpoint | Chain | Use for Socknet |
|---|---|---|---|
| test | `wss://test.finney.opentensor.ai:443` | Public testnet | Primary route |
| test EVM host | `https://test.chain.opentensor.ai` | Public testnet, EVM chain id 945 | Fallback route, also answered `wss://test.chain.opentensor.ai:443` here |
| devnet | `wss://dev.chain.opentensor.ai:443` | Development chain | Do not use, different genesis, faucet TAO will not be there |
| finney | `wss://entrypoint-finney.opentensor.ai:443` | Mainnet | Control check only |
| lite | `wss://lite.chain.opentensor.ai:443` | Mainnet | Control check only |
| archive | `wss://archive.chain.opentensor.ai:443` | Mainnet archive | Control check only |
| local | `ws://127.0.0.1:9944` | Own node | Heavy fallback, see below |

The running a node page also names a testnet bootnode at `bootnode.test.bittensor.com` on TCP port 30333. That is peer to peer traffic for running a node. It is not an RPC endpoint and btcli cannot use it directly.

## What was tested and what happened

### DNS

Every host resolved. The answers were synthetic addresses in the 198.18 range, for example `test.finney.opentensor.ai` resolved to 198.18.40.143 and `test.chain.opentensor.ai` resolved to 198.18.40.144. That is this machine's egress setup, not the real public addresses. Direct TCP to the resolved address connected instantly, but a direct TLS websocket attempt with the proxy disabled failed at once with an SSL wrong version error. In plain terms, this machine must go through its HTTPS proxy. Tools that ignore the proxy settings will fail, and that failure says nothing about the endpoint.

### TCP, TLS and the proxy

Through the proxy, curl showed a CONNECT tunnel to `test.finney.opentensor.ai:443`, a 200 Connection Established reply, then TLS 1.3. The certificate seen here is issued by the sandbox egress authority, so this check proves the proxy path and TLS to the proxy, not the origin certificate. A plain GET on the root path returned 405 Method Not Allowed, which is expected for an RPC host.

### HTTPS JSON-RPC reads

POST requests with a JSON-RPC body worked on the testnet host and on the alternate host.

- `https://test.finney.opentensor.ai/` with `system_health` returned HTTP 200, `isSyncing` false, 23 peers. Total time 6.18 seconds on the first call, then 4.75 seconds for `system_chain`, which returned `Bittensor`.
- `https://test.chain.opentensor.ai/` with `system_health` returned HTTP 200, `isSyncing` false, 20 peers at that moment. `system_chain` returned `Bittensor` in 1.26 seconds.
- `https://dev.chain.opentensor.ai/` returned HTTP 200, 5 peers. It is alive, but it is the wrong chain.
- Mainnet controls `entrypoint-finney` and `lite.chain` returned HTTP 200 with 130 peers each. The archive host timed out once at 15 seconds on `system_health`, then answered `system_chain` in 1.64 seconds. Slow first calls happen on these public endpoints.

### Websocket handshake and reads

A websocket upgrade request through the proxy returned 101 Switching Protocols in about 2 seconds for the testnet host, the alternate host, devnet, and both mainnet controls. Curl then sat waiting because the socket stays open, which is normal.

A Python websocket client using the proxy settings from the environment then completed real reads:

- `wss://test.finney.opentensor.ai:443`: handshake 1.16 seconds, all reads done in 1.83 seconds. Health showed 20 peers at that moment, not syncing.
- `wss://test.chain.opentensor.ai:443`: handshake 1.20 seconds, all reads done in 1.99 seconds.
- `wss://dev.chain.opentensor.ai:443`: handshake 4.28 seconds, 5 peers.
- Mainnet controls: handshake about 1.1 to 1.2 seconds, 130 peers.

Chain identity check, read over websocket at about 15:50 UTC:

- Both testnet hosts returned head block 8775129, genesis hash `0x8f9cf856bf558a14440e75569c9e58594757048d7b3a84b5d25f6bd978263105`, EVM chain id `0x3b1` which is 945, and 23 peers. Same chain, same head.
- Devnet returned head block 2206951, a different genesis hash, and EVM chain id `0x0`. Different chain, confirmed.
- Mainnet returned genesis hash `0x2f0555cc76fc2840a25a6ea3b9637146806f1f44b090c175ffde2a7e5ab36c03` and EVM chain id `0x3c4` which is 964. That matches the mainnet genesis hash in the SDK source.

### btcli flags

`btcli --help` and `btcli subnet create-cost --help` on version 11.3.18 show these global options:

- The network option, short form `-n`, takes a network name such as finney, test or local, or a raw websocket endpoint. It also reads the `BT_NETWORK` environment variable.
- A fallback endpoints option takes comma separated websocket endpoints tried when the primary is unreachable. It reads `BT_FALLBACK_ENDPOINTS`. The word none disables it.
- An archive endpoints option works the same way for old state reads.
- A retry forever option keeps cycling the endpoint pool.
- The docs also name `BT_CHAIN_ENDPOINT` for pointing the local network name at your own node.

So yes, btcli has both a network option and an endpoint override. Passing a raw `wss://` endpoint as the network value is the override.

### btcli read only runs

All runs were `subnet create-cost`, which only reads. Nothing signed anything.

- Primary testnet, `-n test`: succeeded, create cost 1.0 test TAO. First run about 14 seconds, later runs 8 seconds.
- Primary testnet with fallbacks disabled: succeeded, 1.0 test TAO, 8 seconds. This proves the primary endpoint itself answered, with no fallback hiding a failure.
- Alternate host, `-n wss://test.chain.opentensor.ai:443`: succeeded, 1.0 test TAO, 8 seconds.
- Primary testnet with the alternate host set as fallback: succeeded, 1.0 test TAO, 8 seconds.
- Devnet, for contrast only: succeeded as a read, but the cost there was 40,960,000, which underlines that it is a different chain with different state. Never create the Socknet subnet there.

The live subnet creation cost on testnet at 15:50 UTC on Dec 30, 2026 was 1.0 test TAO. The cost is dynamic and moves, so read it again on the day. Do not plan the Discord ask around 1.0 alone. Registration for the validator and miner hotkeys and fees also need test TAO, and prices move.

## Commands used

```bash
.venv/bin/btcli --version
.venv/bin/btcli --help
.venv/bin/btcli subnet --help
.venv/bin/btcli subnet create-cost --help
timeout 90 .venv/bin/btcli subnet create-cost -n test --json
timeout 90 .venv/bin/btcli subnet create-cost -n test --fallback-endpoints none --json
timeout 90 .venv/bin/btcli subnet create-cost -n wss://test.chain.opentensor.ai:443 --json
timeout 90 .venv/bin/btcli subnet create-cost -n test --fallback-endpoints wss://test.chain.opentensor.ai:443 --json
curl -sS -m 20 -H 'Content-Type: application/json' -d '{"id":1,"jsonrpc":"2.0","method":"system_health","params":[]}' https://test.finney.opentensor.ai/
curl -sS -m 20 -H 'Content-Type: application/json' -d '{"id":1,"jsonrpc":"2.0","method":"chain_getBlockHash","params":[0]}' https://test.chain.opentensor.ai/
```

Websocket reads used the `websockets` 16.1.1 library in `.venv`, connecting with the proxy taken from the environment, then sending `system_health`, `system_chain`, `chain_getHeader`, `chain_getBlockHash` with block 0, and `eth_chainId`. The same client with the proxy forced off failed with an SSL wrong version error, which is the direct route problem described above.

## Conclusion

The testnet is reachable from this machine through the proxy, on the documented endpoint and on the alternate official host. The earlier handshake timeout was not proof the endpoint was down. Public endpoints here are slow on first contact, the docs say they are rate limited to roughly one request per second per IP, and a full btcli read needs 8 to 14 seconds even when all is well.

The risk that remains is local, not chain side. Any tool on this machine that bypasses the proxy environment settings will fail to reach every one of these hosts, testnet and mainnet alike. btcli worked because its websocket library reads the proxy settings. Custom scripts must do the same.

## Recommended route for the owner

1. Keep using the documented endpoint first, with a generous timeout. Run the create cost read again before asking Discord, and ask for the live cost plus validator and miner registration plus fees, with headroom.
2. If a btcli command hangs past 90 seconds on this machine, retry once, then use the alternate host as the network value, or set it as the fallback endpoint while keeping test as the primary. Before any signing step on the alternate host, recheck that block 0 still returns the testnet genesis hash recorded above.
3. Do not use devnet for the subnet, the faucet ask, or registration. It is a different chain.
4. If both public hosts fail from this machine but HTTPS reads still work, the fault is the websocket path through the proxy. In that case run btcli on the owner's own machine, where wallet steps belong anyway, rather than hunting for unofficial endpoints.
5. The heavy official fallback is running a testnet lite node and pointing btcli at `ws://127.0.0.1:9944`. The docs put a lite node at about 128 GB of disk, with warp sync in minutes. That is only worth it if public endpoints keep failing during the validator run, not for the creation steps.

## Sources

- Network endpoints, Bittensor docs: https://www.bittensor.com/docs/concepts/network
- Running a node, Bittensor docs: https://www.bittensor.com/docs/guides/running-a-node
- EVM endpoints and chain ids, Bittensor docs: https://www.bittensor.com/docs/guides/evm
- Installed package source, `bittensor` 11.3.18, settings module in `.venv`, checked Dec 30, 2026. It lists the same endpoints and states that test and local have no public fallbacks.
