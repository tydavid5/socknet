# Socknet

Airdrop and reward programmes pay fake crowds because proving that many wallets and accounts are one hand is nobody's paid job.

Socknet is a Bittensor subnet that pays miners only for a sybil ring a validator can prove. It covers both kinds of fake crowd. Wallet sybil means many wallets, one hand, shown by funding source, timing, amounts and shared counterparties. Social sybil means many accounts, one hand, shown by coordinated posting times, near identical text, follow graphs and account age patterns.

## How it works

1. The validator plants synthetic wallet rings and social rings with known members, mixed into innocent controls. Some innocents share a big exchange funder or post at busy times, so one weak signal never convicts anyone.
2. Miners analyse the graph and first send a hash commitment of their answer. Only after commitments close do they reveal the answer and salt.
3. The validator checks each reveal against its commitment, then scores it against the planted truth.
4. Scores become weights, and the validator sets weights on chain once per tempo.

## Incentive design

- Paid only for a proven ring. Ground truth is planted, so scoring is exact, not opinion.
- Flagging an innocent costs three times what missing a ring member costs. Flagging everyone scores zero.
- Copying fails twice. A copied answer does not match the copier's earlier commitment, and exact duplicate answers after the first committer score zero. Near duplicates are cut to a tenth.
- One shared signal is not enough. The reference miner needs several independent signals to agree before it clusters two nodes.

Rings are planted at three difficulty levels. Easy rings share one funder, tight timing and near identical text. Medium rings use two funders, noisy amounts, paraphrased text, one weak member per ring and decoy innocents. Hard rings use three funders including popular exchanges shared with innocents, wide timing, partial counterparty overlap, quiet members, and decoys who share a ring funder or post the same trending text at the same time. Node ids are opaque, so nothing in an id reveals ring membership.

Measured locally, 50 seeds per difficulty, 100 nodes and 24 ring members per round, reference miner:

| Difficulty | Score min / avg / max | Precision avg | Recall avg | False flags in 50 rounds |
|---|---|---|---|---|
| Easy | 0.875 / 0.993 / 1.000 | 0.998 | 1.000 | 3 |
| Medium | 0.542 / 0.942 / 1.000 | 0.996 | 0.954 | 5 |
| Hard | 0.583 / 0.856 / 1.000 | 0.997 | 0.863 | 3 |

Hard rounds are still missed in part. Precision stays high because flagging an innocent costs three times a miss. Rarity comes from frequency in the round, not id names: a shared rare counterparty is strong evidence, a shared popular exchange or trending phrase is not, and edges or cluster expansion without a rare identifier link must clear a much higher bar. A second generator style with chain funded wallets, unique signup sources and opaque popular identifiers checks the detector is not overfit to one ring style. On that style the miner scores 0.682 average at 0.999 precision and 0.685 recall, where the previous prefix based miner scored 0.258 at 0.799 precision. Full before and after tables, held out seeds and rejected variants are in `docs/benchmark.md`.

Local proof, hard difficulty, seed 42, 100 nodes, 4 planted rings, 24 ring members:

| Miner | Score | Weight | True flags | False flags |
|---|---|---|---|---|
| Honest | 0.8750 | 1.0000 | 21 | 0 |
| Copycat | 0.0000 | 0.0000 | 0 | 0 |
| Flag everything | 0.0000 | 0.0000 | 24 | 76 |

## Run it locally

No chain, no wallet, no install needed for the core. Python 3.10 or newer.

```bash
python3 -m socknet.simulation
python3 -m unittest discover -s tests -v
python3 neurons/validator.py
python3 neurons/miner.py --port 8091
```

The simulation writes `proof.json` in the repo root. That file is gitignored because it is generated. A snapshot copy lives at `site/proof.json` and is tracked, because the static proof page reads it. Refresh the snapshot after a new simulation run by copying the root file over it.

## Run on Bittensor testnet

Install the current SDK, which ships the library and btcli in one package:

```bash
python3 -m venv .venv
.venv/bin/pip install bittensor
.venv/bin/btcli --version
```

