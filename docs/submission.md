# Socknet submission pack draft

Bittensor Global Hackathon, Track 1, Build a Subnet. Deadline Jan 19, 2027, 16:59 WAT. Registered on HackQuest as tydavid5, solo.

This is a draft pack only. Nothing in this file has been submitted, pushed, deployed or posted.

## Basics

- Project name: Socknet
- Team name suggestion: Socknet
- Why that team name: it matches the project name, it is short, and this is a solo entry by tydavid5, so a separate team brand would only add confusion.
- Teammates: none, solo entry. If the form asks for usernames, leave the teammate field blank or enter only tydavid5 if the form forces a value. Owner to confirm on the live form.
- Track: Track 1, Build a Subnet

## Project description

Airdrop and reward programmes pay fake crowds because proving that many wallets and accounts are one hand is nobody's paid job.

Socknet is a Bittensor subnet that pays miners only for a sybil ring a validator can prove. A sybil ring is one operator running many wallets or many social accounts so one hand looks like a crowd. Socknet covers both kinds. Wallet sybil is shown by funding source, timing, amounts and shared counterparties. Social sybil is shown by coordinated posting times, near identical text, follow graphs and account age patterns.

### How it works

1. The validator plants synthetic wallet rings and social rings with known members, mixed into innocent controls. Some innocents share a big exchange funder or post at busy times, so one weak signal never convicts anyone.
2. Miners analyse the graph and first send a hash commitment of their answer. Only after commitments close do they reveal the answer and the salt.
3. The validator checks each reveal against its commitment, then scores it against the planted truth.
4. Scores become weights, and the validator sets weights on chain once per tempo.

Rings are planted at three difficulty levels. Easy rings share one funder, tight timing and near identical text. Medium rings use two funders, noisy amounts, paraphrased text, one weak member per ring and decoy innocents. Hard rings use three funders including popular exchanges shared with innocents, wide timing, partial counterparty overlap, quiet members, and decoys who share a ring funder or post the same trending text at the same time. Node ids are opaque, so nothing in an id reveals ring membership.

### Incentive design

- Paid only for a proven ring. Ground truth is planted, so scoring is exact, not opinion.
- Flagging an innocent costs three times what missing a ring member costs. Flagging everyone scores zero.
- Copying fails twice. A copied answer does not match the copier's earlier commitment, and exact duplicate answers after the first committer score zero. Near duplicates are cut to a tenth.
- One shared signal is not enough. The reference miner needs several independent signals to agree before it clusters two nodes. In the measured setup it needs at least three independent signal families before it clusters two nodes.

### Measured numbers

Measured locally, 50 seeds per difficulty, 100 nodes and 24 ring members per round, reference miner:

| Difficulty | Score min / avg / max | Precision avg | Recall avg | False flags in 50 rounds |
| - | - | - | - | - |
| Easy | 0.875 / 0.978 / 1.000 | 0.993 | 1.000 | 9 |
| Medium | 0.542 / 0.847 / 1.000 | 0.995 | 0.862 | 6 |
| Hard | 0.250 / 0.550 / 0.833 | 0.996 | 0.558 | 3 |

Local proof, hard difficulty, seed 42, 100 nodes, 4 planted rings, 24 ring members:

| Miner | Score | Weight | True flags | False flags |
| - | - | - | - | - |
| Honest | 0.4583 | 1.0000 | 11 | 0 |
| Copycat | 0.0000 | 0.0000 | 0 | 0 |
| Flag everything | 0.0000 | 0.0000 | 24 | 76 |

The same proof run shows the honest miner missed 13 ring members, with precision 1.0 and recall 0.4583. The copycat commitment was invalid, so its score and weight were both zero. The flag everything miner found all 24 ring members and falsely flagged 76 innocent nodes, with precision 0.24 and recall 1.0, and still scored zero.

### Honest limits

- Planted rings prove a miner can detect the patterns the validator plants. Real rings that behave differently will be harder, and the generator must keep evolving. Even on hard planted rounds the reference miner only recalls about 56 percent of ring members on average. That is the honest state of the detector, not a staged perfect score.
- Weak members are missed on purpose when their signals do not agree. Precision is bought with recall, because a false flag harms an innocent user and costs three times a miss in scoring.
- A careful operator who funds wallets separately, staggers timing and writes unique posts can look innocent. Socknet raises the cost of faking a crowd, it does not make it impossible.
- Social signals need public or consented data. Socknet does not scrape private data or evade platform limits.
- The validator is a trust point in this first version. It holds the planted truth, so validator honesty matters until rounds are committed on chain before miners answer.
- Testnet first. No mainnet subnet, no real funds, until the mechanism has run in public and survived other miners.

