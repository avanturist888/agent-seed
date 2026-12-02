---
name: horizon-method
description: The horizon method — a discipline for developing a complex product through iteration maps. Inbox of rough edges → corpus rethinking by class (the classifier is the entity-thinking framework) → a horizon map with a law and organs → a march to the end with measurement above guesswork → audit and archive. Use when the owner asks to set up the horizon method on a project, says "rethink" / "go" / "new horizon" / "plug in the horizon method", or wants to organize long-running product development the horizon way.
---

# The horizon method

A discipline forged on a live project (14 horizons closed in one month): how a
small crew — a visionary owner and an executing agent — can steadily turn a
complex idea into a working product without losing findings, direction or
honesty. The core is here; the full laws with red flags are in
`references/laws.md`; the entity-thinking framework (laying out the graph
before code, plus the inbox classifier) is in `references/entity-thinking.md`;
the discipline of LLM features is in `references/llm-discipline.md` (read it
ONLY if the project has LLM components).

## The life cycle (the main loop)

```
LIFE (live runs, stress tests, real use)
  └─> INBOX (project task board, or TODO.md when no board exists: anchor + gist + why deferred)
        └─> "rethink" (owner's directive)
              └─> CORPUS READING of the inbox by class (not one entry at a time!)
                    └─> HORIZON MAP: PLAN.md (law + organs) + ARCHITECTURE.md (bones)
                          └─> "go" (owner's directive)
                                └─> MARCH: organ after organ to the end of the map, no stops
                                      └─> AUDIT ai-docs/audits/ + ARCHIVE the map + LIFE again
```

Two words from the owner drive everything: **"rethink"** — read the inbox as a
corpus and set a new map; **"go"** — march to the end of the map with no
intermediate questions ("don't wait for a command, keep going until the plan is
done"). Between them the agent does not invent work for itself or widen the
scope on its own.

## The method's files (the skeleton of any project)

| File | Role | Rule |
|---|---|---|
| Project board (e.g. Backlog.md; `TODO.md` only if the project has no board) | inbox of rough edges | anchor `file:line` + gist + why deferred; one queue per project, NOT a second parallel board |
| `PLAN.md` | map of the CURRENT horizon | law + organs I..N with statuses ✅/🔨/🌱; one map at a time |
| `ARCHITECTURE.md` | bones under the map | diagnosis in one paragraph + "what already stands right — DO NOT touch" + bones + order |
| `ai-docs/audits/<name>-<date>.md` | narrative of the march | numbers, class lessons, observations for the owner |
| `ai-docs/<name>-closed.md` | archive of eaten maps | a copy of PLAN.md at closing |
| `AGENTS.md` (+ one-line `CLAUDE.md`: `@AGENTS.md`) | the project's constitution | laws and rules every session must follow |

## Setting a map (on "rethink")

1. Read the WHOLE inbox (the project's task board, or `TODO.md` when no board
   is configured) as a corpus. Do not fix entries one by one —
   ask of each: "what is this a particular case OF?" (the three-levels rule) and
   group them into CLASSES. The classifier is the entity framework
   (`references/entity-thinking.md`, reverse application): each entry belongs to
   the VIOLATED question (type/kind of the box · reachability · role/channel ·
   outcome/presentation); several entries with the same violated question = one
   class and one root.
2. Scout the facts with numbers BEFORE setting the map: a map stands on
   measurements and reading code, not on the memory of pain. For a mechanics
   class, scouting includes laying out the entity graph (which boxes, where they
   sit, the channel, what is born) — the map's organs stand on a finished graph,
   not on prose like "make it work".
3. A map = an **image name** (a bodily metaphor of its spirit: "Steady Hand",
   "Sharp Eye", "Even Breath") + a **new LAW** (one invariant sentence the
   horizon adds forever; earlier laws are not repealed) + **organs** (3–7 large
   pieces, each: Ideal → Invariant → Path of stages) + **order** (the burning and
   risky first; robustness before speed; measurement before the edit).
   **Law hygiene (a lesson of ~30 horizons):** laws accumulate and blur
   attention — a particular case ends up next to a general principle. Keep a
   SUMMARY document in the project that reduces the laws to a small number of
   PILLARS (general invariants, ~5–7); a new map's law is first reduced to a
   pillar ("a consequence of pillar X: …") and written under it; a NEW pillar is
   a pivot-level event, not an ordinary map. A session's attention holds the
   pillars; law numbers are history.
4. Archive the previous map into `ai-docs/*-closed.md`, link absorbed inbox
   cards to map N (or mark the `TODO.md` header if using a flat inbox), commit
   `map(N): …`.
5. Do NOT take into the map: accepted limits ("fix when it hurts") and questions
   that need the owner's decision (those go to a "Beyond the map" section plus an
   explicit mention in the report).

