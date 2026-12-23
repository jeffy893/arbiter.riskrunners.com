# The Grand Arbiter: Research Agenda Model
Site: https://arbiter.riskrunners.com

Methodology and interactive companion for a proposed arbitration system: law to code (Catala and predicate calculus), statecraft moves as the bounded move set, agent-based simulation borrowed from NetLogo models, a meaning-space trace from the *Begin With The End In Mind* paper, and a backtest across legal systems.

Status: methodology and a first pipeline for Federal Tort Claims Act cases (`pipeline/`, see `pipeline/README.md`). Case data stays in private folders; only the pipeline and a fictional sample are public.

## Start here: the pipeline
The open-source pipeline in [`pipeline/`](pipeline/) is the starting point for the Grand Arbiter. See [`pipeline/README.md`](pipeline/README.md).

## Run it
Open `index.html` in a browser. No build step, no server, no external library. Nothing is uploaded. Run `node test.js` to check the core code.

## Files
- `.kiro/context.md`: the methodology context file. Load it before implementing the pipeline or adding an arbitration report to `value.integralmass.com`.
- `index.html`, `style.css`: page and styling (shared look with ai.riskrunners.com and health.riskrunners.com).
- `js/core.js`: model code with no DOM (valid-case score, default-logic rules, thread-of-intent metrics, bargaining Monte Carlo, backtest scoring).
- `js/ui.js`: inputs, SVG charts, tables.
- `pipeline/`: Python pipeline and Catala rules that generate the arbitration report family from a case frame and transcript.
- `2026-12-21_Grand-Arbiter.txt`: the source recording transcript.
- `Begin_With_The_End_In_Mind.pdf` and `.txt`: the 2018 paper and its machine-readable conversion (equations and figures need the PDF).
- `arbiter-logo.*`, `arbiter-icon.*`, `favicon.png`, `apple-touch-icon.png`: link preview image and icons.

## Limits
All defaults are synthetic or placeholders. The step 2 rule is fictional. Nothing here is legal advice.

A Risk Runners project under Integral Mass.

## License
GNU Affero General Public License v3.0. See `LICENSE`.
