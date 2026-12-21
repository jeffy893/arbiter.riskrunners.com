# Grand Arbiter: Methodology Context

Status: methodology only. No pipeline code exists yet. This file is the reference to load before implementing anything in `arbiter.riskrunners.com` or before adding an arbitration report to `value.integralmass.com`.

Origin: voice transcript `2026-12-21_Grand-Arbiter.txt` (this folder). Allegory: "The Grand Arbiter", 2025-12-06 (wiki.richards.systems).

---

## 1. What this is

The **Grand Arbiter** is a proposed system that takes a person's account of a dispute (a transcript, as in a Street Math session), turns the applicable law into executable rules, simulates the two sides contesting the case, and returns a report that says how strong the case is and where it would likely settle, so the dispute can be arbitrated out of court.

Scope decisions from the transcript:

- U.S. law first. The long-run test spans legal systems (Sharia, Sanskrit-tradition, Mandarin-language, Russian, European, English common law).
- Output is a new report type in the existing event-horizon pipeline: record speech, hear the scenarios, produce an all-inclusive HTML report. Same family as `value.integralmass.com`.
- This phase produces the methodology and a website. Code comes later.

**Guiding question** (from the transcript, keep it on every report):

> Isn't it nice when your friend says you have a valid case, no matter how petty it is?

Design consequence: the first thing a user gets is an honest, kind, quantified answer to "is my case valid?", before any strategy.

### Extension of the Family Charter

The transcript links this to systematizing the family charter: derive bylaws from the **exclusions of the family's insurance policies**, so family behavior adapts to what coverage actually requires. The same machinery applies: an exclusion is a rule, a bylaw is the behavioral constraint that keeps the family on the covered side of it. See section 6, "Charter mode".

---

## 2. Source map (everything this methodology draws on)

| Input | Path or URL | Used for |
|---|---|---|
| Transcript | `arbiter.riskrunners.com/2026-12-21_Grand-Arbiter.txt` | Requirements |
| Philosophy paper | `arbiter.riskrunners.com/Begin_With_The_End_In_Mind.pdf` (2018, 44 pp.) and machine-readable `Begin_With_The_End_In_Mind.txt` | Thread of Intent, meaning space, system of precedence |
| Event horizon method | `value.integralmass.com/.kiro/context.md` | Intake, 3 prompts, 3zen, technique selection, report rules |
| ISO 31010 screenplays | `street.riskrunners.com` (`screenplay_*.html`) | Technique library |
| Statecraft game | `state.riskrunners.com` (`js/moves.js`, `GAME_DESIGN.md`, `data/IDEA_*.csv`, `data/GDELT_*.csv`, `data/ISO_RISK_DATA_MODEL/`) | Move vocabulary, Goldstein scores, event codes |
| NetLogo work | `battle.riskrunners.com/netlogo/*.nlogo`, `west_point_battle_reenactment_context.md` | Existing agent-based pattern (waypoints, engagements) |
| Report templates | `ai.riskrunners.com`, `health.riskrunners.com` | Website layout, mobile rules |
| Allegory | `wiki.richards.systems/pages/The-Grand-Arbiter_78675969.html` | Test design (competitive cross-comparison) |
| Predicate calculus | `wiki.richards.systems/pages/Predicate-Calculus-for-Responsibility-Index_94044161.html` | Formal rule style, diligence/negligence predicates |
| Family charter | `wiki.richards.systems/pages/2025-10-12-Family-Charter_160497665.html` | Charter mode |
| Semantic engine | `02_lingualint-repo/lingualint` | NSM semantic primes, event codes, sentiment vectors (see 9.1) |
| Catala | https://catala-lang.org, https://github.com/CatalaLang/catala | Law to code |

Note on the PDF: the paper's body text converted cleanly, but equations and the 3-D vector figures did not survive text extraction. Re-read the PDF for those. The paper also contains profanity and a few offensive passages from 2016 to 2018. Do not quote them in reports or on the site.

