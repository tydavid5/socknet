# Socknet submission pack draft

Bittensor Global Hackathon, Track 1, Build a Subnet. Deadline Jan 19, 2027, 16:59 WAT. Registered on HackQuest as tydavid5, solo.

This is a draft pack only. Nothing has been submitted on HackQuest. Updated Dec 31, 2026 with live testnet proof.

## Basics

- Project name: Socknet
- Team name suggestion: Socknet
- Why that team name: it matches the project name, it is short, and this is a solo entry by tydavid5, so a separate team brand would only add confusion.
- Teammates: none, solo entry. If the form asks for usernames, leave the teammate field blank or enter only tydavid5 if the form forces a value. Owner to confirm on the live form.
- Track: Track 1, Build a Subnet
- Testnet NetUID: 825, live and started on Bittensor testnet Dec 30, 2026
- Owner SS58: 5GFGU7VcoHp6AVFLUq5PMNSbypCmk9AuQFDxHym21jp5znVW
- Repo: https://github.com/tydavid5/socknet
- Site and demo: https://socknet.vercel.app
- Miner endpoints: https://socknet-miner.vercel.app (full, UID 1), https://socknet-miner2.vercel.app (wallet_only, UID 2)
- Logo: site/logo.svg, also https://socknet.vercel.app/logo.svg. Owner approved green glossy look Dec 30, 2026. Upload format and size rules still to confirm on live form.
- Demo video file: demo-video/socknet-pitch.mp4, 75 seconds, 1920x1080, pitch motion design. Numbers in video are outdated after recall improvement, honest 0.8750, precision 0.997, recall 0.863 now. Awaiting owner verdict, re-render decision and upload destination. Not uploaded.

## Live testnet proof

Subnet 825 registered block 8775956, started, identity set, validator UID 0 permit true, full miner UID 1, wallet_only miner UID 2. Same medium challenge seed 42 over HTTPS: full miner score 0.9583, 23 true flags, 0 false flags. Wallet only miner score 0.4583, 11 true flags, 0 false flags. Weights proportional to score, 0.6765 and 0.3235, committed extrinsic 8776602-0007.

Split incentive landed, read Dec 31, 2026 block 8777336 after epoch step 8777291. Revealed weights 0.6764693738516485 to UID 1 and 0.32353062614835154 to UID 2. UID 1 incentive 0.6764629587243458, emission 99.847436968 alpha. UID 2 incentive 0.32352178225375755, emission 47.753387002 alpha. Validator dividends 1.0. Both miners earn in proportion to score. Full detail in docs/testnet.md.

Honest endpoint limit: chain stores raw IP 216.198.79.131:443 for both axons, Vercel routes by hostname and TLS SNI, hostname calling works, raw IP alone fails. Dedicated IP host is a spend decision, not done.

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
| Easy | 0.875 / 0.993 / 1.000 | 0.998 | 1.000 | 3 |
| Medium | 0.542 / 0.942 / 1.000 | 0.996 | 0.954 | 5 |
| Hard | 0.583 / 0.856 / 1.000 | 0.997 | 0.863 | 3 |

Local proof, hard difficulty, seed 42, 100 nodes, 4 planted rings, 24 ring members:

| Miner | Score | Weight | True flags | False flags |
| - | - | - | - | - |
| Honest | 0.8750 | 1.0000 | 21 | 0 |
| Copycat | 0.0000 | 0.0000 | 0 | 0 |
| Flag everything | 0.0000 | 0.0000 | 24 | 76 |

The same proof run shows the honest miner missed 3 ring members, with precision 1.0 and recall 0.875. The copycat commitment was invalid, so its score and weight were both zero. The flag everything miner found all 24 ring members and falsely flagged 76 innocent nodes, with precision 0.24 and recall 1.0, and still scored zero.

### Honest limits

- Planted rings prove a miner can detect the patterns the validator plants. Real rings that behave differently will be harder, and the generator must keep evolving. Even on hard planted rounds the reference miner recalls about 86 percent of ring members on average. That is the honest state of the detector, not a staged perfect score.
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

This is already running on Bittensor testnet as NetUID 825, with two competing miners earning incentive in proportion to score, 0.6765 and 0.3235, read on chain Dec 31, 2026. The first users to chase are teams about to run an airdrop, a points programme or a social reward campaign, because that is the moment when fake crowds cost real money and the team already knows it has the problem. The wedge is a small, checkable test. Show the planted ring, show the honest miner, the copycat and the flag everything miner side by side, and let the team see the scores before anyone talks about trust.