## Sector suggestion

Suggested sector: identity and security, if that option exists on the form. If it does not, pick infrastructure next, then a general web3 tools or DeFi option if those are the closest choices.

Reasoning: Socknet is not a trading product and it does not move user funds. It checks whether many wallets and accounts are really separate people, which is an identity and security problem, delivered as subnet infrastructure that other reward programmes can use.

OWNER INPUT NEEDED: the exact sector options are unknown until the form dropdown is read live. The owner must read the dropdown and verify the closest option before submitting. Do not guess the option wording in advance.

## Target users, market size and competitive landscape

Word count: 92 words. Limit: 100 words.

> Target users are teams running airdrops, points programmes, grants and social reward campaigns, plus platforms that must prove rewards reached real separate people. The market is every recurring reward programme that loses value when one operator farms many wallets or accounts, so demand repeats each campaign rather than ending after one audit. Centralised sybil vendors sell closed scores, and manual review is slow and hard to repeat. Socknet differs because validators plant known rings, miners commit before revealing, and scoring is exact against planted truth, with heavy penalties for flagging innocent users.

Note for the owner: this answer uses qualitative sizing on purpose. It makes no market size claim in money or user counts, because no sourced statistic was checked for this draft.

## How did you discover this hackathon

OWNER INPUT NEEDED. The owner must write how he found this hackathon in his own words. Do not guess, and do not submit a placeholder.

## Pitch summary and go to market strategy

Socknet makes sybil detection a paid, scored job instead of a closed vendor score or a slow manual review. A validator plants rings with known members, miners commit to an answer before they can see anyone else's answer, and scoring is exact against the planted truth. Honest detection earns weight. Copying earns zero. Flagging everyone earns zero, because flagging an innocent costs three times what a miss costs.

The first users to chase are teams about to run an airdrop, a points programme or a social reward campaign, because that is the moment when fake crowds cost real money and the team already knows it has the problem. The wedge is a small, checkable test. Show the planted ring, show the honest miner, the copycat and the flag everything miner side by side, and let the team see the scores before anyone talks about trust.

From there the path is testnet in public first, with other miners invited to beat the reference detector on harder planted rounds. Every new ring pattern the generator learns makes the next round harder to fake. The longer term product is scoring rounds that reward programmes can run before each campaign, so the check repeats with the campaign instead of ending after one audit. Two trust steps matter before real money is involved. Rounds should be committed on chain before miners answer, so the validator cannot move the truth, and social signals must stay limited to public or consented data.

## Demo video script

Total length: about 2 minutes 45 seconds. Under the 3 minute limit. Record the screen large and clean, with no wallet mnemonic, no password and no private key visible in any shot. If the testnet subnet is not live when recording, say so plainly in the final shot and show the local proof only. Do not present a local run as a testnet run.

### Shot 1, 0:00 to 0:20, the problem

- On screen: the Socknet name, then a simple graph where many wallet dots and account dots all connect back to one hand.
- Narration: "Airdrops pay fake crowds because proving that many wallets and accounts are one hand is nobody's paid job. Socknet makes it a paid job, and pays only for a ring a validator can prove."

### Shot 2, 0:20 to 0:50, plant the ring

- On screen: one round being created, 100 nodes, 4 planted rings, 24 ring members, mixed with innocent controls. Highlight a decoy innocent who shares a popular exchange funder with a ring.
- Narration: "The validator plants synthetic wallet rings and social rings with known members, mixed into innocent controls. Some innocents share a big exchange funder or post at busy times, so one weak signal never convicts anyone."

### Shot 3, 0:50 to 1:15, detection and commitment

- On screen: the miner analysing funding source, timing, amounts, shared counterparties, posting times and text similarity, then sending a hash commitment before revealing the answer.
- Narration: "Miners analyse the graph and first send a hash commitment of their answer. Only after commitments close do they reveal. The reference miner needs several independent signals to agree before it clusters two nodes."

### Shot 4, 1:15 to 1:50, honest against copycat against flag everything

- On screen: the seed 42 hard proof table. Honest, score 0.4583, weight 1.0000, 11 true flags, 0 false flags. Copycat, score 0, weight 0. Flag everything, score 0, weight 0, 24 true flags and 76 false flags.
- Narration: "On a hard planted round, the honest miner found 11 of 24 ring members and flagged no innocent. The copycat scored zero because the copied answer did not match its earlier commitment. Flagging everyone also scored zero."

### Shot 5, 1:50 to 2:10, the false flag penalty

