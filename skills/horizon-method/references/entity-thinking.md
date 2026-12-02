# Entity thinking — a framework for designing mechanics before code

A generalization of a framework forged on a live project (six maps in a row
were set with it — sharper inbox classes, quality walls passed on the first
try). The essence is **a programmer's thinking in boxes**: the domain is laid
out into entities, then you think through how they interact, what is born from
the interactions and what sits inside what. Any mechanic, feature or input
handling goes through this layout BEFORE code — code is written from a finished
entity graph, not the other way around.

**Its place among the laws.** The framework operationalizes the three-levels
rule and the principle of closed catalogs at the level of DESIGN: it answers
"which entities, roles and channels are really here" before the three-levels
rule asks "of which class is each of them".

## The frame: four questions

1. **WHICH boxes?** — inventory and nature of the entities.
2. **WHERE are the boxes?** — nesting and reachability.
3. **HOW do they interact?** — an operation as an interaction of boxes.
4. **WHAT is born?** — the outcome: changes, newborn boxes, presentation.

### Question 1. WHICH boxes?

- **Write down ALL entities — explicit and implicit.** Explicit ones are named
  by the words of the request; implicit ones are opened up by asking "with what /
  by whom / in what / on what is this physically done?". Implicit participants
  are the most valuable and the most often lost.
- **Determine the TYPE of each** from the domain's closed set of types. Entities
  are not only material: a project has its own catalog of types (for example:
  thing / living agent / informational / institutional / obligation), and each
  type has its own storage and its own reachability mode.
- **Lift to the class — both the entity AND the operation.** Mechanics deal not
  with an instance but with a class/axis. Red flag: an instance name in code or
  a catalog where the meaning calls for an axis.
- **The kind determines HOW a box responds to an action.** A new kind in the
  catalog → an EXPLICIT review of all consumers of the kind (gates, branches,
  special paths), not silent inheritance.
- **A box may have a life cycle.** A long-lived entity carries a CLOSED ladder
  of states; each transition is an event in the journal; the catalog of
  operations covers ALL live states. Silent expiry is forbidden: expiry is an
  event with presentation. ALL readers read the fate (the expired is dead for
  reading too); death leaves a trace for presentation.
- **One box — one body.** Before introducing or fixing an entity, collect all
  its half-incarnations in the code (stores, flags, slots, deposits). Several
  parallel half-boxes of one type is a red flag "the entity is smeared": reduce
  them to one body.

### Question 2. WHERE are the boxes?

- **Boxes sit in boxes — nesting = reachability.** Each TYPE has its own
  reachability mode (matter — co-location; knowledge — "the system knows"; an
  institution — through the holder of a role).
- **Every participant must be reachable in its mode.** Unreachability is
  resolved ONLY by honest paths from the catalog: **a refusal with a name and a
  direction to the source**, **a question** to the user, **degradation to a
  neighboring channel** (also a catalog member, not an emergency move). NEVER
  silent fabrication of presence or execution "as if it had been there".

### Question 3. HOW do they interact?

- **Roles from a closed catalog** (agent, patient, instrument, addressee,
  beneficiary…). An operation is not a box but an interaction node of roles.
- **The removal test of necessity:** mentally remove a box — the operation
  becomes impossible → a mandatory participant; still possible → an optional
  modifier. Necessity is dictated by the physics of the operation, not by the
  grammar of the request.
- **A role places requirements on a participant's axes;** fitness is checked by
  the kind's axes, not by listing instances.
- **A participant has a cardinality** {one | count | all}; "all" is a
  deterministic per-item enumeration of the scope through an existing path.
- **The execution channel is chosen by a PAIR: operation class × participants'
  kind.** A default channel is forbidden: an unknown combination → an honest
  question, not "the nearest similar path".
- **A living participant has a will and a state:** an operation on an agent goes
  through its decision or contest; state is an input to existing primitives;
  modifiers carry a trade-off, not a flat bonus.
- **An input is not always an operation.** A request may be a wish, a question,
  a state — each type has its own lane, and every one is a full move of the
  system. The answer to an unreachable wish is a lead (name the missing box and
  its owner), never execution on the user's behalf.

### Question 4. WHAT is born?

- **The outcome = deterministic changes of the boxes' state,** each an event in
  the journal from a closed catalog. Red flag: an operation "completed" with one
  presentation while the state of no box changed — a cutscene, not a mechanic.
- **Interactions GIVE BIRTH to boxes:** events, traces, obligations, reputation
  records. Newborns are full entities feeding the system's institutions; the
  trace of an outcome is mandatory where the class provides one.
- **The law counts, the will decides:** the numbers of an outcome are the
  system's deterministic rules; the living participant or the model decides only
  consent and choice, never the number.
- **Projection into presentation — the graph is visible to the user:** every
  modifier names its cause with a closed label; every refusal — its cause AND a
  way out; a shortage — a direction to the source. Blind penalties and silent
  refusals are forbidden.

## Scope and reverse application

**Scope.** The framework is for designing the domain's MECHANICS (entities,
interactions, outcomes). Infrastructure findings (flakes, latency, adapters)
and pure measurement questions are not laid out with it — their own laws govern
them (measurement above guesswork, the TODO inbox). Do not force the lens where
there is no entity graph.

**The reverse (diagnostic) application is the heart of corpus rethinking.** The
framework also works on EXISTING defects: each inbox entry is classified by the
VIOLATED question — a box's type/kind confused (1), the reachability mode failed
(2), role/channel/filler (3), the outcome did not touch or did not give birth to
the proper boxes, or the presentation is mute (4). Several entries with the same
violated question = ONE class and one root — fixed as a class, not entry by
entry. This is the mechanism for grouping the inbox into classes when setting a
map.

## The walk-through checklist (before code — answer all of it)

1. All boxes written down, implicit ones opened up?
2. Each has a type, kind, class/axes (not an instance)?
3. For each — a reachability mode and an unreachability path from the catalog
   (refusal-with-direction / question / degradation)?
4. Roles assigned; participants separated from modifiers by the removal test;
   roles' requirements on axes named; cardinality accounted for?
5. Channel chosen by the pair (operation class × participants' classes); no
   default?
6. The will and state of living participants included; modifiers through
   existing primitives, with a trade-off?
7. If the input is not an operation — its own lane, a full move, a lead to the
   owner of the missing link?
8. Outcome: which states change, which boxes are BORN, what does the law count,
   what does the will decide?
9. Presentation: cause labels, ways out, leads — does the user see the graph?

## Integration into the horizon method

- **Bootstrap:** instantiate a PROJECT version of the framework (its own catalog
  of entity types, roles, reachability modes, a reference walk-through of one
  example) in the project's docs and make it mandatory through `AGENTS.md` — the
  generalized reference stays a model; the project version is what works.
- **Rethinking:** the inbox is classified by the violated question (the reverse
  application above) — the map's classes are born from this layout.
- **Map:** every mechanics organ in `PLAN.md` stands on a finished graph layout
  (which boxes, where, the channel, what is born) — not on prose like "make it
  work".
- **March:** no mechanic goes into code without the checklist walk-through; red
  flag — design started from code or a prompt without a layout.
- **Evolution:** the project version of the framework is a living document with
  a version history; a march's class lesson that refines the framework (a new
  point of a question, a new consequence) is added to it, as laws are added to
  the constitution.
