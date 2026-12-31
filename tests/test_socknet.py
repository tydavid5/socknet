import unittest

from socknet.generator import DIFFICULTY, generate_challenge
from socknet.generator_alt import generate_alt_challenge
from socknet.miner import detect, is_edge, pair_score
from socknet.miner_service import (
    challenge_from_reveal_body,
    commit_payload,
    derive_salt,
    reveal_payload,
)
from socknet.protocol import Answer, Challenge, Node, commitment_for, verify_commitment
from socknet.scoring import apply_duplicate_rules, score_answer, weights_from_scores
from socknet.simulation import run_simulation
from socknet.validator import Round


class TestGenerator(unittest.TestCase):
    def test_counts_and_truth(self):
        challenge, truth = generate_challenge(seed=7)
        self.assertEqual(len(challenge.nodes), 100)
        self.assertEqual(len(truth), 4)
        self.assertEqual(sum(len(r) for r in truth), 24)

    def test_deterministic(self):
        a, _ = generate_challenge(seed=7)
        b, _ = generate_challenge(seed=7)
        self.assertEqual(a.to_json(), b.to_json())

    def test_challenge_round_trip(self):
        challenge, _ = generate_challenge(seed=3)
        restored = Challenge.from_json(challenge.to_json())
        self.assertEqual(len(restored.nodes), len(challenge.nodes))

    def test_difficulty_levels_exist_and_reject_unknown(self):
        self.assertEqual(set(DIFFICULTY), {"easy", "medium", "hard"})
        for diff in DIFFICULTY:
            challenge, truth = generate_challenge(seed=11, difficulty=diff)
            self.assertEqual(len(challenge.nodes), 100)
            self.assertEqual(sum(len(r) for r in truth), 24)
        with self.assertRaises(ValueError):
            generate_challenge(seed=11, difficulty="impossible")

    def test_ids_do_not_leak_ring_membership(self):
        challenge, truth = generate_challenge(seed=11, difficulty="hard")
        members = set().union(*truth)
        for node in challenge.nodes:
            self.assertTrue(node.node_id.startswith("n-"))
            self.assertNotIn("ring", node.funder)
        self.assertEqual(len(members), 24)

    def test_hard_rings_are_messier_than_easy(self):
        def spread(diff):
            challenge, truth = generate_challenge(seed=11, difficulty=diff)
            by_id = {n.node_id: n for n in challenge.nodes}
            return sum(max(by_id[m].first_seen for m in ring)
                       - min(by_id[m].first_seen for m in ring)
                       for ring in truth)
        self.assertGreater(spread("hard"), spread("easy"))


