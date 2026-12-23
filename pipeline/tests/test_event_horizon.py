"""Event Horizon techniques, the bridge to arbitration, and the end-to-end run."""
import json
import os
import shutil
import tempfile
import unittest

import numpy as np

from arbiter import bridge
from eventhorizon import techniques as T
from reportkit import dist

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(HERE, "..", "examples", "sample-case")


class Techniques(unittest.TestCase):
    def test_decision_tree_ev_and_validation(self):
        s = {"options": [{"name": "A", "outcomes": [{"label": "x", "p": 0.5, "value": 10}, {"label": "y", "p": 0.5, "value": 0}]},
                         {"name": "B", "outcomes": [{"label": "z", "p": 1.0, "value": 4}]}]}
        r = T.decision_tree_compute(s)
        self.assertEqual(r["best"], "A")
        self.assertAlmostEqual(r["gap"], 1.0)
        s["options"][0]["outcomes"][0]["p"] = 0.6
        with self.assertRaises(ValueError):
            T.decision_tree_compute(s)

    def test_markov_attributable_fraction(self):
        s = {"states": ["ok", "bad"], "harm_state": "bad", "steps": 1,
             "matrix": [[0.5, 0.5], [0, 1]], "matrix_with_controls": [[0.9, 0.1], [0, 1]]}
        r = T.markov_compute(s)
        self.assertAlmostEqual(r["p_harm"], 0.5)
        self.assertAlmostEqual(r["attributable_fraction"], 0.8)

    def test_markov_rows_must_sum(self):
        with self.assertRaises(ValueError):
            T.markov_compute({"states": ["a", "b"], "matrix": [[0.5, 0.4], [0, 1]]})

    def test_lopa(self):
        r = T.lopa_compute({"initiating_frequency": 0.1, "layers": [{"label": "a", "pfd": 0.1}, {"label": "b", "pfd": 0.1}], "target": 1e-3})
        self.assertAlmostEqual(r["residual"], 1e-3)
        self.assertTrue(r["meets_target"])

    def test_pareto(self):
        r = T.pareto_compute({"items": [{"label": "a", "value": 70}, {"label": "b", "value": 20}, {"label": "c", "value": 10}]})
        self.assertEqual(r["vital_few"], ["a", "b"])

    def test_cba(self):
        r = T.cba_compute({"options": [{"name": "x", "costs": [{"amount": 100}], "benefits": [{"amount": 150}]},
                                       {"name": "y", "costs": [{"amount": 10}], "benefits": [{"amount": 20}]}]})
        self.assertEqual(r["best"], "x")

    def test_game_theory_nash(self):
        r = T.game_theory_compute({"row_player": "R", "col_player": "C", "row_strategies": ["C", "D"], "col_strategies": ["C", "D"],
                                   "row_payoffs": [[3, 0], [5, 1]], "col_payoffs": [[3, 5], [0, 1]]})
        self.assertEqual(r["nash"], [["D", "D"]])

    def test_bow_tie_counts(self):
        r = T.bow_tie_compute({"preventive": [{"label": "a", "required": True, "status": "failed", "evidence": "document"},
                                              {"label": "b", "required": True, "status": "held"}],
                               "reactive": [{"label": "c", "required": False, "status": "failed"}]})
        self.assertEqual((r["required_failed"], r["required"]), (1, 2))

    def test_dist_annuity(self):
        x = dist.sample({"type": "annuity", "monthly": 100, "years": 2, "share": 0.5}, np.random.default_rng(0), 3)
        self.assertTrue(np.allclose(x, 1200))


class Bridge(unittest.TestCase):
    def test_breach_formula(self):
        p, _ = bridge.breach_from_bow_tie({"failed_evidence": ["document", "document"]}, rho=0.0)
        self.assertAlmostEqual(p, 1 - 0.1 ** 2)
        p1, _ = bridge.breach_from_bow_tie({"failed_evidence": ["document", "document"]}, rho=1.0)
        self.assertAlmostEqual(p1, 0.9)
        self.assertAlmostEqual(bridge.breach_from_bow_tie({"failed_evidence": []})[0], 0.05)

    def test_causation_weight(self):
        p, _ = bridge.causation_from_markov({"attributable_fraction": 0.8, "harm_state": "h", "p_harm": 0.5, "p_harm_with_controls": 0.1}, 0.5)
        self.assertAlmostEqual(p, 0.4)


class EndToEnd(unittest.TestCase):
    def test_run_all_links_reports(self):
        import run_all
        d = tempfile.mkdtemp()
        case = os.path.join(d, "case")
        shutil.copytree(SAMPLE, case)
        run_all.main(["--dir", case, "--runs", "3000", "--no-pdf"])
        for f in ("event-horizon-report.html", "event-horizon-results.json", "arbitration-report.html", "rebuttal-cards.html"):
            self.assertTrue(os.path.exists(os.path.join(case, f)), f)
        html = open(os.path.join(case, "arbitration-report.html")).read()
        self.assertIn("What the Event Horizon report contributed", html)
        self.assertIn("EVENT HORIZON", html)
        eh = open(os.path.join(case, "event-horizon-report.html")).read()
        self.assertIn("data:image/png;base64,", eh)
        self.assertNotIn("{", eh.split("Key finding")[1].split("</p>")[0])  # findings fully formatted
        shutil.rmtree(d, ignore_errors=True)

    def test_event_horizon_runs_alone(self):
        import run_event_horizon
        d = tempfile.mkdtemp()
        run_event_horizon.main(["--frame", os.path.join(SAMPLE, "event-horizon.json"), "--out", d, "--no-pdf"])
        r = json.load(open(os.path.join(d, "event-horizon-results.json")))
        self.assertIn("bowtie", r["techniques"])
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
