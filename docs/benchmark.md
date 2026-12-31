# Miner benchmark, recall improvement

Measured Dec 31, 2026. 50 seeds per difficulty, 100 nodes and
24 ring members per round, reference miner, false flag cost 3x.
Precision below is aggregate, total true flags over total flags.
Recall and score are per seed averages. Seeds 0 to 49 are the
tuning set. Seeds 1000 to 1049 were held out and only measured
after the design was chosen, to check the tuning did not overfit
the tuning seeds.

## What changed

Diagnosis first: on hard rounds the old miner found 560 of 600
social ring members but only 109 of 600 wallet ring members.
Wallet signals were underweighted, and rarity was decided by id
prefixes such as exchange or peer-popular, which breaks the moment
popular identifiers are opaque.

1. Rarity now comes from frequency in the round. A funder shared
   by at most 8 nodes, a counterparty or text shingle shared by
   at most 6, counts as rare. Anything more common is a popular
   exchange, popular peer or trending phrase and counts for little.
2. A shared rare counterparty or followee is weighted as the
   strongest single signal, because innocents share popular peers,
   not rare ones.
3. Edges without a rare identifier link must clear a higher bar,
   4.2 instead of 3.2. That is what stops funder only decoys and
   trending text decoys while letting corroborated weak members in.
4. Cluster expansion requires a rare identifier link into the
   cluster, plus three moderate links or a top three link
   aggregate of at least 5.0.
5. Timing and amount signals widened slightly, timing credit to
   450 minutes, amount tolerance 12 percent with a 0.5 match
   fraction. On their own these raised false flags. Behind the
   rare identifier gate they raise recall at no precision cost.

Rejected during the sweep, measured and dropped: two family edges
at low thresholds, which merged decoys into giant clusters.
Expansion with two links and no rare identifier gate, which
raised hard recall but cut precision below 0.99. Loose amount
matching without the gate, which flagged innocents whose amounts
sit near common round values.

## Main generator, before and after, seeds 0 to 49

| Difficulty | Score avg before | Score avg after | Precision before | Precision after | Recall before | Recall after | False flags before | False flags after |
|---|---|---|---|---|---|---|---|---|
| Easy | 0.978 | 0.993 | 0.993 | 0.998 | 1.000 | 1.000 | 9 | 3 |
| Medium | 0.847 | 0.942 | 0.994 | 0.996 | 0.862 | 0.954 | 6 | 5 |
| Hard | 0.550 | 0.856 | 0.996 | 0.997 | 0.558 | 0.863 | 3 | 3 |

Hard score range after: 0.583 to 1.000. Hard precision stays
above the 0.99 floor with the same 3 false flags in 50 rounds,
while recall rises from 0.558 to 0.863.

## Held out seeds 1000 to 1049, after only

| Difficulty | Score avg | Precision | Recall | False flags |
|---|---|---|---|---|
| Easy | 0.995 | 0.998 | 1.000 | 2 |
| Medium | 0.929 | 0.993 | 0.949 | 8 |
| Hard | 0.867 | 0.999 | 0.869 | 1 |

Held out hard numbers match the tuning set, so the gain is the
design, not seed fitting.

## Second generator style, overfit check

`socknet/generator_alt.py` builds rings the other way round.
Wallet rings are chain funded with no shared funder, a wider
counterparty pool and wider timing. Social rings have unique
signup sources, weaker text overlap and a wider follow pool.
Popular funders, peers and trending shingles are opaque ids.
Only frequency marks them as popular.

| Seeds | Miner | Score avg | Precision | Recall | False flags |
|---|---|---|---|---|---|
| 0 to 49 | Before | 0.258 | 0.799 | 0.584 | 176 |
| 0 to 49 | After | 0.682 | 0.999 | 0.685 | 1 |
| 1000 to 1049 | Before | 0.236 | 0.774 | 0.571 | 200 |
| 1000 to 1049 | After | 0.682 | 0.992 | 0.699 | 7 |

The old miner collapsed on this style because its rarity rules
read id prefixes. The new miner holds precision above 0.99 and
recalls about 69 percent. Alt rounds are still harder than main
hard rounds, which is the honest state: a differently built ring
is partly missed, never mass flagged.

## Cheat checks, unchanged

Local simulation, hard, seed 42: honest score 0.875, 21 true
flags, 0 false flags, weight 1.0. Copycat 0.0000, commitment
invalid. Flag everything 0.0000, 24 true flags, 76 false flags,
precision 0.24. False flag penalty stays 3x in scoring.

## Site numbers

Site proof numbers updated Dec 31, 2026 to hard precision 0.997, hard recall 0.863, hard score avg 0.856, seed 42 honest 0.875 with 21 true flags and 0 false flags.