class TestMiner(unittest.TestCase):
    def test_honest_miner_finds_easy_rings_cleanly(self):
        for seed in (1, 42, 99, 1234):
            challenge, truth = generate_challenge(seed=seed, difficulty="easy")
            result = score_answer(detect(challenge), truth)
            self.assertGreaterEqual(result["score"], 0.85, f"seed {seed}: {result}")
            self.assertGreaterEqual(result["precision"], 0.9, f"seed {seed}: {result}")

    def test_hard_is_credible_not_perfect(self):
        # Measured 50 seeds hard: score avg 0.856, precision 0.997,
        # recall 0.863. Strong but not staged perfect, and precision
        # is the property that must never regress, because a false
        # flag costs three times a miss.
        scores, recalls, tp, fp = [], [], 0, 0
        for seed in range(50):
            challenge, truth = generate_challenge(seed=seed, difficulty="hard")
            result = score_answer(detect(challenge), truth)
            scores.append(result["score"])
            recalls.append(result["recall"])
            tp += result["true_positives"]
            fp += result["false_positives"]
        self.assertLess(sum(scores) / len(scores), 0.95)
        self.assertGreater(sum(scores) / len(scores), 0.7)
        self.assertGreater(sum(recalls) / len(recalls), 0.75)
        self.assertGreaterEqual(tp / (tp + fp), 0.99)

    def test_second_generator_style_not_overfit(self):
        # Alt style: chain funded wallets, unique signup sources,
        # opaque popular identifiers. Rarity must come from
        # frequency in the round, not from id names. Measured
        # 50 seeds: score avg 0.682, precision 0.999, recall 0.685.
        scores, recalls, tp, fp = [], [], 0, 0
        for seed in range(50):
            challenge, truth = generate_alt_challenge(seed=seed)
            self.assertEqual(len(challenge.nodes), 100)
            self.assertEqual(sum(len(r) for r in truth), 24)
            result = score_answer(detect(challenge), truth)
            scores.append(result["score"])
            recalls.append(result["recall"])
            tp += result["true_positives"]
            fp += result["false_positives"]
        self.assertGreater(sum(scores) / len(scores), 0.5)
        self.assertGreater(sum(recalls) / len(recalls), 0.55)
        self.assertGreaterEqual(tp / (tp + fp), 0.99)

    def test_decoy_sharing_only_ring_funder_is_not_an_edge(self):
        ring_member = Node(node_id="a", kind="wallet", funder="f-x",
                           first_seen=100, amounts=[1.0, 1.0, 1.0],
                           counterparties=["p1", "p2", "p3"])
        decoy = Node(node_id="b", kind="wallet", funder="f-x",
                     first_seen=5000, amounts=[7.7, 3.3, 8.8],
                     counterparties=["p7", "p8", "p9"])
        self.assertFalse(is_edge(ring_member, decoy))

    def test_trending_decoys_are_not_an_edge(self):
        # Same trending text, same post times, different follow graph.
        a = Node(node_id="a", kind="social", funder="f-a", first_seen=100,
                 counterparties=["p1", "p2", "p3"],
                 text_shingles=[f"trend-{i}" for i in range(5)],
                 post_times=[1000, 1180, 1360, 1540])
        b = Node(node_id="b", kind="social", funder="f-b", first_seen=4000,
                 counterparties=["p7", "p8", "p9"],
                 text_shingles=[f"trend-{i}" for i in range(5)],
                 post_times=[1002, 1181, 1363, 1541])
        self.assertFalse(is_edge(a, b))


class TestScoring(unittest.TestCase):
    def setUp(self):
        self.truth = [{"a", "b", "c", "d"}]

    def test_perfect_answer(self):
        self.assertEqual(score_answer(Answer([["a", "b", "c", "d"]]), self.truth)["score"], 1.0)

    def test_empty_answer_scores_zero(self):
        self.assertEqual(score_answer(Answer([]), self.truth)["score"], 0.0)

    def test_small_cluster_ignored(self):
        self.assertEqual(score_answer(Answer([["a", "b"]]), self.truth)["score"], 0.0)

    def test_false_positive_costs_more_than_miss(self):
        miss = score_answer(Answer([["a", "b", "c"]]), self.truth)["score"]
        false_flag = score_answer(Answer([["a", "b", "c", "d", "x"]]), self.truth)["score"]
        self.assertLess(false_flag, miss)

    def test_flag_everything_scores_zero(self):
        everyone = [f"n{i}" for i in range(96)] + ["a", "b", "c", "d"]
        self.assertEqual(score_answer(Answer([everyone]), self.truth)["score"], 0.0)

    def test_duplicate_exact_scores_zero_for_later(self):
        ans = Answer([["a", "b", "c", "d"]])
        out = apply_duplicate_rules([
            {"miner": "first", "answer": ans, "score": 1.0, "commit_order": 0},
            {"miner": "second", "answer": ans, "score": 1.0, "commit_order": 1},
        ])
        self.assertEqual(out[0]["score"], 1.0)
        self.assertEqual(out[1]["score"], 0.0)

    def test_weights_normalise_and_zero_stays_zero(self):
        self.assertEqual(weights_from_scores({"a": 0.0, "b": 0.0}), {"a": 0.0, "b": 0.0})
        w = weights_from_scores({"a": 1.0, "b": 3.0})
        self.assertAlmostEqual(sum(w.values()), 1.0)
        self.assertAlmostEqual(w["b"], 0.75)


