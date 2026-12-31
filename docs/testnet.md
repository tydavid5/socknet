# Socknet testnet steps

Verified Dec 30, 2026 against Bittensor docs and btcli 11.3.18 help output. The steps below were run Dec 30, 2026 and Socknet is live on testnet as NetUID 825, see the live result sections at the end. Test tokens only, no mainnet, no real money.

## Facts

- Current package is `bittensor` 11.x, one install gives the Python SDK, the wallet and btcli. It replaces the old separate bittensor-cli and bittensor-wallet packages. Python 3.10 to 3.14.
- Test network endpoint is `wss://test.finney.opentensor.ai:443`, selected with `-n test`. It answers from our build machine through the proxy. A full btcli read takes 8 to 14 seconds, so give btcli at least 90 seconds before calling it hung. Full checks in `docs/testnet-reachability.md`.
- Subnet creation cost is dynamic. It falls over time and doubles each time a subnet is created. Live cost read Dec 30, 2026 was 1.0 test TAO. Read the live cost again on the day, do not trust any old number:
  `btcli subnet create-cost -n test`
- There is no public self service faucet. Official docs say to ask in the Bittensor Discord for test TAO. Ask for enough to cover the live creation cost, plus miner and validator registration, plus fees. Ask for more than the bare cost, registration prices move.
- Subnet creation is rate limited to about one new subnet per 14400 blocks, roughly two days, chain wide. If creation fails on the rate limit, wait and retry.
- A new subnet does not emit until the owner starts it. Configure first, register validator and miner, then start.
- Tempo default is 360 blocks, about 72 minutes at 12 second blocks. Validators set weights inside the tempo, weight setting is rate limited, and a validator that stops setting weights goes inactive after an activity cutoff window.
- In SDK 11 there is no Synapse, Axon or Dendrite class. The chain stores the miner endpoint through serve-axon, and the miner runs its own HTTP service. Socknet already does this in `neurons/miner.py`.
- Creating a subnet needs the owner coldkey. Losing it means losing control of the subnet.

## Owner steps, in order

These steps create keys. The owner runs them himself, on his own machine, and keeps every mnemonic and password offline, never in chat, never in this repo, never in a screenshot. Only public SS58 addresses get shared.

1. Install:
   `python3 -m venv .venv && .venv/bin/pip install bittensor`
2. Create the owner wallet. This prints mnemonics once. Write them down offline before closing the terminal:
   `.venv/bin/btcli wallet create -w socknet-owner -H validator`
   Use a real password. Do not use the no password option, even on testnet, because the same habits protect the mainnet key later.
3. Create a separate miner wallet so miner and validator hotkeys differ:
   `.venv/bin/btcli wallet create -w socknet-miner -H miner`
4. Read both coldkey SS58 addresses from wallet list output. The owner coldkey address is the one the HackQuest form asks for, and the one to give the Discord faucet.
5. Ask in the Bittensor Discord testnet faucet channel for test TAO to the owner coldkey. State it is for a hackathon Track 1 subnet on testnet.
6. Check balance and live creation cost:
   `.venv/bin/btcli wallet balance socknet-owner -n test`
   `.venv/bin/btcli subnet create-cost -n test`
7. Create the subnet on testnet and save the NetUID it prints:
   `.venv/bin/btcli subnet create -n test -w socknet-owner`
8. Register validator and miner hotkeys on the new subnet. Check each registration cost first with burn-cost:
   `.venv/bin/btcli subnet burn-cost --netuid <NETUID> -n test`
   `.venv/bin/btcli subnet register --netuid <NETUID> -n test -w socknet-owner -H validator`
   `.venv/bin/btcli subnet register --netuid <NETUID> -n test -w socknet-miner -H miner`
9. Run the miner service on a reachable host, then publish its endpoint:
   `python3 neurons/miner.py --port 8091`
   `.venv/bin/btcli tx serve-axon --netuid <NETUID> --ip <PUBLIC_IP> --port 8091 -n test -w socknet-miner -H miner`
10. Stake test TAO to the validator hotkey if the subnet needs stake for a validator permit, then start the subnet:
    `.venv/bin/btcli hparams start --netuid <NETUID> -n test -w socknet-owner`
    Confirm the exact start command with `btcli hparams --help` on the day, command groups move between versions.
11. Run the validator:
    `.venv/bin/python neurons/validator.py --netuid <NETUID> --network test --wallet socknet-owner --hotkey validator`
12. Verify on chain that weights landed, then record NetUID and owner SS58 for the HackQuest submission.

## Sources

- Create a subnet, developer docs: https://github.com/latent-to/developer-docs/blob/main/docs/subnets/create-a-subnet.md
- Validating guide: https://www.bittensor.com/docs/guides/validating
- Mining guide: https://www.bittensor.com/docs/guides/mining
- Network endpoints: https://www.bittensor.com/docs/concepts/network
- Migration to SDK 11: https://www.bittensor.com/docs/migration
- btcli 11.3.18 local help output for subnet create, create-cost, register, wallet create, checked Dec 30, 2026.

## Live testnet result, Dec 30, 2026

