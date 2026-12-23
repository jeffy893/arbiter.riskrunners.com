# Grand Arbiter: Methodology Context

Status: methodology plus a working pipeline with two reports, the Event Horizon report and the Arbitration report (`pipeline/`, section 12). Load this file before running a session, writing a frame, or extending the pipeline.

**For an AI assistant:** read this file, then `pipeline/README.md` and `pipeline/QUESTIONS.md`. If `.kiro/local.md` exists, read it too: it holds the operator's private paths (where transcripts live, which logo to use) and is never committed.

Origin: voice transcript `2026-12-21_Grand-Arbiter.txt` (this folder). Allegory: "The Grand Arbiter", 2025-12-06 (wiki.richards.systems).

---

## 1. What this is

The **Grand Arbiter** is a proposed system that takes a person's account of a dispute (a transcript, as in a Street Math session), turns the applicable law into executable rules, simulates the two sides contesting the case, and returns a report that says how strong the case is and where it would likely settle, so the dispute can be arbitrated out of court.

Scope decisions from the transcript:

- U.S. law first. The long-run test spans legal systems (Sharia, Sanskrit-tradition, Mandarin-language, Russian, European, English common law).
- Output is a new report type beside the Event Horizon report: record speech, hear the scenarios, produce an all-inclusive HTML report. Both reports are in `pipeline/`.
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
| Event horizon method | Section 15 of this file; `pipeline/eventhorizon/` | Intake, 3 prompts, 3zen, technique selection, report rules |
| ISO 31010 screenplays | `street.riskrunners.com` (`screenplay_*.html`) | Technique library |
| Statecraft game | `state.riskrunners.com` (`js/moves.js`, `GAME_DESIGN.md`, `data/IDEA_*.csv`, `data/GDELT_*.csv`, `data/ISO_RISK_DATA_MODEL/`) | Move vocabulary, Goldstein scores, event codes |
| NetLogo work | The author's NetLogo battle-reenactment models | Existing agent-based pattern (waypoints, engagements) |
| Report templates | `ai.riskrunners.com`, `health.riskrunners.com` | Website layout, mobile rules |
| Allegory | https://wiki.richards.systems/pages/The-Grand-Arbiter_78675969.html | Test design (competitive cross-comparison) |
| Predicate calculus | https://wiki.richards.systems/pages/Predicate-Calculus-for-Responsibility-Index_94044161.html | Formal rule style, diligence/negligence predicates |
| Family charter | https://wiki.richards.systems/pages/2025-10-12-Family-Charter_160497665.html | Charter mode |
| Semantic engine | https://github.com/jeffy893/lingualint | NSM semantic primes, event codes, sentiment vectors (see 9.1) |
| Catala | https://catala-lang.org, https://github.com/CatalaLang/catala | Law to code |
| Book of Job | KJV (public domain), especially chapters 2, 9, 13, 38, 39 and 42 | The friends' council, the daysman, the limits of what any arbiter knows (section 14) |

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
11. **Gaming out a case among friends is healthy.** Job's friends came, sat with him, and argued his case with him. That is a natural way people process a grievance, and the arbitration session is built on it. Their counsel was also wrong in the end. A friend's verdict is not the tribunal's (section 14).
12. **We were not there when the laws were set.** The rules we encode are a reading of law someone else wrote, and the human behavior we simulate is a distribution we sample, not a process we know. Every output carries that humility (section 14).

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

Read section 13 first. What a session yields depends on who is speaking and who is listening, and a conversation alone rarely supplies a full case frame.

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
- the **intake condition** (section 13.2) and, for every field, its **provenance** (section 13.3)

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

Notes: (a) **Lanchester's laws** (attrition models for force strength) are not in the sample library here, so implement from the equations or from community models, and note that Lanchester dynamics have already been applied to armed revolts in the research literature (arXiv 1106.4358). (b) Epstein's civil-violence model is **Rebellion** in the NetLogo library.

Precedent: the author's NetLogo battle-reenactment models choreograph units along waypoints over a map backdrop with engagement flashes. The same pattern, waypoints replaced by case-timeline events and units replaced by parties, counsel, and the tribunal, gives a visual replay in the report.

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

