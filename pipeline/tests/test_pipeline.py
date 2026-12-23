"""Unit tests for the pipeline. Run from pipeline/: python3 -m unittest discover -s tests -t ."""
import itertools
import json
import os
import shutil
import tempfile
import unittest

import numpy as np

from arbiter import logic, meaning, moves, rules_ftca, simulate

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(HERE, "..", "examples", "sample-case", "case-frame.json")


def ctx(**kw):
    c = {k: False for k in rules_ftca.INPUTS}
    c.update(kw)
    return c


class Rules(unittest.TestCase):
    def test_transitive_override(self):
        # an exception to an exception also beats the base case (Catala semantics)
        r = rules_ftca.screen(ctx(private_person_analog=True, presented_to_agency=True, independent_duty=True))
        self.assertFalse(r["intentional_tort_bar"])
        self.assertEqual(r["decided_by"]["intentional_tort_bar"], "IT2")

    def test_berkovitz(self):
        base = dict(private_person_analog=True, presented_to_agency=True, conduct_involves_judgment=True, judgment_policy_grounded=True)
        self.assertTrue(rules_ftca.screen(ctx(**base))["discretionary_bar"])
        self.assertFalse(rules_ftca.screen(ctx(directive_prescribes_course=True, **base))["discretionary_bar"])
        self.assertEqual(rules_ftca.screen(ctx(**base))["fell_on"], "discretionary function")

    def test_exhaustion_first(self):
        self.assertEqual(rules_ftca.screen(ctx(private_person_analog=True))["fell_on"], "exhaustion")

    def test_vector_mirror_matches_rule_engine(self):
        for combo in itertools.product([False, True], repeat=len(rules_ftca.INPUTS)):
            c = dict(zip(rules_ftca.INPUTS, combo))
            s = rules_ftca.screen(c)
            v = simulate.screen_vec({k: np.array([x]) for k, x in c.items()})
            for k in ("cognizable", "discretionary_bar", "intentional_tort_bar", "survives"):
                self.assertEqual(bool(v[k][0]), s[k], (k, combo))

    def test_conflict_detected(self):
        rs = [logic.Rule("A", "", lambda c: True, lambda c: 1), logic.Rule("B", "", lambda c: True, lambda c: 2)]
        with self.assertRaises(logic.Conflict):
            logic.resolve(rs, {})

    def test_recovery_cap(self):
        self.assertEqual(rules_ftca.recovery(1200000, 0.75, 750000)["recoverable"], 750000)
        self.assertEqual(rules_ftca.recovery(1200000, 0.75, 750000, newly_discovered=True)["recoverable"], 900000)
        self.assertEqual(rules_ftca.recovery(100000, 0.5, 750000)["recoverable"], 50000)


class Meaning(unittest.TestCase):
    def test_parse_turns(self):
        t = "A\nhello there friend.\n\nB\nyes indeed.\nA\nmore words here."
        turns = meaning.parse_turns(t, ["A", "B"])
        self.assertEqual([w for w, _ in turns], ["A", "B", "A"])
        self.assertIn("more words", meaning.speaker_text(turns, "A"))

    def test_straight_thread(self):
        V = np.array([[1.0, 0, 0]] * 5)
        m = meaning.metrics(V)
        self.assertAlmostEqual(m["tortuosity"], 1.0)
        self.assertAlmostEqual(m["max_dev"], 0.0)

    def test_vector_axes(self):
        v = meaning.vector("The rule says we must protect people from a known threat.")
        self.assertTrue(all(x > 0 for x in v))


class Simulation(unittest.TestCase):
    def setUp(self):
        with open(SAMPLE) as fh:
            self.frame = json.load(fh)

    def test_run_is_deterministic(self):
        a = simulate.run(self.frame, n=3000)
        b = simulate.run(self.frame, n=3000)
        self.assertEqual(a["mean_award"], b["mean_award"])

    def test_zone_width_is_sum_of_costs(self):
        r = simulate.run(self.frame, n=3000)
        self.assertAlmostEqual(r["zone_high"] - r["zone_low"], r["mean_cost_p"] + r["mean_cost_d"], places=6)

    def test_award_never_exceeds_cap(self):
        r = simulate.run(self.frame, n=3000)
        self.assertLessEqual(r["award"].max(), self.frame["amounts"]["sum_certain_sf95"] + 1e-6)

    def test_lanchester_limits(self):
        L = simulate.lanchester({"plaintiff_capacity": 50, "defense_capacity": 150, "plaintiff_effectiveness": 1,
                                 "defense_effectiveness": 1, "bottleneck_share": 0.5})
        self.assertAlmostEqual(L["square_needed"], 9.0)
        self.assertAlmostEqual(L["linear_needed"], 3.0)

    def test_moves_known(self):
        for d in self.frame["anticipated_defense"]:
            moves.lookup(d["move"])


class EndToEnd(unittest.TestCase):
    def test_sample_case_builds(self):
        import run
        out = tempfile.mkdtemp()
        run.main(["--frame", SAMPLE, "--out", out, "--runs", "3000", "--no-pdf"])
        for f in ("arbitration-report.html", "rebuttal-cards.html", "results.json", "images/count_screen.png"):
            self.assertTrue(os.path.exists(os.path.join(out, f)), f)
        with open(os.path.join(out, "arbitration-report.html")) as fh:
            html = fh.read()
        self.assertIn("data:image/png;base64,", html)
        self.assertNotIn('src="images/', html)
        shutil.rmtree(out, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