From there the path is testnet in public first, with other miners invited to beat the reference detector on harder planted rounds. Every new ring pattern the generator learns makes the next round harder to fake. The longer term product is scoring rounds that reward programmes can run before each campaign, so the check repeats with the campaign instead of ending after one audit. Two trust steps matter before real money is involved. Rounds should be committed on chain before miners answer, so the validator cannot move the truth, and social signals must stay limited to public or consented data.

## Demo video

Built: demo-video/socknet-pitch.mp4, 75 seconds, 1920x1080, pitch motion design, no AI voice, original generated music. Scenes: fake crowd grows, strings collapse into one hand, wallet and social rings, plant commit reveal, honest 0.4583 against copycat 0 and flag everything 0 labelled simulation, false flag 3x, precision 0.996 recall 0.558, live testnet NetUID 825, end card site and repo. Numbers in video are outdated after recall improvement, honest 0.8750, precision 0.997, recall 0.863 now. Awaiting owner verdict, re-render decision and upload destination, YouTube or other host owner chooses. Not uploaded. Storyboard in demo-video/storyboard.md.

Original screen recording script kept below as fallback.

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

- On screen: the seed 42 hard proof table. Honest, score 0.8750, weight 1.0000, 21 true flags, 0 false flags. Copycat, score 0, weight 0. Flag everything, score 0, weight 0, 24 true flags and 76 false flags.
- Narration: "On a hard planted round, the honest miner found 21 of 24 ring members and flagged no innocent. The copycat scored zero because the copied answer did not match its earlier commitment. Flagging everyone also scored zero."

### Shot 5, 1:50 to 2:10, the false flag penalty

- On screen: the scoring rule in plain words, flagging an innocent costs three times what missing a ring member costs, with the hard round averages beside it, precision 0.997 and recall 0.863 across 50 seeds.
- Narration: "Flagging an innocent costs three times what a miss costs. That is why precision stays high and recall is bought down on purpose. On hard rounds the reference miner recalls about 86 percent. That is the honest state, not a staged perfect score."

### Shot 6, 2:10 to 2:30, the proof page

- On screen: the proof page reading the proof data, showing seed 42, hard difficulty, 100 nodes, 4 rings, 24 members, and the three miner results with weights.
- Narration: "Every number here comes from a proof file anyone can rerun locally. No chain and no wallet are needed for the core, so a judge can check the mechanism before trusting it."

### Shot 7, 2:30 to 2:45, close and limits

- On screen: the honest limits in short lines, planted patterns only, careful operators can still look innocent, validator is a trust point in version one, testnet first.
- Narration: "Socknet raises the cost of faking a crowd. It does not make it impossible. Testnet first, no real funds, until the mechanism has run in public and survived other miners."

## Screenshots

Ready files in site/screenshots, green glossy site, click tested desktop and phone:
- desktop-top.png, hero, logo, headline, flagged rings feed
- desktop-judge.png, judge path plant commit reveal scores
- desktop-full.png, full page
- phone-top.png, phone hero
- phone-judge.png, phone judge path
- phone-full.png, phone full page
Screenshots are gitignored locally, upload from local files at submission. Owner to pick final set. No mnemonic or private detail in any shot.

Original capture list kept below.

1. Planted round view. Must show 100 nodes, 4 planted rings and 24 ring members, with innocent controls visibly mixed in and at least one decoy innocent sharing a popular exchange funder.
2. Detection view. Must show the signals used for one cluster, funding source, timing, amounts and shared counterparties for wallets, or posting times and text similarity for social accounts, so a judge can see that one signal alone does not convict.
3. Commitment view. Must show a miner hash commitment being sent before the reveal, and the reveal being checked against that commitment.
4. Three miner proof view. Must show honest, copycat and flag everything side by side with score, weight, true flags and false flags from the seed 42 hard run.
5. False flag penalty view. Must show the rule that flagging an innocent costs three times a miss, plus the hard difficulty averages, precision 0.997 and recall 0.863 across 50 seeds.
6. Proof page view. Must show the proof page reading the proof data, with seed, difficulty, node count, ring count and weights visible in one frame.
7. Testnet view: subnet 825 is live, validator UID 0, miners UID 1 and 2, split incentive proof in docs/testnet.md and README. Capture chain or docs proof frame before submission if form allows extra screenshot.