class TestCommitReveal(unittest.TestCase):
    def test_commitment_verifies_and_tamper_fails(self):
        ans = Answer([["a", "b", "c"]])
        commit = commitment_for(ans, "salt", "miner1")
        self.assertTrue(verify_commitment(ans, "salt", "miner1", commit))
        self.assertFalse(verify_commitment(Answer([["x", "y", "z"]]), "salt", "miner1", commit))
        self.assertFalse(verify_commitment(ans, "salt", "miner2", commit))

    def test_copycat_without_commitment_scores_zero(self):
        rnd = Round(seed=42)
        honest = detect(rnd.challenge)
        rnd.commit("honest", commitment_for(honest, "s1", "honest"))
        rnd.reveal("honest", honest, "s1")
        rnd.reveal("copycat", honest, "s1")
        result = rnd.settle()
        self.assertGreater(result["scores"]["honest"], 0.5)
        self.assertEqual(result["scores"]["copycat"], 0.0)


class TestStatelessMinerService(unittest.TestCase):
    def test_commit_reveal_across_fresh_instances(self):
        # No shared state: commit and reveal computed independently
        # from secret plus challenge must still verify and score.
        rnd = Round(seed=42)
        commit = commit_payload("test-secret", "miner1", rnd.challenge)
        rnd.commit("miner1", commit["commitment"])
        reveal = reveal_payload("test-secret", "miner1", rnd.challenge)
        valid = rnd.reveal("miner1", Answer(clusters=reveal["clusters"]), reveal["salt"])
        self.assertTrue(valid)
        self.assertGreater(rnd.settle()["scores"]["miner1"], 0.3)

    def test_salt_depends_on_secret_hotkey_and_challenge(self):
        challenge, _ = generate_challenge(seed=5)
        base = derive_salt("s1", "miner1", challenge)
        self.assertNotEqual(base, derive_salt("s2", "miner1", challenge))
        self.assertNotEqual(base, derive_salt("s1", "miner2", challenge))
        other, _ = generate_challenge(seed=6)
        other.challenge_id = challenge.challenge_id
        self.assertNotEqual(base, derive_salt("s1", "miner1", other))

    def test_wallet_only_strategy_is_weaker_and_labelled(self):
        # Partial detector: ignores social nodes, so on a mixed
        # challenge it scores below full but above zero, and its
        # commit and reveal still verify statelessly.
        rnd = Round(seed=42, difficulty="easy")
        full = score_answer(detect(rnd.challenge), rnd.truth)
        weak_ans = detect(rnd.challenge, strategy="wallet_only")
        weak = score_answer(weak_ans, rnd.truth)
        self.assertGreater(weak["score"], 0.0)
        self.assertLess(weak["score"], full["score"])
        commit = commit_payload("s", "miner2", rnd.challenge, strategy="wallet_only")
        rnd.commit("miner2", commit["commitment"])
        reveal = reveal_payload("s", "miner2", rnd.challenge, strategy="wallet_only")
        self.assertTrue(rnd.reveal("miner2", Answer(clusters=reveal["clusters"]), reveal["salt"]))
        with self.assertRaises(ValueError):
            detect(rnd.challenge, strategy="nope")

    def test_reveal_body_must_carry_challenge(self):
        with self.assertRaises(ValueError):
            challenge_from_reveal_body('{"challenge_id": "round-1"}')


class TestSimulation(unittest.TestCase):
    def test_honest_wins_cheats_zero(self):
        proof = run_simulation(seed=42)
        self.assertEqual(proof["difficulty"], "hard")
        self.assertGreater(proof["detail"]["honest"]["final_score"], 0.3)
        self.assertLess(proof["detail"]["honest"]["final_score"], 1.0)
        self.assertEqual(proof["detail"]["copycat"]["final_score"], 0.0)
        self.assertEqual(proof["detail"]["flagger"]["final_score"], 0.0)
        self.assertEqual(proof["weights"]["honest"], 1.0)


if __name__ == "__main__":
    unittest.main()
