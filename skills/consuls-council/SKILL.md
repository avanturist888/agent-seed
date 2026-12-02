---
name: consuls-council
description: >
  "Consuls' council" — a strategic analysis protocol for the most important
  decisions: two different strong models run in parallel and independently on
  the same neutral dossier of verified facts and numbers, then the orchestrator
  synthesizes their conclusions into a decision and a plan. Use when the owner
  asks to convene the council, for a deep strategic analysis, to find the causes
  of a drop or rise in key metrics, to choose where to go next to improve them,
  or to make an important business or architectural decision.
---

# Consuls' council

A protocol for **the most important decisions**, where a mistake is expensive
and you need the strongest independent view from two different sides — like
two Roman consuls who assess the situation independently, while the
orchestrator turns their conclusions into one clear decision.

## When to convene (and when not)

- **Convene:** business strategy, the causes of a drop or rise in key metrics,
  reallocating budgets, major architectural choices, important management
  conclusions and recommendations to a client or the owner.
- **Do not convene:** routine tasks, small edits, code review (code review has
  its own protocol, `bounded-review`). The models are expensive: spend quotas
  only where depth really pays off.

---

## The council

Two **different** frontier models from the providers the owner has configured
— ideally from different vendors, so their blind spots differ (for example, the
strongest reasoning model of one provider and the strongest model of another).
Both run **in parallel**, one round, **strictly read-only**: no file edits, no
network actions, no live systems. Use the highest reasoning effort the owner
allows for critical decisions.

Before the first run, check that both models are actually available in the
harness. If one is not — tell the owner; do not silently substitute a weaker
model.

---

## Step 1. Prepare the dossier (before the run)

Build one neutral brief that **both** consuls receive word for word:

1. **The question / goal of the decision:** what exactly must be understood and
   which metric or result must improve.
2. **Verified facts and numbers:** current data, trends, business context,
   links to files and reports (no personal data or secrets).
3. **Constraints and boundaries:** budget, people, deadlines, hard bans, KISS.
4. **No bias:** **do not put in the orchestrator's own opinion** and do not hint
   at the "right" answer — otherwise both consuls will just confirm your
   hypothesis.

---

## Step 2. The assignment for each consul

Both consuls get the same answer structure:

1. **Diagnosis (what is happening and why):** separate what the facts prove
   from hypotheses; name the root cause, not symptoms.
2. **Main points of growth and loss:** where money, customers or time are being
   lost now, and which lever gives the largest effect.
3. **Action plan (2–4 priority steps):** for each step — a concrete action, the
   expected effect in numbers, the main risk, and how to check the result after
   N days.
4. **What NOT to do:** traps, needless complexity, wrong directions.

Each consul works **one round**, with no multi-round debate between them unless
the owner asks for a second round.

---

## Step 3. The orchestrator's synthesis

Once both answers are in, do not paste walls of text — build a short, clear
result:

1. **Points of agreement (high confidence):** where the two consuls agreed
   independently — the core of the decision.
2. **Disagreements (where and why):** where their views split, and which fact or
   experiment would settle the fork.
3. **Final decision and next steps:** a clear recommendation of where to go
   next (2–3 steps with a check date).
4. **Presenting it outside:** if the conclusions go to a client, translate them
   into plain business language (charts + conclusions + recommendations, no raw
   tables and no mention of the models' internal kitchen).
