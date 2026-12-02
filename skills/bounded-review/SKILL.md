---
name: bounded-review
description: >
  Bounded engineering review for an orchestrator and an independent reviewer:
  keep the reviewer's depth in finding real bugs while stopping endless
  multi-round loops (7–12 rounds) and the complexity spiral against KISS.
  Use when preparing a review brief, running Round 1 or an incremental
  Round 2+ re-review, triaging review findings, or acting as the reviewer.
---

# Bounded review

A strong independent reviewer (typically a different model from the executor,
such as a reasoning-heavy Codex model) does not nitpick style: it reproduces
real bugs in isolation — database deadlocks, state races, mismatched types in
API responses, lost deliveries, leaked secrets, false-green tests. **Keep that
depth.**

Experience across several projects (6, 7 and up to 12 rounds on single
changes) showed one recurring failure: without a threat model, a KISS filter
and a protocol for repeat rounds, the reviewer drifts into an endless spiral of
synthetic edge cases, and the orchestrator inflates the code with new
infrastructure for unrealistic scenarios.

This skill sets rules for **both sides**: the orchestrator and the reviewer.

---

## 1. Rules for the reviewer

### 1.1. What to keep
- Check logic, contracts, transactions, concurrency, secret/PII leaks and tests
  on **actually reproducible** scenarios in an isolated environment (no network,
  no live state).
- Always give the exact `file:line`, a concrete failure scenario and the result
  of the checks you ran.

### 1.2. Round 1 (`full review`) — broad audit by class, not layer by layer
- When you find a systemic problem (missing transaction guard, lock order,
  permission check, ID type comparison, sanitizing/masking), list **every
  affected site in the diff in one pass**, not one or two examples with the rest
  surfacing in rounds 2, 3, 9 and 10.
- For heuristic or text layers (log maskers, parsers of arbitrary `stdout`,
  validators), fix a **finite, realistic set of target classes** once in Round 1.
  Do not run a multi-round arms race of ever more exotic escaping combinations.

### 1.3. A strict verdict scale (no inflation)
- **`P1` (blocker — `REQUEST_CHANGES`):** a concrete, reproducible failure in
  **normal operation** or under **typical faults** (timeout, 429, 5xx, access
  denied, dropped connection, empty or malformed JSON, a real race or deadlock)
  within the **project's threat model**: lost data, money or customers, false
  spam or a duplicate sent to a live person, a real secret/PII leak, a broken
  contract or a false-green test.
- **`P2` (fix if proportionate):** a real bug or doc/code mismatch closed by a
  local edit **without new infrastructure**.
- **`Non-blocking` / `P3` / `Follow-up` (does NOT block `APPROVE`):**
  - impossible or spec-contradicting protocol mutations (e.g. `HTTP 400` with a
    body `{"ok": true, "result": ...}`);
  - artificial races that need manual barrier synchronization of rare tasks;
  - threats outside the project's threat model (e.g. a local attacker swapping
    temp folders between 50 ms retries on the owner's personal machine);
  - the endless tail of edge syntax in a heuristic parser of free text;
  - architectural wishes and refactoring "for the future".
- **No inflation:** do not label `P2`/`P3` as `P1`, and do not issue
  `REQUEST_CHANGES` when your own text says no critical blockers remain.

### 1.4. KISS filter on the finding itself
Before `REQUEST_CHANGES`, check proportionality. If the fix requires **new
infrastructure** (a file lock, a write-ahead journal, a separate state machine,
hand-written native FFI, a custom parser on top of a ready decoder) for an
unlikely or synthetic scenario — **do not block the release**. Move it to
`Non-blocking / Follow-up` or propose a simple local fix.

### 1.5. Round 2+ protocol (`incremental sign-off`)
On a repeat round **do not restart a full audit**:
1. Check that each finding of the previous round is closed.
2. Check direct regressions and new bugs introduced by the fixes themselves.
3. Findings in code **unchanged** since the previous round may block `APPROVE`
   **only if they are a genuine `P1`** (lost data or money, a real security
   hole, a production crash or deadlock). Everything else goes to `Follow-up`
   with the verdict **`APPROVE with follow-ups`**.

---

## 2. Rules for the orchestrator

### 2.1. Brief with a threat model and a round number — without your opinion
In every review assignment:
- **Do not put in your opinion** of the code ("I think it's fine", "this is
  minor"): the reviewer will anchor on it.
- State explicitly:
  1. **Mode and round:** `Round 1 — full review` or `Round N — incremental sign-off`.
  2. **Threat model and contract boundaries:** who runs the code (the owner's
     local tool vs a public service), which inputs and faults are real and which
     are out of scope; for heuristics — the finite list of target classes.
  3. **A pointer to this protocol** (its path on this machine).
  4. In Round 2+: a short list of previous findings and exactly what changed
     (files, functions).

### 2.2. Close the whole class at once
Given a class finding in Round 1 (a missing guard, type check, escaping,
timeout), check and close **all similar sites in the diff** before Round 2, not
just the line from the example — otherwise Round 2 will inevitably find the
next one.

### 2.3. Round budget and ownership of KISS
- **Target budget: 2–3 rounds** (1 full review + 1–2 incremental sign-offs).
- The orchestrator, not the reviewer, owns KISS and a timely release.
- When no real `P1` remains after fixes and the reviewer proposes a synthetic
  edge case outside the threat model, or one that needs disproportionate
  infrastructure — **stop the loop**: decline the synthetic case with reasons
  (record it as a task or note if useful) and bring the change to the owner's
  result.

---

## 3. Brief templates

### Round 1 (`full review`)
```text
Round 1 — full review. Follow <path to skills/bounded-review/SKILL.md>.

Scope:
- Files / diff: <paths or commit range>
- Goal & contract: <what the change must guarantee>
- Threat model & boundaries: <e.g., local single-user tool on the owner's machine; real failures are API timeouts/429/5xx/empty JSON; no adversarial local attacker in temp folders>
- Verification command: <isolated test command>

Review rules:
- Report systemic issues by whole class in one pass (list all affected sites in the diff).
- Separate blocking P1 (and proportionate P2) from Non-blocking / P3 / Follow-up.
- Do not modify files.
```

### Round 2+ (`incremental sign-off`)
```text
Round <N> — incremental sign-off. Follow <path to skills/bounded-review/SKILL.md>.

Previous findings addressed:
1. <Finding 1> -> <what changed, file:line>
2. <Finding 2> -> <what changed, file:line>

Scope:
- Verify each addressed finding and check for regressions introduced by these edits.
- Do not re-audit untouched code except for genuine production P1 blockers; put any non-blocking items under Follow-up and issue APPROVE with follow-ups if no real blockers remain.
- Verification command: <isolated test command>
- Do not modify files.
```