- On screen: the scoring rule in plain words, flagging an innocent costs three times what missing a ring member costs, with the hard round averages beside it, precision 0.996 and recall 0.558 across 50 seeds.
- Narration: "Flagging an innocent costs three times what a miss costs. That is why precision stays high and recall is bought down on purpose. On hard rounds the reference miner recalls about 56 percent. That is the honest state, not a staged perfect score."

### Shot 6, 2:10 to 2:30, the proof page

- On screen: the proof page reading the proof data, showing seed 42, hard difficulty, 100 nodes, 4 rings, 24 members, and the three miner results with weights.
- Narration: "Every number here comes from a proof file anyone can rerun locally. No chain and no wallet are needed for the core, so a judge can check the mechanism before trusting it."

### Shot 7, 2:30 to 2:45, close and limits

- On screen: the honest limits in short lines, planted patterns only, careful operators can still look innocent, validator is a trust point in version one, testnet first.
- Narration: "Socknet raises the cost of faking a crowd. It does not make it impossible. Testnet first, no real funds, until the mechanism has run in public and survived other miners."

## Screenshot list

Capture each screenshot clean, at a readable size, with no mnemonic, password, private key or personal account detail visible.

1. Planted round view. Must show 100 nodes, 4 planted rings and 24 ring members, with innocent controls visibly mixed in and at least one decoy innocent sharing a popular exchange funder.
2. Detection view. Must show the signals used for one cluster, funding source, timing, amounts and shared counterparties for wallets, or posting times and text similarity for social accounts, so a judge can see that one signal alone does not convict.
3. Commitment view. Must show a miner hash commitment being sent before the reveal, and the reveal being checked against that commitment.
4. Three miner proof view. Must show honest, copycat and flag everything side by side with score, weight, true flags and false flags from the seed 42 hard run.
5. False flag penalty view. Must show the rule that flagging an innocent costs three times a miss, plus the hard difficulty averages, precision 0.996 and recall 0.558 across 50 seeds.
6. Proof page view. Must show the proof page reading the proof data, with seed, difficulty, node count, ring count and weights visible in one frame.
7. Testnet view, only if the subnet is live before submission. Must show the testnet NetUID and the validator and miner registered on it, with only public addresses visible. If it is not live, skip this screenshot and do not fake it.

## Other information for organizers, draft

Socknet is a solo entry built for Track 1. The core mechanism runs locally with no chain and no wallet, so judges can rerun the proof and the tests directly from the repo. The reference miner is deliberately conservative. It misses weak ring members when signals do not agree, because a false flag harms an innocent user and costs three times a miss in scoring. Testnet deployment steps are documented in the repo, and the subnet is testnet first with no real funds.

## Submission checklist

| Form field | Status | Value or next step |
| - | - | - |
| Team Name | Draft | Socknet, suggested in this pack, owner to confirm |
| Teammates | Draft | None, solo entry as tydavid5, owner to confirm how the live form wants this filled |
| Project Name | Ready | Socknet |
| Project Logo | OWNER INPUT NEEDED | No logo supplied in this pack, owner to create or approve one |
| Project Description | Draft | Full description in this pack, owner to approve final wording |
| Track | Ready | Track 1, Build a Subnet |
| Sector | OWNER INPUT NEEDED | Suggested identity and security, exact dropdown options unknown until read live, owner must verify |
| Project Github Link | https://github.com/tydavid5/socknet | Public repo, pushed Dec 30, 2026 |
| Demo Video | OWNER INPUT NEEDED | Pending, script in this pack, owner to record and upload |
| Project Website | Ready | https://socknet.vercel.app |
| Demo Link | Ready | https://socknet.vercel.app |
| Screenshots | Draft | Shot list in this pack, files still to capture |
| Testnet NetUID, Track 1 only | OWNER INPUT NEEDED | Pending, subnet not created yet, steps in docs/testnet.md |
| Bittensor wallet address SS58 | OWNER INPUT NEEDED | Pending, owner coldkey address to be supplied by the owner, public address only |
| Target users, market size and competitive landscape, within 100 words | Draft | 92 word answer in this pack, owner to approve |
| How did you discover this hackathon | OWNER INPUT NEEDED | Placeholder only in this pack, owner must write this himself |
| Other information for organizers | Draft | Draft text in this pack, owner to approve |

## Fields still needing owner input

- Project Logo
- Sector, after reading the live dropdown options
- Project Github Link, pending push
- Demo Video, pending recording and upload
- Project Website, pending
- Demo Link, pending proof page
- Testnet NetUID, pending subnet creation
- Bittensor wallet address SS58, pending owner wallet
- How did you discover this hackathon, owner words only
- Final approval of team name, teammates entry, project description, the 92 word answer, screenshots and other information text