**Realistic intake.** A tribunal or a neutral hearing a case for the first time rarely meets a party who has rehearsed the case at length with a friend. Tag every test case with its intake condition (section 13.2) and report accuracy per condition. Run each rehearsed case twice: once on the full frame, once on a frame rebuilt from the transcript alone. The gap measures how much the result depends on preparation the system will not usually get.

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
- **A friend's session is not a hearing.** One party, a sympathetic listener, and shared history produce a frame that is fuller and more one-sided than what a neutral would get. Say so on the report (section 13).

---

## 9. Open questions and assumptions

Decisions the author should make before code. None has been decided in the sources.

| # | Question | Default assumption until decided |
|---|---|---|
| Q1 | Which U.S. jurisdiction and case type first? | One state, civil, contract or small-claims-sized disputes where rules are most algorithmic |
| Q2 | Meaning space: 3 axes, 7 axes, or the 65 primes? | Compute in 7 (paper) and 3 (logos, pathos, ethos) and compare |
| Q3 | Is LinguaLint the semantic extractor? | Yes. LinguaLint (https://github.com/jeffy893/lingualint) implements Wierzbicka's 65 semantic primes and warm/cold vectors, which matches the description |
| Q4 | Litigant attributes for the move budget (replacing the game's Influence/Economy/Military/Stability/Reputation) | Cash, time, credibility, relationship, leverage |
| Q5 | Where does the corpus of precedent threads come from, and under what license? | Open U.S. case-law corpora first |
| Q6 | Who reviews Catala rules before they count as `REVIEWED`? | A licensed attorney or a law student under supervision |
| Q7 | Run the pipeline entirely local, or call hosted models? | Local for transcripts, hosted allowed for rule drafting on public text |
| Q8 | Does the family charter and insurance-exclusion work live in this repo or a sibling? | Here, as charter mode |
| Q9 | Links promised in the transcript but not yet supplied: GDELT project link, ISO 31010 README, family charter page | Use `street.riskrunners.com` and the wiki path in section 2 |

### 9.1 LinguaLint as the semantic extractor

LinguaLint is described as lightweight NLP middleware: subject extraction, Wierzbicka's 65 NSM primes, warm/cold sentiment vectors, Zipf-law frequency, event-code extraction, Responsibility Futures analysis, D3 visualizations, and support for 20+ languages. For the Grand Arbiter it supplies the per-sentence vectors in P3, the event codes for P4, and a multilingual path for P5 in non-English systems. Verify the multilingual claim per language before relying on it.

---

## 10. Roadmap

| Phase | Deliverable | Done when |
|---|---|---|
| 0 | This context file, website with the research agenda | Reviewed by the author |
| 1 | One-jurisdiction rule library in Catala, with tests | Computable outcomes reproduce exactly |
| 2 | P3 extractor on 30 or more transcripts, thread metrics | Metrics stable across annotators |
| 3 | Move-set simulator in Python (Monte Carlo and two or three ABM-derived models) | Reproduces a known settlement pattern on synthetic cases |
| 4 | Backtest harness with baselines and leave-one-jurisdiction-out | Pre-registered run completes |
| 5 | Event Horizon and Arbitration reports run end to end from one session | One real, consenting pilot with friends (done for a one-party, rehearsed intake) |
| 6 | Second legal system | Held-out calibration reported |

Rule of thumb for each phase: write the pass criterion first, then build.

---

## 11. Report and site style rules (carry-over)

- Report styling (in `pipeline/reportkit/kit.py`): light, warm palette, no content overflow, base64 images, links with `target="_blank" rel="noopener noreferrer"`, `INFERRED` badges, signature block.
- Website styling follows `ai.riskrunners.com` and `health.riskrunners.com`: one `index.html`, `style.css`, `js/core.js` (no DOM), `js/ui.js`, `test.js`, 16-pixel inputs on phones, tables that scroll with a frozen first column, tabs in one swipeable row, Open Graph card, CNAME for GitHub Pages, AGPL-3.0.
- Every number on the site is synthetic or a placeholder, and the banner says so.

---

## 12. Pipeline (implemented)

`pipeline/` implements P1 to P7 for Federal Tort Claims Act cases. See `pipeline/README.md` for commands.

**Privacy rule.** The pipeline is public; sessions are not. A case lives in a private folder outside this repo, holding the transcript and its frames. Point the pipeline at that folder; outputs are written there. Never copy a transcript or frame into this repo (`.gitignore` blocks frames by name). `pipeline/examples/sample-case/` is fictional. Operator-specific paths belong in the ignored `.kiro/local.md` (template: `.kiro/local.example.md`).

**Per-session steps.**
1. Ask the questions in `pipeline/QUESTIONS.md` while the person talks. Put the transcript in the case's private folder.
2. Write `event-horizon.json` (section 15), then `case-frame.json` from the transcript and the Event Horizon results: parties, timeline, end in mind, counts with typed-unknown probabilities, damages model, costs, anticipated defense moves (statecraft move names from `arbiter/moves.py`), insurance or coverage test, open questions. Mark stated values; everything else renders `INFERRED`.
3. Run `pipeline/run_all.py --dir <case folder>` (or each report on its own). Review the PDF pages for layout.
4. Re-run after editing the frame; the run is deterministic for a given seed.

**Rules.** `pipeline/catala/ftca.catala_en` is the rule text; `arbiter/rules_ftca.py` mirrors it and `tests/test_catala_conformance.py` checks they agree on every input combination. Overrides are transitive, matching Catala's exception trees. New jurisdictions or statutes get a new Catala file, a mirror module and a conformance test.

**Report family.** `arbitration-report` (sections: valid case, event horizon, law to code, meaning space, moves and Lanchester, damages and settlement zone, sensitivity and preparation focus, coverage test) and `rebuttal-cards`, each HTML with base64 images and a weasyprint PDF, plus `results.json`.

**Known limits.** Typed-unknown probabilities are analyst placeholders. The meaning-space lexicon is a keyword first pass. Lanchester capacities are placeholders. The government's defense cost is a soft upper bound on the settlement zone because DOJ attorneys are salaried.

---

## 13. What can actually be collected: the training-data limit

The Grand Arbiter can only learn from what sessions actually collect. A recorded conversation about a dispute is far thinner than a court file, and how thin depends on who is talking to whom. The best-informed sessions come from parties who have gamed a case out with a trusted friend over a long time. A neutral hearing a case for the first time, which is the setting the Arbiter is meant to serve, gets much less. This limits both what any single report can claim and what a training corpus built from transcripts can teach.

### 13.1 What a conversation tends to supply, and what it does not

Conversations supply well:
- **The end in mind**, in the party's own words, when asked directly.
- **The story in order**: incidents, reports, responses. Usually relative times, not dates.
- **The defenses the party fears**, especially when the listener plays the other side.
- **The party's theory of the case**, including arguments a rule base would not generate on its own.

Conversations supply poorly:
- **Numbers.** Even coached speakers give few dollar figures and fewer probabilities.
- **Exact sources.** People paraphrase the rules they rely on. They rarely quote them, cite them by number, or remember every required step.
- **Dates and procedure.** Procedural history is often stated loosely or inconsistently.
- **The other side.** One party is usually absent, so the opposing case is simulated by the listener or the analyst.
- **Probabilities for the open questions** (the typed unknowns). These are almost always the analyst's.

Consequence: in a one-party conversational intake, most quantities in a case frame come from outside the transcript (earlier sessions, documents, the analyst). The transcript gives the shape of the case, its end in mind and its fears. Treat it as a pointer to evidence, not as the evidence.

Mechanical limits of transcripts:
- **Diarization breaks sentences** in fast exchanges, splitting one speaker's sentence across turns. Join each speaker's turns before splitting sentences, and expect some broken units.
- **Generic speaker labels and inconsistent spellings** of names. Normalize names in the frame and keep the variants.
- **The listener steers.** Prompts shape what is said. Keep the prompts in the record and score only the party's sentences in the meaning-space trace.
- **Statements of law by a party are claims, not rules.** This includes what a party was told by an AI assistant. They enter the frame as assertions to verify, never directly into the rule base.
- **Emotion and profanity are signal** about what matters to the speaker. Keep them in the private transcript and out of shared outputs.

### 13.2 Intake conditions

Every case frame records one of these, and the report states it on the first page.

| Condition | Who is speaking, to whom | What to expect |
|---|---|---|
| **Rehearsed among friends** | A party who has gamed the case out with the listener over time | Rich theory, fears, end in mind. Few numbers. One-sided. Depends on material outside the transcript |
| **Prepared first hearing** | A party with documents, speaking to a neutral for the first time | Facts and documents, less theory. Numbers if asked |
| **Cold first hearing** | A party with no preparation | Story and grievance. Little structure, few facts, almost no numbers |
| **Two-sided** | Both parties, separately or together | The only condition that supports an arbitration recommendation without a simulated opponent |

A report from a one-sided intake is a preparation tool for that party. It is not an arbitration between two.

### 13.3 Provenance on every field

Each field in a case frame carries one source tag. The report shows them; the simulation can weight by them.

| Tag | Meaning |
|---|---|
| `stated` | Said by the party in this transcript |
| `prior` | Said in an earlier session or report |
| `document` | Read from a document (order, record, policy, claim form) |
| `asserted-law` | A party's statement of law, unverified |
| `inferred` | The analyst's estimate |

A frame with mostly `inferred` and `prior` tags models the analyst's understanding, not the transcript. That is acceptable for preparation, and it must be said.

### 13.4 What this means for training and backtesting

- **The training distribution must match the use distribution.** If the Arbiter is trained on rehearsed, document-rich intakes and then used on cold first hearings, it will be overconfident. Tag every training and test case with its intake condition and report accuracy per condition.
- **Measure the transcript's own contribution.** For each case, build two frames: one from everything available, one from the transcript alone. Score both. The gap is how much the answer depends on preparation the Arbiter will not usually get.
- **Court records are a different modality.** Backtests on filings and opinions (section 7) test the rule and simulation layers. They do not test intake. Intake has to be tested on real conversations, collected with consent.
- **Consent and privacy limit the corpus.** Dispute transcripts are sensitive and often privileged. A usable corpus will be small, skewed toward people willing to share, and mostly one-sided. Say so in every published result.
- **Two-sided data is scarce and the most valuable.** Prioritize collecting both parties' accounts of the same dispute, even in small numbers.

### 13.5 Changes to the session

- Ask the end-in-mind question early.
- Ask for dates and documents directly: "What is the date? Which document shows it? Who has it?"
- Ask for one number per claim before moving on, and accept a rough one.
- Keep the role play: having the listener argue the other side draws out the defenses a party fears most. It is a good source of P4 moves.
- End with a checklist read back to the party: claims, sources, dates, numbers. Whatever is missing becomes the report's open questions.
- For a cold first hearing, use a shorter frame: parties, timeline, end in mind, documents held, one number per claim. Leave the rest to a second session.

### 13.6 Pipeline changes (planned)

- Add `intake.condition` and per-field `source` tags to the case-frame schema, and print both in the report header.
- Lower the weight of `inferred` and `asserted-law` inputs in the sensitivity ranking, so the report points at what most needs a document.
- Report how many sentences were broken across speaker turns.

---

## 14. Among friends: the Book of Job

The Book of Job is the oldest long account of a man arguing his case, with friends, and asking for an arbiter. It frames both why this method exists and the limits it must keep. Quotations are from the King James Version.

### 14.1 Gaming out a case among friends is healthy

When Job's friends heard of his trouble they came to him, and "they sat down with him upon the ground seven days and seven nights, and none spake a word unto him: for they saw that his grief was very great" (Job 2:13). Then they talked it through with him, at length, and argued.

That is what a rehearsed session is: friends sitting with someone who believes he was wronged, and helping him say his case out loud. Job wanted exactly this kind of hearing: "Surely I would speak to the Almighty, and I desire to reason with God" (13:3), and "Behold now, I have ordered my cause; I know that I shall be justified" (13:18). Ordering one's cause in the company of friends is a natural, healthy thing to do. The method should welcome it, and the guiding question ("Isn't it nice when your friend says you have a valid case, no matter how petty it is?") is its modern form.

### 14.2 The friend's verdict is not the tribunal's

Job's friends were wrong. They reasoned from a fixed rule (suffering proves fault) to a verdict about Job, and at the end they are told, "ye have not spoken of me the thing that is right" (42:7). The friends meant well and still misjudged the case, because they were sure they knew the rule and how it applied.

Consequences for the method:
- A rehearsed session is biased toward the speaker, and the listener's agreement is not evidence. Simulate the other side honestly, and say when it is only simulated (section 13.2).
- Do not reason from a single rule to a verdict. Keep the typed unknowns open and report distributions.
- The story ends with Job praying for his friends (42:10). The relationship outlasts the argument. Protect it: the report is a gift between friends, not a weapon between them.

### 14.3 The daysman

Job names what he lacks: "Neither is there any daysman betwixt us, that might lay his hand upon us both" (9:33). A daysman is an umpire who can put a hand on both parties. This is the role of the Grand Arbiter: a neutral who stands between the parties and is trusted by both. It follows that an arbitration recommendation needs both sides (the two-sided condition in 13.2). Hearing only one party, the system can help that party prepare. It cannot be the daysman.

### 14.4 "Where wast thou?" (Job 38 and 39)

When the answer comes, it is a list of questions no one in the conversation can answer. Chapter 38 asks about the structure of the world: "Where wast thou when I laid the foundations of the earth? declare, if thou hast understanding" (38:4); "Knowest thou the ordinances of heaven? canst thou set the dominion thereof in the earth?" (38:33). Chapter 39 turns to living things whose timing and behavior no person controls: "Knowest thou the time when the wild goats of the rock bring forth? or canst thou mark when the hinds do calve? Canst thou number the months that they fulfil?" (39:1-2), then the wild ass, the wild ox, the ostrich, the horse and the hawk.

The two chapters map onto the two layers of this method:

| Job | The method | The humility it requires |
|---|---|---|
| Chapter 38: foundations, measures, the ordinances of heaven | The rule layer (P2). Statutes, regulations, precedent: the "laws of physics" of a case | We did not write these laws. A Catala file is a reading of them, which can be wrong, and must be reviewed and kept current |
| Chapter 39: animals whose seasons and ways no one can number | The stochastic layer (P3 to P5). Judges, parties, witnesses, juries, settlement behavior: human nature and behavioral economics | We cannot number the months. We sample from distributions we estimate, and we were not there when they were set |

In the language of a stochastic differential equation, `dX = μ dt + σ dW`, we can try to estimate the drift `μ` (how a type of case tends to move) and the size of the noise `σ`. We do not author the noise term `dW`. Human behavior is the noise term. The pipeline's Monte Carlo runs are an honest admission of this: they say "across many possible worlds, here is the spread", not "here is what will happen".

Design rules that follow:
- Every probability is shown with its source tag and, where it is inferred, a badge.
- Every report states what the model cannot know, next to what it computed.
- Calibration against real outcomes (section 7) is the only way to earn confidence in the stochastic layer. Until then, the layer is a structured guess.
- The goal is not to answer from the whirlwind. It is to sit with a friend, order the cause, and know the limits of what anyone in the room can know.

---

## 15. The Event Horizon report: risk factors first

The Grand Arbiter has two services, and they run in order.

1. **Event Horizon report.** A person describes a decision point (an *event horizon*) and the risk factors around it. The analyst applies 3 to 5 ISO 31010 and Street-Fighting Mathematics techniques, chosen for this case, and the pipeline computes them. Anyone can use this, with or without a dispute.
2. **Arbitration report.** When the event horizon is a dispute, the arbitration report applies the rules, simulates the two sides and computes a settlement zone. It reads the Event Horizon results for its breach, causation and damages inputs.

### 15.1 Why the Event Horizon comes first

An arbitration needs probabilities for the open questions in each claim: was the duty breached, did the breach cause the harm, what is the harm worth. A conversation about the dispute rarely supplies them (section 13). The analysis that does is the one done on the *incident*: which barriers should have held and did not, how the situation moved from bad to worse, what it cost. That analysis is the Event Horizon report. A party who arrives well prepared has usually done this work already, with friends, a paralegal or an AI assistant. A party who has not needs the Event Horizon session first. Either way the arbitration depends on it.

### 15.2 Session and prompts

The session is about 30 minutes: 5 minutes of prep, about 20 minutes of the person speaking, 5 minutes of debrief. The person is coached on three prompts:

| Prompt | Ask for |
|---|---|
| 💲 Dollars | Amounts out loud: what it cost, what is wanted, what a fight would cost |
| 🎲 Probabilities | A number from 0 to 100, said and moved past |
| 🫀 3zen | Three reasons, 0 to 10 each: SENSE (logic), CENTS (the math), SCENTS (gut). Under 22 pass, 22 to 26 pray, over 26 pursue |

Sessions are organic. When the person does not give a number, the analyst infers one and the report badges it `INFERRED`. Imprecision caused by confidentiality is named as such, not as a flaw.

### 15.3 Choosing techniques

Pick the 3 to 5 techniques that light up the most independent parts of this person's situation. Repeat a technique across clients when it is the best fit; the goal is the right lens, not novelty. Each technique has a teaching screenplay at https://street.riskrunners.com.

| Kind of question | Technique | `type` in the frame |
|---|---|---|
| An incident with causes, barriers and consequences | Bow tie | `bow_tie` |
| Sequential choices with uncertain outcomes | Decision tree | `decision_tree` |
| A distribution instead of one estimate | Monte Carlo | `monte_carlo` |
| States that change over time | Markov | `markov` |
| Independent layers of protection | LOPA | `lopa` |
| Root causes in categories | Ishikawa (fishbone) | `ishikawa` |
| The vital few among many problems | Pareto | `pareto` |
| Options compared by present value | Cost/benefit | `cba` |
| Events that change each other's odds | Cross impact | `cross_impact` |
| Competing or cooperating players | Game theory | `game_theory` |
| Street-Fighting Mathematics (dimensions, easy cases, lumping, pictorial proofs, the big part, analogy) or a special topic | Narrative section | `narrative` |

### 15.4 The frame

`event-horizon.json` holds `meta`, `intake`, `event_horizon` (decision, core tension, end in mind), `facts` (each with a source tag), `zen`, and `techniques`: one spec per technique, with a `why` (why this lens), the inputs, and an optional `finding` sentence that can quote computed values (`{p50_money}`, `{attributable_fraction_pct}`). Then optional `considered_not_used`, `not_captured`, `references` (for example tax strategies), `actions`, `open_questions` and `next`. The fictional sample in `pipeline/examples/sample-case/` shows every field.

### 15.5 How it feeds the arbitration

The arbitration frame's `event_horizon_link` names which Event Horizon technique supplies which input. The formulas are in `pipeline/arbiter/bridge.py` and are printed in the arbitration report's "What the Event Horizon report contributed" table:

- **Breach proven**, from the bow tie: required barriers that failed, each weighted by its evidence (document 0.9, stated 0.6, inferred 0.35), with a correlation discount because failures share causes.
- **Causation proven**, from a Markov model run twice, as things went and with the controls working: the share of the harm the failed controls account for, times the share of the claimed harm that runs through the modeled pathway.
- **Damages**, from the Monte Carlo: its components become the arbitration damages model unchanged.

Inputs that come from the Event Horizon are tagged `EVENT HORIZON` in the arbitration report; the rest stay `INFERRED`. In practice the analyst tends to under-weight documented barrier failures when guessing, so linking the Event Horizon can move the estimated chance of liability substantially. Compare the two runs, with and without the link, for every case.

### 15.6 Report style

Light, warm palette; logo at the top; signature block at the bottom; text wraps, nothing bleeds off the page; all links open a new tab; every image embedded as base64 so the HTML stands alone; PDF printed by weasyprint. The shared CSS and helpers are in `pipeline/reportkit/kit.py`.