- NetUID: 825 on Bittensor testnet, registered at block 8775956, registration tx 8775956-0006.
- Creation cost paid: 1.0 test TAO, fee 0.001731779 test TAO. Owner coldkey 5GFGU7VcoHp6AVFLUq5PMNSbypCmk9AuQFDxHym21jp5znVW.
- Validator hotkey 5CSqgvGRP1GPsHZaWp5rkabgvGoStUeYB62ixWsySsZgjCTr is UID 0. It was already registered as the subnet owner hotkey, so a separate validator registration was rejected as already registered and no extra burn was paid.
- Miner hotkey 5CkNywFKBvvfpDbhrSwmMrZofK5rwvsTyq5oo1ggvZTioW39 is UID 1, registered at extrinsic 8775973-0007, burn 0.975280340 test TAO, fee 0.001197915 test TAO. The miner coldkey was funded with 1.2 test TAO from the owner coldkey first, transfer extrinsic 8775969-0008.
- Balances after registration, read at blocks 8775974 to 8775975: owner 7.798 test TAO free, miner 0.231 test TAO free.
- Identity set Dec 30, 2026, extrinsic 8775998-0006, fee 0.000101704 test TAO: name Socknet, description, website https://socknet.vercel.app, GitHub https://github.com/tydavid5/socknet, logo https://socknet.vercel.app/logo.svg.
- Start schedule checked: start_call_delay 0, earliest start block 8775956. Subnet started Dec 30, 2026, extrinsic 8776001-0007, fee 0.000172344 test TAO. State read back as started, pool emission on, tempo 360, neurons 2 of 256.
- Validator stake: 0.5 test TAO staked to validator hotkey on netuid 825, extrinsic 8776015-0007, fee 0.000944771 test TAO. Smaller protected stakes failed on slippage because the pool is tiny, so the successful stake used no slippage protection on testnet.
- Miner endpoint, first version: neurons/miner.py ran locally and answered a full commit and reveal round. The build machine has no inbound public port, so no axon was published at that point. Superseded by the public endpoint below.
- Activation round, seed 42: miner score 0.9583, 23 true flags, 0 false flags, 1 miss, precision 1.0, commitment valid.
- Weights set for miner UID 1 from that round, extrinsic 8776060-0006, timelocked commit reveal, fee 0. Metagraph read back at block 8776062: validator last_update 8776060, both neurons active. Validator permit still false at that read, permits update at epoch step, tempo 360 blocks.

## Public miner endpoint, Dec 30, 2026

- The miner is stateless now. The answer is deterministic from the challenge and the salt is an HMAC of the server secret over hotkey, challenge id and challenge hash, see `socknet/miner_service.py`. Reveal re-sends the challenge, so commit and reveal can land on different serverless instances with no stored state. The secret lives only in the Vercel environment variable `SOCKNET_MINER_SECRET` and a local gitignored file. It is never printed or committed.
- Deployed free as its own Vercel project, tydavid5/socknet-miner, at https://socknet-miner.vercel.app with POST /commit, POST /reveal and GET /health. Zero spend, Hobby plan.
- Verified end to end over HTTPS from outside, seed 42 easy round through the validator query path: score 1.0, 24 true flags, 0 false flags, commitment valid.
- Axon published on netuid 825 for miner UID 1: 216.198.79.131:443, extrinsic 8776089-0007, fee 0. Read back from the metagraph, UID 1 axon is 216.198.79.131:443, validator UID 0 axon empty.
- Honest mismatch: the chain stores a raw IP, but Vercel routes by hostname and TLS SNI. Calling the hostname works. Calling the raw IP alone fails, tested Dec 30, 2026, and plain HTTP to port 443 cannot work against a TLS endpoint. Our validator uses HTTPS for axons on port 443, but it still cannot reach this miner by IP alone because the certificate and routing need the hostname. A validator that knows the hostname can query it today. A raw IP endpoint that any validator can call needs a host with a dedicated public IP, a small VPS or similar, which is a spend decision for the owner, not done here.

## Incentives and second miner, Dec 30, 2026