## Other information for organizers, draft

Socknet is a solo entry built for Track 1. The core mechanism runs locally with no chain and no wallet, so judges can rerun the proof and the tests directly from the repo. The reference miner is deliberately conservative. It misses weak ring members when signals do not agree, because a false flag harms an innocent user and costs three times a miss in scoring. Live on Bittensor testnet as NetUID 825 with validator UID 0 and two miners earning split incentive by score, read on chain Dec 31, 2026. Testnet first, no real funds.

## Submission checklist

| Form field | Status | Value or next step |
| - | - | - |
| Team Name | Draft | Socknet, suggested in this pack, owner to confirm |
| Teammates | Draft | None, solo entry as tydavid5, owner to confirm how the live form wants this filled |
| Project Name | Ready | Socknet |
| Project Logo | Ready, confirm upload rules | site/logo.svg, green glossy approved, live at socknet.vercel.app/logo.svg |
| Project Description | Draft | Full description in this pack, owner to approve final wording |
| Track | Ready | Track 1, Build a Subnet |
| Sector | OWNER INPUT NEEDED | Suggested identity and security, exact dropdown options unknown until read live, owner must verify |
| Project Github Link | https://github.com/tydavid5/socknet | Public repo, pushed Dec 30, 2026 |
| Demo Video | OWNER VERDICT NEEDED | demo-video/socknet-pitch.mp4 75s built, awaiting owner approval and upload destination |
| Project Website | Ready | https://socknet.vercel.app |
| Demo Link | Ready | https://socknet.vercel.app |
| Screenshots | Ready, owner pick | site/screenshots desktop and phone top, judge, full |
| Testnet NetUID, Track 1 only | Ready | 825 |
| Bittensor wallet address SS58 | Ready | 5GFGU7VcoHp6AVFLUq5PMNSbypCmk9AuQFDxHym21jp5znVW |
| Target users, market size and competitive landscape, within 100 words | Draft | 92 word answer in this pack, owner to approve |
| How did you discover this hackathon | OWNER INPUT NEEDED | Placeholder only in this pack, owner must write this himself |
| Other information for organizers | Draft | Draft text in this pack, owner to approve |

## Fields still needing owner input

- Sector, exact dropdown options unknown until read live, suggested identity and security then infrastructure
- Team name, suggested Socknet, owner confirm, and teammates field handling for solo tydavid5
- How did you discover this hackathon, owner words only, do not guess
- Demo video verdict on demo-video/socknet-pitch.mp4 and upload destination
- Final approval of project description, 92 word target answer, pitch summary, screenshots pick, other information text, logo upload format

## Prize and judging verification, Dec 31, 2026

Official HackQuest page https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon, crawled Dec 30, 2026 23:56 UTC, verified: dates Nov 27, 2026 to Jan 19, 2027, deadlines UTC+8, $17,000 total pool, top three Build a Subnet teams fast track consideration for Bitstarter incubation subject to assessment, submission needs overview and track, open source repo and prototype, demo video, Track 1 live testnet NetUID, short pitch or written go to market summary. Roster lock Jan 19, 2027 11:59PM UTC+8, which is 16:59 WAT. Prize payout on chain USDC within 30 days of winner announcement, KYC and sanctions checks.

Overall judging criteria verified on official page: market relevance and commercial potential 15 percent, incentive mechanism design 30 percent, suitability for Bittensor 10 percent, technical execution 25 percent, scalability and economic sustainability 10 percent, go to market strategy 10 percent. Page note says track specific criteria are on the Judging page. That track specific page was not accessible in fetched text, so track specific wording is unverified.

Prize split: official page fetched text shows $17,000 total only, no per track split. Secondary sources consistently report Build a Subnet $11,000, 1st $7,000, 2nd $2,000, 3rd $1,000, plus 10 community prizes of $100, Tools $3,000, Apps $3,000. Sources checked Dec 31, 2026: taodaily.io Federation launch article, dapp.ing hackathon listing. Mark split as reported consistently, unverified on official page text. Verify on live HackQuest prize or judging tab before relying on it.
