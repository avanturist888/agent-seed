# The discipline of LLM features — for projects with LLM components

Forged on a product where a small local model (4B) runs a living world. The
principles scale: the weaker or cheaper the model in the hot path, the stricter
every edge must be; with a strong model the same principles give reliability and
lower cost.

## 1. A deterministic core, the LLM at the edges

**The heart of the approach:** the LLM CLASSIFIES / CHOOSES from a closed
catalog (where possible under a grammar or structured output: it physically
cannot produce an option outside the list); the CORE COMPUTES the deterministic
consequences by the chosen key; the choice is JOURNALED (a replay reads the key
and does not call the model again). Richness comes from a LARGE closed catalog
and composable rules, not from free generation of mechanics.

**The edges:** the LLM at the INPUT (perception: parsing, classification,
choice) and at the OUTPUT (narration / rendering of facts that already happened
— "facts before prose"). Between them — deterministic code. Code does NOT
compose prose for the user verbatim (fact skeleton → LLM render); the LLM does
NOT decide mechanics in the core.

**Red flag:** a runtime call freely decides consequences; code formats a
full human sentence and sends it to the user bypassing the render.

## 2. No binding to natural-language words in the core

The core does not branch on words of raw text (`contains(text, "word")`, lists
of signal words, stem/prefix matches, Levenshtein and any homemade string
similarity metrics — all of this is stolen perception). The core computes by
KEYS the model has already chosen. Owners of word comparison: semantics → an
embedder (threshold calibrated by a bench), morphology → dictionary forms / an
engine, reference → the grounding layer. A lexical prefilter "to save a call" is
forbidden: call the layer unconditionally or gate on STRUCTURE (a classified
key).

**Red flag:** a list of words in a condition that has to be EXTENDED whenever
"it didn't work" — the drift itself proves it is a crutch.

## 3. The anatomy of perception: layers by ontology

- **One type — one layer.** Input perception is a stack of narrow calls, each
  doing ONE thing. Several ontological types in one call = a tangle: the layers
  fight, part of them drops out.
- **One truth among mutually exclusive ones — ONE choice from a catalog** (not
  N binary probes: two "yes" answers to exclusive questions are a collision the
  catalog rules out by construction). Splitting follows from orthogonality, it is
  not dogma; a bench decides both sides.
- **The model REVEALS seams:** if the model steadily drops something in a layer,
  it is almost always an entity of ANOTHER layer, not "the model is weak". Don't
  push with the prompt — ask "is this even this layer's job?".
- **A model failure = a design diagnosis:** if it steadily fails, FIRMLY rethink
  the concept toward splitting. Ask "how many DIFFERENT truths am I asking for in
  this field?" — more than one → cut into orthogonal axes. A prompt see-saw over
  2–3 iterations = a bundle; stop tuning.
- **The answer space must contain the truth:** without an abstention member
  ("none", "unreadable", "not in the catalog") the grammar FORCES a lie — every
  closed choice carries an honest bottom. A stable 0/N on a class = a missing
  catalog member.
- **Don't amputate openness without a measurement:** "a small model can't handle
  free-form" is a guess; often it can, if there is exactly one job in the call.
  Non-determinism ≠ irreproducibility: journal the result that came out.
- **A structural fact is decided by structure, not by the model:** the word
  count of a line, the adjacency of already classified keys in a parsed move are
  not perception questions. A prompt see-saw on a structural fact signals that
  the answer already lies in the structure: a length gate, a composition of keys
  — zero new calls (in one project this removed two "accepted limits" of earlier
  marches).
- **A prompt cannot break a real fusion — solve it with the CONSUMER's
  structure:** when a phrase carries two truths in one slot (form of the act ∥
  force of the act) and the first prompt edit did not break it (measure!), don't
  push a second one — let BOTH members lead the consumer to the same judge
  (widen the gate, and mark the slot as an allowed alternative in the corpus).
