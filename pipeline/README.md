# Grand Arbiter pipeline

Turns a case frame and a session transcript into an arbitration report family: a full report and a set of rebuttal cards, each as HTML (images embedded) and PDF. It implements stages P1 to P7 of the methodology in `../.kiro/context.md`.

The pipeline is public. Case data is not. Keep each transcript and its `case-frame.json` in a private folder and point the pipeline at it. Outputs are written next to the frame unless you pass `--out`.

## Run

```bash
python3 pipeline/run.py --frame /private/path/case-frame.json --logo /path/to/logo.png
python3 pipeline/run.py --frame pipeline/examples/sample-case/case-frame.json --out /tmp/sample --no-pdf
```

Outputs:

| File | What it is |
|---|---|
| `arbitration-report.html`, `.pdf` | The full report: valid-case answer, rules, meaning space, moves, Lanchester attrition, damages and settlement zone, sensitivity, coverage test |
| `rebuttal-cards.html`, `.pdf` | One card per anticipated defense move: what they say, the answer, what to bring, what to concede and why |
| `images/*.png` | Charts, also embedded in the HTML as base64 |
| `results.json` | The numbers behind the report |

Requirements: Python 3.9+, `numpy`, `matplotlib` (with Pillow), and `weasyprint` for PDFs. Catala is needed only for the conformance test.

## Stages and files

| Stage | File | What it does |
|---|---|---|
| P1 Case frame | `examples/sample-case/case-frame.json` (shape) | Parties, timeline, end in mind, counts, typed unknowns with probabilities, costs, anticipated defense moves. Written by the analyst from the transcript |
| P2 Law to code | `catala/ftca.catala_en`, `arbiter/rules_ftca.py`, `arbiter/logic.py` | FTCA screening and recovery rules in Catala, with an executable Python mirror |
| P3 Meaning space | `arbiter/meaning.py` | Thread of intent on logos, pathos and ethos from the client's own sentences |
| P4 Moves | `arbiter/moves.py` | Statecraft moves (IDEA/GDELT codes, Goldstein scores) with legal analogues |
| P5 Simulation | `arbiter/simulate.py` | Monte Carlo over the typed unknowns, the echo of dismissed counts, damages, fault split, cap, settlement zone, sensitivity, Lanchester attrition |
| P6, P7 Report | `arbiter/charts.py`, `arbiter/report.py` | Charts and the HTML/PDF family |

## Catala

`catala/ftca.catala_en` is the authoritative rule text. It encodes 28 U.S.C. 1346(b), 2675(a), 2680(a) with the Berkovitz two-part test, 2680(h) with the Sheridan independent-duty exception, 2674, 2675(b), and apportionment where state law makes liability several. State-specific rules are listed in each case frame (`state_rules`), not in the public code. Status: DRAFT, not reviewed by an attorney.

Install and run (macOS):

```bash
brew install opam ninja pkgconf
opam init -y --bare && opam switch create catala 5.2.0
opam install -y --switch=catala catala          # installs catala and clerk 1.3.x
eval $(opam env --switch=catala)
cd pipeline/catala && clerk run ftca.catala_en -s TestDirectiveDefeatsDiscretion
```

The Python mirror must agree with Catala. `tests/test_catala_conformance.py` evaluates all 128 combinations of the screening inputs, plus a grid of recovery inputs, in Catala and compares the results with `rules_ftca.py`.

## Tests

```bash
cd pipeline && python3 -m unittest discover -s tests -t .
```

## Limits

Every probability in a case frame is a placeholder until it is replaced with evidence; the report badges them `INFERRED`. The keyword lexicon in `meaning.py` is a transparent first pass; LinguaLint's semantic primes are the planned replacement. Nothing here is legal advice.