---

## 3. Core philosophy: begin with the end in mind

Extracted from the paper. These are the author's claims, kept as design principles. Where a claim needs operationalizing, section 9 says so.

1. **Intent has a direction.** Every expression sits on a *thread of intent* (ToI) from the expressor's intent to an end point (the conclusion the speaker wants the listener to reach). The paper models a sentence as a vector in a 7-dimensional meaning space and a passage as a sequence of those vectors.
2. **The straight shot is not the argument.** The sum of the sentence vectors is the shortest path from origin to the end point (the summary). Real persuasion rarely travels it. A lawyer moves a judge or jury along a longer path that deviates from the straight shot and returns. The deviation reveals intent. Distance from the straight line is the measurable quantity.
3. **Order matters to the listener.** Vector addition is order-free, so the end point of a full passage does not depend on order. The listener's path does. The paper says so directly: "timing is everything when arguing ... to appease the logos, pathos, and ethos of a judge." The simulator must therefore model the cumulative path, not only the sum.
4. **Veer types.** At each decision point the cross of the ToI with the sentences so far defines an *intent plane*, treated like a complex plane: the summary vector is the real axis, the *argument* is the angle from it. Named moves: the veer of choice, the orthogonal veer (same goal, different route, e.g. two opposed parties who want the same end), the 180-degree veer (true antithesis), the **step back** (retreat when the ToI heads somewhere undesirable). A recurring archetype is the **corkscrew**.
5. **Logos, pathos, ethos are not separable.** Truth is a combination of the three and cannot be bound by language alone (transcript). This is why a purely logical rule engine is not enough, and why a purely statistical language model is not enough.
6. **Truth is binary per positive statement, but evaluation is retrospective.** The paper's "innocent until proven guilty" reading of implication (a false antecedent makes the implication true) is the reason a hypothesis is never "true", only "not false". Design consequence: report *not-yet-falsified* claims, never certainty.
7. **Significance is set by the hegemonic reference.** Whatever perceptions are used as the yardstick decide what counts as significant. In law this is the **system of precedence** (SOP). The paper lists requirements R1 to R9 for an SOP: a method to establish a clause thread, a method to change it (amendment, deed), a hierarchy of authority (judges), case-based thresholds for how binding or persuasive earlier threads are (double jeopardy, ex post facto), a gamified arena for generating threads, random events that supply use cases, insurance for errors and omissions, discrete-event dynamics and logic chaining, and records of earlier uses with identity management. Treat R1 to R9 as the checklist for each legal system under test.
8. **Phen and omenon.** Raw extracted units ("phen") become meaningful ("omenon") when attached to subjects and concepts, then timestamped into events, then linked into event-impact chains. For a dispute: facts, parties, and claims are omenon; the order and timing of their assertion is the event stream.
9. **Clause threads.** A *clause* is a phen plus an evaluation. A *clause thread* is the sequence of clauses that constitutes an object of precedence. A document of precedence (deed, will, contract, case) is a sample of such threads. The plain-English sentence (subject, verb, object) is the unit of legal argument in the U.S.
10. **Seven-sentence clusters.** The paper treats 7 sentences as the baseline unit that carries who, what, where, when, why. Use this as a chunking heuristic for transcripts, not as a law.