## The march (on "go")

- **Organ after organ, stage after stage.** Each stage: measure/bench → code →
  verification (unit/live) → green build+test → commit. The repository is green
  after EVERY commit; commits go to the working branch, no feature branches.
- **Mechanics pass the entity-framework checklist before code**
  (`references/entity-thinking.md`, 9 questions) — code is written from a
  finished graph of boxes, not the other way around. Red flag: design started
  from code or a prompt without a layout; an entity without a type/kind; a
  "default" channel; an outcome that changes the state of no box.
- **Scouting ≠ a bite** (a mortal sin — see laws.md): having found "where to
  fix", you must bite off the first stage for real right away. A document on
  "how it should be done" without working code is a brush-off.
- **Measurement above guesswork:** every "better / worse / no effect" is a
  before/after number. A negative measurement is a full result: recording
  "rejected by measurement" is cheaper than believing.
- **An orthogonal finding on the way** → immediately into the project's inbox
  (its single task board, or `TODO.md` if no board exists) with an anchor (not
  in your head, not an inline TODO in code, not in the prose of a reply) — and
  continue the march. A defect IN what you are building now is fixed now.
- **Honest scope:** "ate 3 stages of 5, they work" (with code in the repo), not
  "done" for an easy slice and not "the foundation is laid" for zero code.
- **The end of a horizon** — a live end-to-end run and provocations from inbox
  patterns, an audit with numbers and class lessons, updated map statuses,
  archive, memory, a final commit `map(N): … eaten`.

## Bootstrapping a new project

1. Create the file skeleton (table above) and set up `AGENTS.md` (with a
   one-line `CLAUDE.md` containing `@AGENTS.md`) with the laws from
   `references/laws.md` (copy the relevant sections — the constitution must live
   IN the project and load with every session, not in the skill). Instantiate a
   PROJECT version of the entity framework (modeled on
   `references/entity-thinking.md`: its own catalog of types, roles and
   reachability modes + a reference walk-through of one example) and make it
   mandatory through `AGENTS.md`; extend it in versions from the class lessons
   of marches.
2. The first horizon is set not from the inbox (there is none yet) but from the
   product's VALUE CORE: "which live end-to-end scenario will prove the product
   is alive?" — the first map builds a vertical slice up to that scenario.
3. Build a **live verification tool** right away (like a live regression:
   scenarios on the real stack, run automatically with one command) — it is the
   quality gate of every march and the main supplier of the inbox.
4. As soon as a repeatable process with a number appears, make the number
   first-class (a metric in code, not in your head).

## Roles and the owner's directives

The owner sets the direction, makes the starred decisions (price / risk /
taste) and gives directives; the agent executes them whole and reports
honestly. Lasting directives that proved themselves (details in laws.md):
- **Clarify intent instead of refusing or acting on your own** — an ambiguous
  request is a question with options, not a guess.
- **Don't offer "two chairs"** — ONE recommendation + action; ask the owner only
  when the choice is really theirs.
- **No pre-existing problems** — "it was broken before me" is no excuse: the bug
  is recorded and solved.
- Decisions that override something measured are not re-made without a new
  measurement.

## When to read the references

- `references/laws.md` — ALWAYS at bootstrap and when setting a map; when in
  doubt "have I done enough?" — the sections on completeness and the elephant.
- `references/entity-thinking.md` — at bootstrap (instantiate the project
  version), at every "rethink" (the inbox classifier) and before designing any
  mechanics (the walk-through checklist). If the project has its own version of
  the framework, that version rules; the reference stays a model.
- `references/llm-discipline.md` — if the product makes LLM calls: before
  designing any LLM feature, any prompt, any "the model can't".

## Operational pitfalls of autonomous marches

- Launch long-running live processes (a server, a live test wall) DETACHED
  (`setsid nohup … & disown`) — an agent's background tasks may be reaped at the
  end of a turn; read progress from a log file, not from the task.
