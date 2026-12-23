# Questions for the listener

Ask these while the person talks. The pipeline is only as good as what the session collects: a conversation gives the shape of a case readily, and its numbers, dates and documents only when asked. Each question names the frame field or technique it feeds, so you know why you are asking.

Use plain words, ask one thing at a time, and accept a rough answer over none. A probability can be "about 60". A date can be "the second week of March".

---

## Part 1. The Event Horizon (risk factors)

Run this first, for anyone. It produces `event-horizon.json` and the Event Horizon report. For a dispute, it is also where the arbitration gets its breach, causation and damages inputs.

### Prep (5 minutes, before recording)

Explain the three prompts and ask the person to use them:

1. **Dollars.** "Say amounts out loud: what it cost, what you want, what a fight would cost."
2. **Probabilities.** "When I ask how likely something is, give me a number from 0 to 100 and move on."
3. **3zen.** "For the big decision, give me three reasons, each scored 0 to 10: does it make sense, does the math work (cents), does it feel right (scents)."

### The decision point

| # | Question | Feeds |
|---|---|---|
| 1.1 | What decision are you facing, and by when? | `event_horizon.decision` |
| 1.2 | What do you want to be true when this is over? | `event_horizon.end_in_mind` |
| 1.3 | What pulls you in two directions? | `event_horizon.core_tension` |
| 1.4 | What are your options, including doing nothing? | decision tree options |
| 1.5 | For each option: how likely is each outcome, and what is it worth to you in dollars? | decision tree outcomes |

### The incident (when something happened)

| # | Question | Feeds |
|---|---|---|
| 1.6 | Walk me through what happened, in order. What came first? | timeline, Markov states |
| 1.7 | What date was each event? If you are not sure, roughly when? | timeline |
| 1.8 | What was the moment it went wrong? | bow tie top event |
| 1.9 | What led up to it? How likely was each cause, 0 to 100? | bow tie threats |
| 1.10 | What should have stopped it? Who was supposed to do that? | bow tie preventive barriers |
| 1.11 | Was that step required by a rule, a policy, a contract or a posted notice? Which one? | barrier `required` |
| 1.12 | Did it happen? How do you know? Is there a document, or is it your memory? | barrier `status`, `evidence` |
| 1.13 | After it happened, what should have limited the damage? Did it? | bow tie reactive barriers |
| 1.14 | What did it cost you: money, health, work, family, reputation? | bow tie consequences, Monte Carlo |
| 1.15 | If the right steps had been taken, how likely is it this would still have happened? | Markov with controls, causation |
| 1.16 | Were there other causes, or other people at fault? How much of it was theirs? | fault share |

### The numbers

| # | Question | Feeds |
|---|---|---|
| 1.17 | What were you earning before? What are you earning now? | Monte Carlo: lost earnings |
| 1.18 | How long will this affect you? Give me a number of months or years. | Monte Carlo horizon |
| 1.19 | What have you paid, and what will you have to pay (care, repairs, fees)? | Monte Carlo components |
| 1.20 | What is the lowest and highest each of those could be? | distribution ranges |
| 1.21 | Your 3zen: sense, cents, scents, each 0 to 10. | `zen` |

---

## Part 2. The Arbitration (the dispute)

Run this when the event horizon is a dispute. It produces `case-frame.json` and the arbitration report and rebuttal cards. Ask Part 1's incident questions first; they carry the facts the rules are applied to.

### To the claimant (plaintiff)

| # | Question | Feeds |
|---|---|---|
| 2.1 | Who are you claiming against? Is that the party the law lets you sue? | parties |
| 2.2 | Where did it happen, and which court or forum would hear it? | jurisdiction |
| 2.3 | What are your claims, one at a time? For each: what duty, what breach, what harm? | counts |
| 2.4 | What rule do you rely on for each claim? Can you quote it, or give its number? | rules; `asserted-law` tags |
| 2.5 | Has anything been filed? What has been decided so far, and on what date? | procedural history, screening |
| 2.6 | Did you file a required claim or notice first? When, for how much, and what was the answer? | exhaustion, sum certain |
| 2.7 | Which of your claims rest on things that happened after that claim or notice? | `acts_after_sf95`, the echo |
| 2.8 | How much are you asking for, and how did you build that number? | demand, damages |
| 2.9 | What will the other side say? What is their strongest point? | anticipated defense moves |
| 2.10 | What would you concede, and why? | concessions on the rebuttal cards |
| 2.11 | What has the other side offered, and did they say how they built it? | settlement zone |
| 2.12 | What does a fight cost you in hours, money and stress? | plaintiff costs |
| 2.13 | Who are your witnesses, and what did each see or hear? | evidence lists |
| 2.14 | Is there insurance or a fund that pays if you win? What does it exclude? | coverage test |

### To the respondent (defendant)

| # | Question | Feeds |
|---|---|---|
| 2.15 | What is your account of what happened, in order, with dates? | timeline (second account) |
| 2.16 | What did your rules or policies require at the time? Did you follow them? Show me where. | barriers, from the other side |
| 2.17 | Which decisions were judgment calls, and what were they based on (budget, staffing, policy)? | discretionary function inputs |
| 2.18 | Who else contributed to the harm, and how much? | fault share |
| 2.19 | What do you dispute about the damages? | damage reasons, "gives ground if" |
| 2.20 | What would you offer, and how did you build it? | settlement zone |
| 2.21 | What does defending this cost you? | defense costs |
| 2.22 | What coverage applies, and what are its exclusions? | coverage test |

### To both (only with both present, or both heard separately)

| # | Question | Feeds |
|---|---|---|
| 2.23 | Which facts do you agree on? | stipulated facts |
| 2.24 | Where exactly do your accounts differ? | the open questions |
| 2.25 | What outcome could each of you live with? | settlement zone |
| 2.26 | What would it take to keep the relationship, if it matters? | not captured by the models |

### Close the session

Read back a short checklist and fill the gaps on the spot: **claims, sources, dates, numbers**. Anything still missing goes in the report's open questions. Record the intake condition (rehearsed among friends, prepared first hearing, cold first hearing, two-sided) and tag every field with where it came from: `stated`, `prior`, `document`, `asserted-law`, `inferred`.

A one-sided session gives a preparation tool for that party, not an arbitration. Only a two-sided hearing supports an arbitration recommendation without a simulated opponent.