The seven paper categories (order matters, with the paper's training weights): LOGIC, LANGUAGE GLIA, CONCEPT COMPLEMENT, EXISTENCE, EXPRESSION, SENTIMENT, OMENON. The paper's counts over 86,330 phen gave weights 0.118, 0.463, 0.326, 0.399, 0.680, 0.202, 1.908 and a keep/drop threshold of 0.5025. These come from a 2016-era news corpus. They are historical, not calibrated for legal text. Re-estimate on legal transcripts.

---

## 4. Pipeline

Eight stages. Each has an input, an output, and a falsifiable check.

```
 transcript
    |
 P1 Intake and case frame
    |
 P2 Law to code (Catala + predicate calculus, per jurisdiction)
    |
 P3 Meaning-space trace (semantic primes, thread of intent)
    |
 P4 Move set (statecraft moves <-> legal moves <-> rhetoric)
    |
 P5 Simulation (Monte Carlo, game theory, agent-based)
    |
 P6 Settlement synthesis (valid-case verdict, range, BATNA)
    |
 P7 Arbitration report (HTML + PDF)
    |
 P8 Backtest and calibration (feeds back into P2 to P5)
```

### P1 Intake and case frame

Same session shape as Street Math: prep talk, the person speaks, debrief. Reuse the three prompts, now applied to a dispute:

- **Dollars.** Say amounts: what was lost, what is wanted, what a fight would cost.
- **Probabilities.** Say a number from 0 to 100 for "would I win?" and for key sub-claims.
- **3zen on the case.** Three reasons it is worth pursuing, each 0 to 10: SENSE (does the legal logic hold?), CENTS (do the numbers work after costs?), SCENTS (does it feel fair, is it worth the relationship cost?). Total under 22 pass, 22 to 26 pray (gather more), over 26 pursue. Keep the Street Math thresholds so reports are comparable.

Extract a **case frame** (all values marked `INFERRED` when the speaker did not say them, per the Street Math rule):

- parties and roles, relationship between them
- timeline of events (omenon with timestamps)
- claims and defenses the speaker asserts
- amounts at stake and the speaker's stated costs
- evidence mentioned, and who holds it
- forum or agreement mentioned (contract clause, arbitration clause, insurance policy)
- jurisdiction (infer from place and subject if not stated; ask in the debrief)
- the speaker's desired end (this is the "end in mind"; everything downstream starts from it)

### P2 Law to code

Goal: turn the rules that govern the case frame into executable, auditable rules before any language model reasons about them.

**Catala.** A domain-specific language for statutory law, from Inria (Merigoux, Chataing, Protzenko; ICFP 2021). It encodes the "general case with exceptions" structure of statutes using default logic, builds on Sarah Lawsky's formalization of that logic for statutes, and lets lawyers and programmers read the same literate source. Compilers target general-purpose languages, so rules can run inside a Python pipeline. Check the current release for supported back ends before committing.

What Catala is good for: computational statutes (tax, benefits, fees, deadlines, damages formulas, interest, statutory caps), where the law is already an algorithm.

What it cannot do alone: open-textured standards ("reasonable", "good faith", "foreseeable"), case law, equity, discretion, credibility of witnesses. These stay as **typed unknowns** in the rule base and are resolved in P3 to P5.

**Predicate calculus layer.** Catala handles the rule body. Predicate calculus expresses the facts and the cross-rule reasoning that sits around it: quantified claims about parties and events, in the style already used for the Responsibility Index (`Diligent(p)`, `Negligent(p, e)`, ratio of diligence to negligence). Keep a fixed split:

| Layer | Holds | Form |
|---|---|---|
| Facts | Case-frame events and assertions | Ground predicates with timestamp and source |
| Rules | Statute, regulation, contract clause, policy exclusion | Catala scopes with exceptions |
| Standards | Open-textured tests | Predicate with a probability attached, never a hard boolean |
| Precedent | Prior decisions | Weighted by SOP rules (R4): binding, persuasive, distinguishable |

**Do not run NLP over raw legal code as the first step.** The transcript is explicit: statutes are converted to Catala first, then loaded into a library per jurisdiction. NLP is used on the *transcript* (P1, P3), and as an *assistant* to draft Catala that a human then reviews.

**Rule provenance.** Every rule carries: citation, effective dates, jurisdiction, source text hash, reviewer, test cases. A rule with no reviewer is flagged `DRAFT` in the report.

### P3 Meaning-space trace

Goal: measure how each side's account moves through meaning space, so the arbitration can reason about persuasion and not only logic.

Representation (choose per experiment, see open question Q2):

- **3 axes:** logos, pathos, ethos. Interpretable, matches the transcript.
- **7 axes:** the paper's seven categories. Matches the 2018 formalism.
- **Fine basis:** the 65 NSM semantic primes via LinguaLint, optionally projected to 3 or 7.

For a speaker's passage, split into sentences (or seven-sentence clusters), map each to a vector `v_k`, and compute:

| Quantity | Definition | Reads as |
|---|---|---|
| Summary vector | `S = sum(v_k)` | Straight shot to the stated end |
| Cumulative path | `P_k = v_1 + ... + v_k` | Where the listener is after sentence k |
| Deviation | Perpendicular distance of `P_k` from line 0 to `S` | How far the argument wanders |
| Tortuosity | Path length divided by `norm(S)` | Cost of the route, 1.0 is a straight shot |
| Veer angle | Angle between `v_k` and `S` | Direction of each move |
| Veer class | Forward (under 45 degrees), orthogonal (about 90), antithesis (about 180), step back (reverses prior progress) | Maps to the paper's names |
| Corkscrew score | Mean angular change of `P_k` around `S` | The spiral archetype |

Use: compare both sides' threads, compare each thread to precedent threads from similar won and lost cases, and estimate how far the story must travel to reach the end the speaker wants. A high-tortuosity thread is not "bad". It is expensive, and the simulator should price it.

LinguaLint is the planned extractor (section 9.1). Its semantic-prime and warm/cold sentiment vectors supply `v_k`.

### P4 Move set

The transcript sets the bound: **prosecution and defense moves are limited to the moves of statecraft**, with the rhetorical moves (ad hominem, ad populum, appeals to authority, and so on) included as a second layer. Philosophically, statecraft moves describe what the parties do to each other. Rhetorical moves describe how a message persuades. Use three layers:

| Layer | Question | Vocabulary | Source |
|---|---|---|---|
| Strategic | What does this party do to the other? | IDEA/GDELT event codes with Goldstein scores | `state.riskrunners.com` |
| Rhetorical | How is the message built to persuade? | Logos, pathos, ethos; named fallacies and devices | Classical rhetoric |
| Semantic | Where does it move the listener? | Vector in meaning space | P3 |

Each simulated action is one triple: a statecraft move, a rhetorical device, and the vector it produces. This keeps the move space finite and auditable.

Hypothesised crosswalk from statecraft moves to legal practice. This is a first draft to calibrate in backtests, not a finding. Goldstein scores are the values coded in `state.riskrunners.com/js/moves.js`.

| Statecraft move (IDEA code, Goldstein) | Legal analogue | Notes |
|---|---|---|
| Yield (01, +5.0) | Concede a point, stipulate, withdraw a claim | Costs leverage, buys credibility |
| Consult (03, +4.0) | Meet and confer, pre-suit discussion | Required before many motions |
| Endorse (04, +3.5) | Adopt the other side's framing on a point, join a filing | Low cost |
| Promise (05, +4.5) | Undertaking, consent-decree term, future performance | Broken promises are priced as reputation loss |
| Grant (06, +6.0) | Waive a defense, grant an extension, give access | |
| Reward (07, +7.0) | Cooperation credit, plea or settlement discount | Reinforces cooperation |
| Agree (08, +6.5) | Stipulation, settlement agreement | Terminal move |
| Cooperate (30, +7.5) | Joint expert, shared discovery, joint motion | |
| Propose (10, +2.5) | Settlement offer, proposed order | Sets the anchor |
| Negotiate (54, +4.0) | Mediation, structured settlement talks | |
| Reject (11, -4.0) | Reject an offer, oppose a motion | |
| Accuse (12, -5.0) | Allege breach, fraud, negligence | Opens the claim |
| Demand (15, -6.0) | Demand letter, request for injunctive relief | |
| Warn (16, -4.0) | Cease-and-desist, preservation notice | |
| Threaten (17, -7.0) | Threat to sue or to seek sanctions | Bounded by professional ethics rules, which vary by state |
| Demonstrate (18, -3.0) | Signal strength: retain heavy counsel, publicize, file early | |
| Investigate (33, -2.0) | Discovery, due diligence, subpoena | |
| Sanction (19, -6.5) | Motion for sanctions, fee shifting | |
| Expel (20, -7.0) | Motion to strike, exclude evidence, disqualify | |
| Seize (21, -9.0) | Attachment, garnishment, lien | |
| Force (22, -10.0) | Enforcement of judgment, contempt | Last resort |
| Adjudicate (24) | Submit to a tribunal | The branch that arbitration tries to avoid |

Constraints to encode: jurisdictional procedure (a move is legal only in some states of the case), ethics rules (some threats are barred), cost (every move has a dollar and time cost, mirroring the five-attribute budget in the game: Influence, Economy, Military, Stability, Reputation, remapped for litigants, see open question Q4), and Goldstein-driven escalation. The game's Global Tension meter becomes a **dispute temperature** that raises costs and lowers settlement probability.

### P5 Simulation

Use the ISO 31010 techniques already taught at `street.riskrunners.com`, selected per case with the Street Math rule: pick 3 to 5 that illuminate independent components, repeat techniques when they fit.

| Component of a dispute | Technique | Why |
|---|---|---|
| Uncertain outcome and damages | Monte Carlo | Turns point estimates into a distribution |
| Sequence of procedural choices | Decision tree | File, answer, move, settle, appeal |
| Two or more adversaries | Game theory | Settlement bargaining, offer and counter |
| State of the dispute over time | Markov analysis | Negotiating, filed, discovery, trial, settled, judged |
| Causes of the dispute | Ishikawa, bow tie | Root causes, barriers, consequences |
| Which issues drive value | Pareto | Few claims usually carry most of the value |
| Cost versus benefit of fighting | CBA | Net expected value after fees |
| Dependencies between claims | Cross impact | Winning one claim shifts another |
| Layered protections | LOPA | Insurance, contract caps, indemnities as layers |

**Agent-based layer (NetLogo-derived, implemented in Python).** The transcript says: use NetLogo's models for their logic, do not depend on NetLogo at run time, write the pipeline in Python. Models checked in the local NetLogo 6.4.0 library (`models/Sample Models`):

| Model | Library path | Use in arbitration |
|---|---|---|
| Rebellion (Epstein civil violence) | Social Science | Grievance versus perceived risk gives the decision to act. Reinterpret as "willingness to litigate": grievance, legitimacy of the forum, risk of loss. Also models a mass of claimants against an authority |
| Prisoner's Dilemma (Basic, Two Person Iterated, N-Person Iterated, Evolutionary) | Social Science | Cooperate or defect over repeated rounds. Settlement as cooperation, with reputation and repeated-game effects |
| Signaling Game | Philosophy | Costly signals that reveal type. Maps to demonstration and credible threats |
| Ethnocentrism | Social Science | In-group favoritism and cooperation, a bias source for jury and community dynamics |
| Voting | Social Science | Opinion dynamics, a starting point for jury deliberation |
| Minority Game | Social Science | Competing for the less-crowded choice |
| Rumor Mill, Language Change | Social Science | Spread of a story, reputation damage |
| Bidding Market, Fruit Wars | Social Science / Economics | Pricing and contested resources |
| Sugarscape (the author's own `sugarscapes` work) | See wiki | Resource and wealth dynamics |

Two corrections to the transcript's recollection: (a) the combat law named as "Manchester's laws" is **Lanchester's laws** (attrition models for force strength). It is not in the sample library here, so implement from the equations or from community models, and note that Lanchester dynamics have already been applied to armed revolts in the research literature (arXiv 1106.4358). (b) Epstein's civil-violence model appears in the NetLogo library as **Rebellion**.

In-repo precedent: `battle.riskrunners.com/netlogo/*.nlogo` choreographs units along waypoints over a map backdrop with engagement flashes. The same pattern, waypoints replaced by case-timeline events and units replaced by parties, counsel, and the tribunal, gives a visual replay in the report.

**Jury and judge model.** A tribunal agent holds a position in meaning space, a legal-rule evaluator (P2), and susceptibilities on logos, pathos, ethos. A move shifts the tribunal's position by the vector P3 assigns. The decision rule is: apply the rules (P2), then resolve the typed unknowns using the position. This is where "what it takes to move the jury differs from the straight logical" becomes testable.

### P6 Settlement synthesis

Outputs, each with a stated uncertainty:

1. **Valid-case verdict** (the guiding question): probability the claim survives on the merits, with the 3zen score and a plain-language sentence a friend would say.
2. **Outcome distribution** for each side: P(win), expected award, 5th to 95th percentile, from P5.
3. **Settlement zone**: the interval between each side's expected value net of costs. A deal inside the zone beats trial for both. If the zone is empty, say so.
4. **Best alternative to settlement** for each party (BATNA) with its cost and time.
5. **Recommended sequence of moves** with the cheapest path to the stated end.
6. **What would change the answer**: the three facts or rules whose change moves the verdict most (sensitivity).

### P7 Arbitration report

A new report type next to Event Horizon, same pipeline: transcript in, HTML and PDF out. Follow the Street Math report rules: light warm palette, logo on top, signature block, `INFERRED` badges, anti-bleed CSS, all links open in a new tab, images embedded as base64, PDF through weasyprint. Folder per client, with a Python file per computed chart and a `re_embed.py`.

Sections, in order:

1. Header, parties, jurisdiction (inferred or stated)
2. **Is it a valid case?** verdict, 3zen card, one sentence
3. Event horizon and case timeline
4. Rule table: applicable rules from P2 with status (`REVIEWED` or `DRAFT`), typed unknowns listed
5. Moves available to each side (P4) with cost and Goldstein
6. Thread of intent chart for each side (P3)
7. Selected techniques, 3 to 5 (P5), each with its chart
8. Settlement zone, BATNA, recommended sequence (P6)
9. Sensitivity: what would change the answer
10. Limits and disclaimers (see section 8)
11. Signature block

### P8 Backtest and calibration

See section 7.

---

## 5. Legal-system plan

Start narrow, expand by system. For each system, record: sources of law, whether statutes are algorithmic enough for Catala, the SOP requirements R1 to R9, and the data available for backtesting.

| Order | System | Sources | Catala fit | Backtest data |
|---|---|---|---|---|
| 1 | U.S. (federal and one or two states) | Statute, regulation, case law, contract | High for tax, fees, damages formulas. Low for tort standards | CourtListener / Caselaw Access Project style corpora, published settlements |
| 2 | England and Wales, other common law | Case law dominant, statute | Medium | BAILII and similar |
| 3 | European civil law (French first, since Catala originated with French statutes) | Codes | High | National and ECtHR decisions |
| 4 | Russian and Mandarin-language systems | Codes plus policy | Medium, language and access barriers | Public decision databases, to be checked |
| 5 | Sharia-based systems | Texts plus jurisprudence by school | Low to medium, plural sources | Varies widely, to be checked |
| 6 | Sanskrit-tradition (dharmasastra) | Historical texts | Research only | Historical |

This list gives the order of effort, not a claim that each corpus exists in usable form. Verify data availability and licensing per system before committing.

**Competition structure (from the allegory).** Samantha's proposal: copy the structure of the fusion-reactor competition. Each country that can afford it trains on its own legal system, and as results converge on the target, they cross-compare with other systems. Operationally: each jurisdiction runs its own P2 library and its own backtest, results are published in a common format, and a shared leaderboard reports calibration per system and transfer between systems. Tim's concern, that a single model should predict across all systems, is treated as the stretch goal, not the starting design.

---

## 6. Charter mode (family charter and insurance exclusions)

Same pipeline, different source of rules:

1. Load each policy in the family's insurance program.
2. Encode each **exclusion** as a Catala scope: `covered(event) unless exclusion applies`.
3. For each exclusion, derive the **behaviors** that trigger it (predicates over the family's activities).
4. Write the **bylaw**: the behavioral constraint that keeps the family outside the exclusion.
5. Simulate typical family events against the bylaws (P5) to find where behavior and coverage diverge.
6. Report which bylaws prevent the most expected loss (Pareto) and which gaps need a different policy.

Unlike a dispute, charter mode has one party and no adversary, so P4 reduces to the family's own moves. Link to the Responsibility Index: diligence maps to bylaw adherence, negligence to a breach that triggers an exclusion.

---

## 7. Evaluation: how to test the claim

The claim to test: the pipeline predicts case outcomes better than baselines, is calibrated, and transfers across legal systems.

**Unit of evaluation.** A resolved case with: facts known at filing or at a fixed procedural stage, the governing rules, and the outcome (win/lose per claim, disposition, award, or settlement amount).

**No leakage.** Use only information available at the cut-off stage. Do not predict outcomes from the text of the final judgment: published work on predicting court decisions has been criticized for exactly this, because the opinion text already contains the result. Split by time, and keep the language model's training cutoff earlier than the test cases or use private test cases. Pre-register the predictions before looking at outcomes.

**Baselines (the pipeline must beat all):**

1. Base rate for the case type and jurisdiction
2. Simple model on case metadata (court, judge, claim type, amount)
3. Language model alone, same inputs, no P2 to P5
4. Rules alone (P2 without simulation)
5. The speaker's own stated probability (from the intake), which tests whether the pipeline adds anything to the person's intuition

**Metrics.**

| Target | Metric |
|---|---|
| Binary outcome | Brier score, log loss, calibration curve, AUC |
| Amount | Pinball loss for quantiles, coverage of the 5-95 interval |
| Settlement | Whether the actual settlement falls inside the predicted zone |
| Moves | Agreement of the simulated sequence with observed docket events |
| Meaning space | Whether tortuosity and veer classes add predictive value beyond the features without them |
| Rules | Catala scope tests: each rule has cases with known results |

**Cross-validation across systems.** Leave-one-jurisdiction-out: train or tune on all systems but one, test on the held-out system. Report calibration per jurisdiction and the drop from in-system to held-out. A pipeline that only works in one system has learned the system, not arbitration.

**Staged claims.** Do not claim "predicts any court case". Claim in steps: (1) rule layer reproduces computable outcomes exactly, (2) pipeline beats baselines on one case type in one U.S. jurisdiction, (3) holds across case types, (4) transfers to a second legal system, (5) transfers to systems with different structure (civil, religious-law, historical). Each step has a pass criterion fixed before the run.

**Failure modes to log:** leakage, selection bias (cases that reach judgment differ from those that settle, and settled cases rarely publish outcomes), rule drift (law changes), overfitting to a judge, and tribunal model error.

---

## 8. Limits, ethics, safety

- This is **not legal advice**, and the report says so on the first page and in the footer. Outputs are decision aids that estimate risk. A licensed attorney is needed for filings and representation. Check unauthorized-practice-of-law rules before offering this as a paid service in any state.
- **Arbitration is consensual.** Settling out of court means both parties agree to the process, either by contract clause or by choice. The system can recommend and compute. It cannot bind anyone unless they agree to be bound.
- **Privacy and privilege.** Transcripts of disputes contain sensitive and possibly privileged information. Process locally where possible, keep sessions out of version control, say in the report that imprecision can come from confidentiality obligations (Street Math rule).
- **Fairness.** Models trained on past outcomes copy past bias. Test outcomes across demographic and party-type groups where data allow, report gaps, and never present a prediction as a moral judgment.
- **Adversarial use.** The same tool can coach a party to game the tribunal. Keep the move set bounded by ethics rules, and do not add deceptive-tactic generation.
- **Honest uncertainty.** Every number carries an interval. The paper's own principle applies: a hypothesis is "not yet false", never "true".
- Do not include offensive language from the source paper in any output.

---

## 9. Open questions and assumptions

Decisions the author should make before code. None has been decided in the sources.

| # | Question | Default assumption until decided |
|---|---|---|
| Q1 | Which U.S. jurisdiction and case type first? | One state, civil, contract or small-claims-sized disputes where rules are most algorithmic |
| Q2 | Meaning space: 3 axes, 7 axes, or the 65 primes? | Compute in 7 (paper) and 3 (logos, pathos, ethos) and compare |
| Q3 | Is LinguaLint the "lingualent" named in the transcript? | Yes. The transcript text says "lingual name"/"lingualent". The repo `02_lingualint-repo/lingualint` implements Wierzbicka's 65 semantic primes and warm/cold vectors, which matches the description |
| Q4 | Litigant attributes for the move budget (replacing the game's Influence/Economy/Military/Stability/Reputation) | Cash, time, credibility, relationship, leverage |
| Q5 | Where does the corpus of precedent threads come from, and under what license? | Open U.S. case-law corpora first |
| Q6 | Who reviews Catala rules before they count as `REVIEWED`? | A licensed attorney or a law student under supervision |
| Q7 | Run the pipeline entirely local, or call hosted models? | Local for transcripts, hosted allowed for rule drafting on public text |
| Q8 | Does the family charter and insurance-exclusion work live in this repo or a sibling? | Here, as charter mode |
| Q9 | Links promised in the transcript but not yet supplied: GDELT project link, ISO 31010 README, family charter page | Use `street.riskrunners.com` and the wiki path in section 2 |

### 9.1 LinguaLint as the semantic extractor

`02_lingualint-repo/lingualint` is described as lightweight NLP middleware: subject extraction, Wierzbicka's 65 NSM primes, warm/cold sentiment vectors, Zipf-law frequency, event-code extraction, Responsibility Futures analysis, D3 visualizations, and support for 20+ languages. For the Grand Arbiter it supplies the per-sentence vectors in P3, the event codes for P4, and a multilingual path for P5 in non-English systems. Verify the multilingual claim per language before relying on it.

---

## 10. Roadmap

| Phase | Deliverable | Done when |
|---|---|---|
| 0 | This context file, website with the research agenda | Reviewed by the author |
| 1 | One-jurisdiction rule library in Catala, with tests | Computable outcomes reproduce exactly |
| 2 | P3 extractor on 30 or more transcripts, thread metrics | Metrics stable across annotators |
| 3 | Move-set simulator in Python (Monte Carlo and two or three ABM-derived models) | Reproduces a known settlement pattern on synthetic cases |
| 4 | Backtest harness with baselines and leave-one-jurisdiction-out | Pre-registered run completes |
| 5 | Arbitration report added to `value.integralmass.com` | One real, consenting pilot with friends |
| 6 | Second legal system | Held-out calibration reported |

Rule of thumb for each phase: write the pass criterion first, then build.

---

## 11. Report and site style rules (carry-over)

- Report styling follows `value.integralmass.com/.kiro/context.md`: light, warm palette, no content overflow, base64 images, links with `target="_blank" rel="noopener noreferrer"`, `INFERRED` badges, signature block.
- Website styling follows `ai.riskrunners.com` and `health.riskrunners.com`: one `index.html`, `style.css`, `js/core.js` (no DOM), `js/ui.js`, `test.js`, 16-pixel inputs on phones, tables that scroll with a frozen first column, tabs in one swipeable row, Open Graph card, CNAME for GitHub Pages, AGPL-3.0.
- Every number on the site is synthetic or a placeholder, and the banner says so.
