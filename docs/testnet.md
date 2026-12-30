# Socknet testnet steps

Verified Dec 30, 2026 against Bittensor docs and btcli 11.3.18 help output. Nothing here has been run yet. Test tokens only, no mainnet, no real money.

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