- **The failure path is a cheap place for a smart probe:** a narrow LLM call
  gated on the core's closed FAILURE verdict costs zero on a healthy move and
  covers the whole class on a sick one (for example, "does the next step depend
  on the one that fell through" is asked only after the verdict "no means").

### Test leakage into a prompt is caught by a mechanical scan

The "example ↔ test corpus" check must happen AT THE MOMENT a prompt is edited,
but human discipline leaks: set up a SCANNER (a script: all quoted examples from
prompt constants × all phrases of the bench corpora, intersection of normalized
stems) and run it as a guard. In one mature project the very first run revealed
~30 core leaks accumulated over cycles (the corpora were written after the
prompts). The line when triaging hits: a defining MARKER of a closed vocabulary
("instead of this", "otherwise", "no") is legitimate — the test applies it to
different phrases; an ILLUSTRATION of an open class whose core matched a case is
a leak — change the example (not the case). After cleaning, re-measure the whole
affected batch: metrics that rested on memorizing the test will drop — and that
drop is the truth.

## 4. Bench first — every prompt through a bench BEFORE integration

No prompt goes into production code without an isolated bench on the real target
model: the harness calls the layer's function directly, auto-scoring on one
field, N samples (to see instability), structurally different cases — positives
of every subtype, negatives, FALSE FRIENDS. A prompt wired straight into the
pipeline hides its failure in the neighbors' noise. The bench stays a
regression harness forever.

## 5. Test leakage into a prompt is a mortal sin

Never put into a prompt a phrase or example you test on: the prompt "passes" by
MEMORIZING the test, and the metric becomes a lie. Distinguish:
- **A defining marker of a closed vocabulary** (a signal word the layer
  classifies by) — allowed and necessary; the test applies it to DIFFERENT
  phrases.
- **An illustration of an OPEN class** (an example of a feeling, a name, a
  wording) — must be held out from the test set, including paraphrases.
Procedure: (1) check every prompt example against the corpus; (2) the removal
test — remove the example and re-measure: a drop = the prompt was memorizing,
and the drop is the truth; (3) don't trust a high metric until the removal test
passes. An automatic guard helps too: a test checking that bench-corpus lines do
not appear in prompts.

## 6. Preparation ≠ performance (PREP ≠ PLAY)

Rich content is authored OFFLINE by a strong intelligence (or a pipeline behind
quality gates) into data / fixtures; the runtime model RUNS what was prepared:
chooses, moves, renders. The runtime does not author full narrative or
consequences — a consequence is always a REAL mechanic from the catalog, prose
only describes what happened. A fallback that fabricates content when the LLM
fails is forbidden: availability is a cross-cutting concern; the feature
propagates the error.

## 7. Cost and robustness are first-class quantities

- A meter on every LLM call (layer name + phase + wall-clock including queue)
  from day one: without a per-layer cost map any optimization is a guess.
- On one GPU, slots / parallelism SHARE throughput rather than multiply it: the
  total work is constant; reduce the volume (catalog anatomy, structural gates)
  or overlap with human pauses (show early feedback, catch up in the background —
  the gain in perceived latency lives only where the user reads or thinks).
- Distinguish failure classes of the inference stack: a process crash ≠ a false
  death of a health check under load (a check is a monitoring signal, not a
  kill switch: the last chance is the call itself). A live run under load is the
  only proof of robustness.

## 8. Text precision: point, don't retype

A model RETYPING the text of a user or a source corrupts it (names, forms,
numbers). Layers must POINT at spans of the source (choice, boundaries,
anchors), and code takes the verbatim slice. Tempted to "patch up" a drifted
output with a similarity metric → cure the re-emission, not the distance.

**Measure an output protocol on a SEPARATE axis: "is it used at all".** When you
introduce markup or markers into a model's answer (name labels, tags, spans),
the first bench must measure the share of answers where the protocol is applied
at all (tags > 0), not only the final quality: the final axis may rest on an
adjacent path (the model copies the name letter by letter, and short names come
out clean) while the mechanism is DEAD. A lesson from one project: "95% purity"
of stand-off markup stood for a long time on an answer grammar that physically
forbade the label's characters — 0 labels in 178 replies, revealed only by a
bench with a bypass axis. Check the CHANNEL too (grammar / format / characters),
not only the prompt. The marker format (brackets, nature of the key, carrier of
the form) is chosen by bench arms, not by taste: a name key with a short head
beat a kind key many times over; double square brackets beat curly and angle
ones.

## 9. A layer failure = an entity knocking on the wrong door

When a layer steadily (0/N) refuses to accept an entity, it is almost never
"tune its prompt more": the entity belongs to ANOTHER layer. First ask "which
layer already has a home for this class?" — a mature system most often accepts
a new member into an existing catalog selector without a single new mechanism
(and guard the selector edit with a regression run of the neighbors: the new
member must not become a magnet for others' cases). Tuning against a stable zero
is overfitting; moving it to the right layer is the solution.

## 10. Cardinality gets flattened in "harmless" normalizations

A layer that rewrites a slot with ONE canonical value (canonicalizing a name, a
default choice, "the first match") silently destroys the plurality that the
lower layer honestly recognized. Every canonicalization must first ask "how many
referents are under this text?" — a set has no single canonical name; the slot
must keep the user's words for a set consumer. Symmetrically: a counter on top of
a deduplicated journal counts only DISTINGUISHABLE records — dedup silently eats
impersonal terse facts and nothing accumulates; the source must write
specifics.

## 11. A prompt must explain ALL fields of the decoded schema

A grammar (constrained decoding) forces the model to fill every field of the
schema — and the first UNEXPLAINED fields become a channel for chain-of-thought
that spills into neighboring content fields ("content" holding reasoning about
the task instead of a line of dialogue). Symptom: meta scraps in live output
with a green bench. The fix is not to "forbid meta" in the prompt (it doesn't
work) but to align the prompt with the schema: every field named and explained,
reasoning given a legitimate channel (a thought field). Check ALL consumers of a
shared schema — it is a seam of the class, not of one call.

## 12. A gate on one of two paths is half a gate

An anti-confabulation check (or any check) standing on one branch of a fork
silently lets the same class through the neighboring branch (the presence gate
lived on the effect path and was silent on the fizzle path — "fetch something
that doesn't exist" rendered as success). Fix it AT THE FORK: all roads leading
to one outcome must converge on one law. Related: "a law is a property of the
OUTPUT, not of one resolver" (every path that produces a referent or an outcome
holds the invariant itself).

## 13. Gate output — to a file in full, not to tail

Truncating the output of live gates (`| tail -N`) loses the final summary (p50,
run count) if it is printed before the tail. The wall's number cannot be
recovered — a run costs tens of minutes. Always: the full log to a file, the
summary via grep.

## 14. Cutting a schema field: migrate readers BEFORE changing the contract

When an overloaded schema field is cut into axes (the rule "how many truths are
in one field"), the order of stages is mandatory: (1) role getters exposing the
OLD per-type contract; (2) migration of all consumers to the roles (build+test
green — semantics unchanged); (3) the schema/prompt change then changes only the
getters. The reverse order (schema first) leaves consumers reading a field whose
meaning has already moved — the build is green, the semantics are broken. A live
case: cutting one overloaded topic field into thing / deed / manner touched 50+
reads.

## 15. A bench checker's expected words — stems, not word forms

Coverage by a fixed-length stem prefix lies on an inflected language: Russian
inflection changes even the 5th letter ("окунь/окуня", perch; "хлопать/хлопнуть",
to clap / to clap once) — false failures lower both the baseline and the after,
masking the real shift. Put the word STEM in the expected list ("окун", "хлоп");
a defect of the measure is fixed with the same rigor and priority as a defect of
the code — before trusting a number, break down the COMPOSITION of failures
(measure or model).

## 16. Carrying a winning mechanic to a neighboring path is a hypothesis again

A mechanic measured green on one path becomes a HYPOTHESIS again when carried to
a neighboring path and must go through the bench-first cycle — it may lose to the
baseline. A live case: stand-off name markup gave the narrator ~95%, but carried
into the mouths of characters it gave 50% against a 60% baseline — in a creative
line the model avoids labels or copies a name from the lore and corrupts it;
form hints don't hold either. Why the paths differ: the narrator's material is
densely cleaned up with labels and the task is a retelling; a character's line is
creative. Rules: (1) three arms (base / mechanic / alternative) on ONE harness
before connecting to production; (2) a negative result is a full outcome of the
organ ("rejected by measurement"): the production hookup is dropped and the limit
documented; (3) a measure on creative text must forgive legitimate workarounds (a
common-noun retelling instead of a name is living speech, not corruption).