- Validator permit turned true after the epoch step. At block 8776555 the metagraph showed UID 0 permit true, incentive 0 for both neurons, validator emission 172.200961380 alpha, miner emission 0. Revealed weights for UID 0 were [(1, 65535)], full weight to miner UID 1, from the timelocked commit at extrinsic 8776060-0006. Commit reveal period is 1 epoch, so incentive followed one epoch after reveal.
- At block 8776585, after the epoch step at block 8776571: UID 1 incentive 1.0, emission 147.600824040 alpha, alpha stake 147.600824040. UID 0 dividends 1.0, emission 147.600824040 alpha. Money moves on testnet, in alpha, not just weights on paper.
- Second miner wallet socknet-miner2 created locally in .wallets, gitignored, restricted. Coldkey 5HR4s8KTm6oiBLrEoNADJEStWGH3ga6QX3PGZCrHufuS9EzE, hotkey miner2 5Fh8AtK5BkYWtzA43v1stxRXsYtose5KFRqpqDjFHoz5iXPB. Funded 0.6 test TAO from owner, transfer extrinsic 8776563-0006, fee 0.000101874 test TAO. Burn cost read 0.393072544 test TAO before registering. Registered UID 2 at extrinsic 8776567-0007, burn 0.391561803 test TAO, fee 0.001197915 test TAO.
- Second miner is an honest weaker strategy, labelled wallet_only in code and in its health response. It ignores every social node, so it can only find wallet rings. Set with the SOCKNET_MINER_STRATEGY environment variable, full is the default. Deployed free at https://socknet-miner2.vercel.app, strategy wallet_only, its own secret in its own Vercel project. The first miner was redeployed with strategy full at https://socknet-miner.vercel.app.
- Axon published for UID 2: 216.198.79.131:443, extrinsic 8776575-0007, fee 0. Same hostname caveat as UID 1: Vercel routes by hostname and TLS SNI, the chain stores a raw IP, so a validator that knows the hostname can query it and raw IP alone cannot.
- Two miner round over HTTPS, same challenge, medium difficulty, seed 42, challenge id netuid825-two-miner-42. Full miner UID 1: score 0.9583, 23 true flags, 0 false flags, 1 miss, precision 1.0, commitment valid. Wallet only miner UID 2: score 0.4583, 11 true flags, 0 false flags, 13 misses, precision 1.0, commitment valid. Weights proportional to score: UID 1 gets 0.6765, UID 2 gets 0.3235.
- Weights committed on chain at extrinsic 8776602-0007, timelocked commit reveal, fee 0, reveal round 35288048. Read back at block 8776605: UID 0 last_update 8776602, revealed weights still the previous [(1, 65535)] until the timelock reveals at the next epoch step, estimated block 8776931, tempo 360. Split incentive for UID 2 is therefore expected after the reveal epoch and the following step, estimated block 8777291. Not claimed until read on chain.
- Balances at blocks 8776605 to 8776607: owner 6.694 test TAO free, alpha value 1.686, total 8.381. Miner UID 1 coldkey 0.231 free, alpha value 0.648, total 0.879. Miner2 coldkey 0.210 free, no alpha yet.

## Split incentive landed, Dec 31, 2026

- Read on Bittensor testnet at block 8777336, NetUID 825, tempo 360, last epoch step at block 8777291, 45 blocks since that step. That step is the split incentive step estimated in the section above.
- Revealed weights for validator UID 0, read through the SDK weights read: UID 1 gets 0.6764693738516485, UID 2 gets 0.32353062614835154. No timelocked weight commits were pending at that read. Validator UID 0 last_update is still 8776602, the block where the split weights were committed.
- UID 0, validator: validator permit true, active true, incentive 0, dividends 1.0, emission 147.600824040 alpha, alpha stake 698.083110987 alpha.
- UID 1, full miner: validator permit true, active true, incentive 0.6764629587243458, consensus 0.6764629587243458, raw incentive 44332 of 65535, dividends 0, emission 99.847436968 alpha, alpha stake 395.049085106 alpha.
- UID 2, wallet_only miner: validator permit false, active true, incentive 0.32352178225375755, consensus 0.32352178225375755, raw incentive 21202 of 65535, dividends 0, emission 47.753387002 alpha, alpha stake 47.753387014 alpha.
- The split matches the two miner scores, 0.9583 for the full miner and 0.4583 for the wallet_only miner, with weights 0.6765 to UID 1 and 0.3235 to UID 2 set proportional to score. Both miners now earn incentive and emission on testnet, not only the first miner. Test tokens only.

## Validator round retry, Dec 31, 2026

- Recall improvement and live proof files pushed to GitHub main at commit 9347883958e9cae05da2fdf15765dcf2d75aef98: site/index.html, site/proof.json, socknet/miner.py, socknet/generator_alt.py, docs/benchmark.md, README.md, tests/test_socknet.py, docs/submission.md. Remote head before push was 55ad0a5a59b5dfee300a22e1766096b14c555d5d.
- Both miner endpoints warmed through GET /health first: https://socknet-miner.vercel.app strategy full, https://socknet-miner2.vercel.app strategy wallet_only, both netuid 825.
- Two miner round over HTTPS, same challenge, medium difficulty, seed 42, challenge id netuid825-two-miner-retry2-42. Both miners committed before either revealed. Full miner UID 1: score 0.9583, 23 true flags, 0 false flags, 1 miss, precision 1.0, commitment valid. Wallet only miner UID 2: score 0.4583, 11 true flags, 0 false flags, 13 misses, precision 1.0, commitment valid.
- Weights proportional to score: UID 1 gets 0.6765, UID 2 gets 0.3235. Committed on chain at extrinsic 8780056-0006, timelocked commit reveal, fee 0, reveal round 35301011. Metagraph read back at block 8780058: validator UID 0 permit true, last_update 8780056, active. Incentives still show the previous split, UID 1 incentive 0.6765 and UID 2 incentive 0.3235, until the timelock reveals and the next epoch step lands.
- Reveal calls were slow on serverless cold paths, about 55 seconds for UID 1 and 98 seconds for UID 2. The round completed with a 180 second client timeout. A first attempt timed out at 90 seconds on the UID 2 reveal and set no weights.
