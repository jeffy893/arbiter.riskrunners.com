# The Grand Arbiter
Site: https://arbiter.riskrunners.com

A method and an open-source pipeline for settling disputes out of court. It has two services that run in order:

1. **Event Horizon report.** A person describes a decision point and the risk factors around it. ISO 31010 and Street-Fighting Mathematics techniques map it: what could happen, which barriers should hold, what it would cost.
2. **Arbitration report.** When the decision point is a dispute: law turned into code (Catala and predicate calculus), the two sides simulated with statecraft moves and agent-based models, a meaning-space trace of each side's story, and a settlement zone. It reads the Event Horizon results for breach, causation and damages.

## Start here: the pipeline

[`pipeline/`](pipeline/) runs both reports from one session, or either one alone. Begin with [`pipeline/QUESTIONS.md`](pipeline/QUESTIONS.md), the questions to ask while the person talks, then [`pipeline/README.md`](pipeline/README.md).

```bash
cp -r pipeline/examples/sample-case /tmp/sample
python3 pipeline/run_all.py --dir /tmp/sample
```

![Bow tie from the sample Event Horizon report](docs/images/bow-tie-example.png)

![Arbitration report pages from the sample case](docs/images/arbitration-report-example.png)

The sample case is fictional. Real transcripts and frames stay in private folders outside this repo.

## The site

Open `index.html` in a browser. No build step, no server, no external library, nothing uploaded. `node test.js` checks the site's model code.

## Files

- `.kiro/context.md`: the methodology. An AI assistant should read it first. If `.kiro/local.md` exists it holds the operator's private paths; it is ignored by git (template: `.kiro/local.example.md`).
- `pipeline/`: the Event Horizon and Arbitration pipeline, Catala rules, tests, and a fictional sample case.
- `docs/images/`: README images, rebuilt by `pipeline/tools/make_readme_images.py`.
- `index.html`, `style.css`, `js/core.js`, `js/ui.js`: the research-agenda site.
- `2026-12-21_Grand-Arbiter.txt`: the recording the method started from.
- `Begin_With_The_End_In_Mind.pdf` and `.txt`: the 2018 paper behind the meaning-space trace (equations and figures need the PDF).
- `arbiter-logo.*`, `arbiter-icon.*`, `favicon.png`, `apple-touch-icon.png`: icons and link preview image.

## Limits

Every number on the site is synthetic or a placeholder. The pipeline's legal rules are a draft that no attorney has reviewed. Nothing here is legal, tax or financial advice.

A Risk Runners project under Integral Mass.

## License

GNU Affero General Public License v3.0. See `LICENSE`.