- A watcher on `pgrep -f "<pattern>"` matches ITSELF (the shell's command line
  contains the pattern) — wait on the exact process line or use the bracket
  trick `[l]iveregress`; `pkill -f` with your own pattern kills your own shell —
  same trick.
- Free ports by the listener's PID (`ss -ltnp`), not by process name: `go run`
  leaves a compiled child binary under a different name.
- Under an "N cycles" directive, each next map is born from the live gates of
  the previous one — the gates are the main supplier of the inbox once it is
  drained.

## Pitfalls of multi-stage overnight pipelines

- **A marker in a REUSED log reads as your own.** A stage waiting for
  `grep -q DONE|FAIL` in a shared log file, when RESTARTED, instantly finds the
  marker of the PREVIOUS attempt and starts at the wrong time — in a live march
  this shut down another server under a running bench and killed the tail of a
  baseline. Cure: remember `BASE=$(wc -l < log)` at the start and look for the
  marker ONLY in `tail -n +$((BASE+1))`.
- **Editing a bash script that is RUNNING right now.** bash reads the file on
  from a byte offset — inserting lines mid-run breaks parsing halfway through a
  word ("syntax error near unexpected token"). Edit a copy, or after the process
  exits.
- **`cut -c` cuts BYTES**, not characters: truncating a non-ASCII string yields
  broken UTF-8 on which any later reader fails (`UnicodeDecodeError`). Clean the
  tail with `iconv -f utf-8 -t utf-8 -c`; open report readers with
  `errors="replace"` — a table does not stop being a table because of one byte.
- **When killing by pattern, exclude YOURSELF.** `pgrep -f "<pattern>"` also
  matches your own shell (its command line contains the pattern): a loop
  `for p in $(pgrep -f …); do kill $p; done` kills itself FIRST and never reaches
  the real targets — which keep living and fight the new run for hardware (live
  march: three `llama-bench` at once, garbage numbers). Cure: the bracket trick
  (`'lb-gri[d]'`) or filter with `grep -v $$`. Check the result (`pgrep` after
  kill) rather than trusting "the command went through".
- **A `timeout` ceiling per UNIT of work, not per average.** One ceiling for all
  corpora gives `rc=124` where a corpus is simply longer, and the row looks like
  a FAILURE of the layer even though it is healthy. Mark a truncated row
  explicitly ("partial") and leave it out of the verdict.

## A parallel march with agents

When the owner says "the independent parts — to agents", the map is executed by
organ-agents in isolated git worktrees, while the coordinator holds the map,
the merges and the live measurements.

- **Cut organs by overlapping FILES, not by meaning.** Two organs in one package
  at once = a conflict in every merge; an organ whose package a working agent
  touches waits for its wave. The live stack (a model, benches) — ONE executor at
  a time, and nobody builds next to a loaded model.
- **Start each agent in a fresh worktree created from the current working
  branch/commit** (never run `git reset --hard` on a reused checkout without
  checking `git status` first, or you will wipe uncommitted work). The second
  line of the assignment: "files the neighbors touch are not yours".
- **Only the coordinator writes the inbox, map, audit and memory**; an agent
  returns findings in its report with an anchor. Otherwise every agent edits
  shared queue/plan files and merges drown in document conflicts.
- **Merge by cherry-pick, stopping at the first conflict, with a FULL check after
  each branch.** A textual conflict shows at once; a semantic one (a test on a
  removed port, a config example with removed keys, one organ's guard against
  another organ's code) surfaces only in a full run. Resolve a conflict by
  keeping BOTH invariants, not by picking a side.
- **An agent merged LATER rebases itself** — tell it what landed in the working
  branch and which signatures changed: it knows its own cuts better than the
  coordinator.
- **An agent's tests run in the foreground.** An agent waiting for the output of
  its background task stops without a report; a dropped API connection takes
  down all agents at once — trees and commits are intact; wake them with
  "continue from where you were".
- **A regression after merges is judged by an A/B pair on ONE snapshot of the
  world** (a copy of the data before migrations, the old binary from a separate
  tree, the same series of moves), not by one test wall: suspicious behavior
  almost always turns out to be old.
- **An agent's test can cement a bug** — an assertion contradicting the comments
  on its own fields is checked at merge time, not accepted as a guard.
- The coordinator's language server pulls in the modules of every agent tree and
  bloats to gigabytes — with tight host memory, shut it down and watch committed
  memory, not only free RAM.
