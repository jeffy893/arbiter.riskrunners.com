# Grand Arbiter pipeline

Two reports from one session, each runnable on its own:

1. **Event Horizon report.** A person's decision point and the risk factors around it, analyzed with ISO 31010 and Street-Fighting Mathematics techniques (bow tie, Markov, Monte Carlo, decision tree, LOPA, Ishikawa, Pareto, cost/benefit, cross impact, game theory).
2. **Arbitration report** and **rebuttal cards.** For a dispute: FTCA rules in Catala, a simulation of both sides, a settlement zone, and one card per expected defense move. It reads the Event Horizon results for breach, causation and damages.

The pipeline is public. Case data is not. Keep each transcript and its frames in a private folder and point the pipeline at it; outputs are written there.

## Start with the questions

The reports are only as good as what the session collects. [`QUESTIONS.md`](QUESTIONS.md) lists what the listener should ask, for the Event Horizon and for the arbitration (claimant, respondent, both), and which frame field each answer feeds.

## Run

```bash
# both reports, in order, from one case folder
python3 pipeline/run_all.py --dir /private/case-folder --logo /path/to/logo.png

# or each on its own
python3 pipeline/run_event_horizon.py --frame /private/case-folder/event-horizon.json
python3 pipeline/run.py --frame /private/case-folder/case-frame.json

# the fictional sample
cp -r pipeline/examples/sample-case /tmp/sample && python3 pipeline/run_all.py --dir /tmp/sample
```

A case folder holds:

| File | Written by | What it is |
|---|---|---|
| transcript (`.txt`) | the session | Speaker turns, one speaker name per line before each turn |
| `event-horizon.json` | the analyst, from the transcript | Decision point, facts with sources, 3zen, and 3 to 5 technique specs |
| `case-frame.json` | the analyst, from the transcript and the Event Horizon results | Parties, counts, typed unknowns, costs, defense moves; `event_horizon_link` names the techniques that feed it |

Outputs, next to the frames:

| File | What it is |
|---|---|
| `event-horizon-report.html`, `.pdf` | The Event Horizon report |
| `event-horizon-results.json` | Its numbers, read by the arbitration |
| `arbitration-report.html`, `.pdf` | The arbitration report |
| `rebuttal-cards.html`, `.pdf` | One card per anticipated defense move |
| `results.json`, `images/` | Numbers and charts (charts are also embedded in the HTML) |

Requirements: Python 3.9+, numpy, matplotlib (with Pillow), weasyprint for PDFs. Catala only for the conformance test.

## What the reports look like

Fictional sample case. Rebuild these with `python3 pipeline/tools/make_readme_images.py`.

**Event Horizon: a bow tie.** Threats on the left, the top event in the middle, consequences on the right. Each barrier is marked held, failed or unknown, and whether a rule required it.

![Bow tie from the sample Event Horizon report](../docs/images/bow-tie-example.png)

**Event Horizon report.**

![Event Horizon report pages](../docs/images/event-horizon-report-example.png)

**Arbitration report.** The valid-case answer, what the Event Horizon contributed, which counts survive the rules, and the settlement zone.

![Arbitration report pages](../docs/images/arbitration-report-example.png)

## How the Event Horizon feeds the arbitration

`arbiter/bridge.py` turns three Event Horizon results into arbitration inputs, and the arbitration report prints each formula:

| Arbitration input | Event Horizon technique | Formula |
|---|---|---|
| Breach proven | Bow tie | Required barriers that failed, weighted by evidence (document 0.9, stated 0.6, inferred 0.35), discounted for shared causes: `1 - (1 - mean)^(n / (1 + rho (n - 1)))` |
| Causation proven | Markov, run as things went and with controls working | `(P(harm) - P(harm with controls)) / P(harm)`, times the share of the claimed harm the modeled pathway covers |
| Damages | Monte Carlo | Its components become the damages model unchanged |

## Stages and files

| Stage | File | What it does |
|---|---|---|
| Questions | `QUESTIONS.md` | What to ask, and which field each answer feeds |
| Event Horizon | `eventhorizon/techniques.py`, `eventhorizon/report.py`, `run_event_horizon.py` | Compute and chart each technique; build the report and `event-horizon-results.json` |
| Shared | `reportkit/kit.py`, `reportkit/dist.py` | Report style, image embedding, PDF; distribution specs used by both reports |
| Bridge | `arbiter/bridge.py` | Event Horizon results to arbitration inputs, with provenance |
| P2 Law to code | `catala/ftca.catala_en`, `arbiter/rules_ftca.py`, `arbiter/logic.py` | FTCA screening and recovery rules in Catala, with an executable Python mirror |
| P3 Meaning space | `arbiter/meaning.py` | Thread of intent on logos, pathos and ethos |
| P4 Moves | `arbiter/moves.py` | Statecraft moves with legal analogues |
| P5 Simulation | `arbiter/simulate.py` | Monte Carlo over the typed unknowns, damages, fault split, cap, settlement zone, sensitivity, Lanchester attrition |
| P6, P7 Report | `arbiter/charts.py`, `arbiter/report.py`, `run.py` | Arbitration report and rebuttal cards |
| End to end | `run_all.py` | Event Horizon, then arbitration |

## Catala

`catala/ftca.catala_en` is the authoritative rule text: 28 U.S.C. 1346(b), 2675(a), 2680(a) with the Berkovitz two-part test, 2680(h) with the Sheridan independent-duty exception, 2674, 2675(b), and apportionment where state law makes liability several. State-specific rules are listed in each case frame (`state_rules`). Status: DRAFT, not reviewed by an attorney.

```bash
brew install opam ninja pkgconf
opam init -y --bare && opam switch create catala 5.2.0
opam install -y --switch=catala catala          # catala and clerk 1.3.x
eval $(opam env --switch=catala)
cd pipeline/catala && clerk run ftca.catala_en -s TestDirectiveDefeatsDiscretion
```

`tests/test_catala_conformance.py` evaluates all 128 combinations of the screening inputs, plus a grid of recovery inputs, in Catala and checks `rules_ftca.py` agrees.

## Tests

```bash
cd pipeline && python3 -m unittest discover -s tests -t .
```

## Limits

Every probability in a frame is a placeholder until it is replaced with evidence; reports badge them `INFERRED`, or `EVENT HORIZON` when the bridge supplied them. The bridge formulas are simple on purpose and should be calibrated against outcomes. The meaning-space lexicon is a keyword first pass. Nothing here is legal, tax or financial advice.