Live on Bittensor testnet as NetUID 825, name Socknet, started Dec 30, 2026. Validator UID 0 with permit true, full miner UID 1, and a second honest weaker miner UID 2 running the labelled wallet_only strategy, which ignores social nodes and can only find wallet rings. Both axons are published on chain. The miners run as stateless serverless functions at https://socknet-miner.vercel.app (strategy full) and https://socknet-miner2.vercel.app (strategy wallet_only), POST /commit then POST /reveal with the challenge re-sent, GET /health. Strategy is set with the SOCKNET_MINER_STRATEGY environment variable.

Proof money moves, read on chain Dec 30, 2026: after the epoch step at block 8776571, miner UID 1 incentive was 1.0 with emission 147.600824040 alpha, and validator UID 0 dividends were 1.0. Then both miners answered the same medium challenge, seed 42, over HTTPS. Full miner scored 0.9583 with 23 true flags and 0 false flags. Wallet only miner scored 0.4583 with 11 true flags and 0 false flags. Weights proportional to score, 0.6765 to UID 1 and 0.3235 to UID 2, were committed on chain at extrinsic 8776602-0007 under timelocked commit reveal.

Split incentive landed, read on chain Dec 31, 2026 at block 8777336, after the epoch step at block 8777291. Revealed weights for validator UID 0 are 0.6764693738516485 to UID 1 and 0.32353062614835154 to UID 2, with no timelocked commits pending. UID 1 incentive is 0.6764629587243458 with emission 99.847436968 alpha. UID 2 incentive is 0.32352178225375755 with emission 47.753387002 alpha. Validator UID 0 permit is true, dividends 1.0, emission 147.600824040 alpha. Both miners now earn, in proportion to score. Full detail, including the raw IP versus hostname limit, is in `docs/testnet.md`. Test tokens only. Never point these commands at mainnet for this project.

## Honest limits

- Planted rings prove a miner can detect the patterns the validator plants. Real rings that behave differently will be harder, and the generator must keep evolving. Even on hard planted rounds the reference miner recalls about 86 percent of ring members on average, and about 69 percent on the second generator style. That is the honest state of the detector, not a staged perfect score.
- Weak members are missed on purpose when their signals do not agree. Precision is bought with recall, because a false flag harms an innocent user and costs three times a miss in scoring.
- A careful operator who funds wallets separately, staggers timing and writes unique posts can look innocent. Socknet raises the cost of faking a crowd, it does not make it impossible.
- Social signals need public or consented data. Socknet does not scrape private data or evade platform limits.
- The validator is a trust point in this first version. It holds the planted truth, so validator honesty matters until rounds are committed on chain before miners answer.
- Testnet first. No mainnet subnet, no real funds, until the mechanism has run in public and survived other miners.

## Layout

- `socknet/protocol.py`, challenge, answer and commitment format.
- `socknet/generator.py`, planted rings and innocent controls.
- `socknet/generator_alt.py`, second ring style used to test detector overfit.
- `docs/benchmark.md`, measured before and after miner benchmark.
- `socknet/miner.py`, reference detector.
- `socknet/scoring.py`, precision weighted scoring and duplicate rules.
- `socknet/validator.py`, one full round, chain free.
- `socknet/simulation.py`, honest against copycat against flag everything.
- `socknet/miner_service.py`, stateless commit and reveal logic shared by both miner hosts.
- `neurons/miner.py`, miner HTTP service.
- `api/miner.py`, same miner as a Vercel serverless function.
- `neurons/validator.py`, validator loop and weight setting.
- `tests/test_socknet.py`, scoring and cheat tests.
- `site/`, static proof page with judge path, logo and favicon. Live at https://socknet.vercel.app, or serve locally with `python3 -m http.server -d site`.
- `docs/submission.md`, hackathon submission pack draft.
- `docs/testnet.md`, wallet, faucet and subnet creation steps.

Built for the Bittensor Global Hackathon, Track 1, Build a Subnet.
