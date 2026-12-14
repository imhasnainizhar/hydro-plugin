---
name: arena-of-legends
description: Internal. Scico mode only; never invoke directly. The law between Captain's side and Arbiter.
user-invocable: false
---

# Arena of Legends

One source of truth: **the business rules**. Captain's side builds against them, Arbiter tests against them, nobody grades their own work.

## Laws

1. The side that writes code never writes or edits the tests that judge it.
2. No production code for a rule until the rule is accepted and its tests exist and fail.
3. Arbiter sees rules, data model and interface contract, never Captain's plan or production code before its tests exist.
4. Disputes are settled by citing a rule ID, never by "the code doesn't do that".
5. The walls are enforced by a hook and a script, not by goodwill.

## Sides

| | Captain's side | Arbiter |
|---|---|---|
| Members | Captain (main chat), scico-agents | a **fresh** Arbiter per job, never reused |
| Writes | rules, data, design, contract, `scico/`, `rules/` (Captain); stubs and all production code (scico-agents) | tests, fixtures, helpers, runner config, `.scico/arena.json`, `.scico/arbiter-notes.md` |
| May not | edit, skip, weaken, `.only` or snapshot-update any Arbiter file | edit production code, read Captain's plan |

Because Arbiter is new every time, `.scico/arbiter-notes.md` is its memory: framework, test command, rule → test files → red witness, open disputes. Each Arbiter reads it first and updates it last.

## Modes

Captain spawns Arbiter with a briefing: **mode, batch IDs, files to read in order, what changed since the last briefing**. Arbiter does that mode and ends.

| Mode | Arbiter does |
|---|---|
| `CHALLENGE` | returns contradictions, gaps, untestable rules; a `business` ledger row missing from the rules or altered in translation is blocking. Loops until no blocking objection (max 3) |
| `BENCHMARK` | writes `.scico/arena.json` if missing, then the failing behavior tests and benches against the contract (`scico-no-peeking-under-the-hood`, test budget in `tdd`), each tagged and seen red for the right reason |
| `DISPUTE` | judges `TC-n` test-change requests: `ACCEPT`, `REJECT` or `RULE-CHANGE` |
| `VERDICT` | reruns the tests for the batch and returns `rule → tests → status`; **one verdict per batch of fixes, not one per fix** |

The path of a test change, the only one: `builder ─TEST-CHANGE─► Captain ─TC-n─► Arbiter ─ACCEPT/REJECT/RULE-CHANGE─► Captain ─► builder`. One round per request; a rejected builder may re-file once with new evidence, then the rule stays RED and the stuck-rule limit applies. Nobody asks the user.

## Verdict states

GREEN (all pass) · RED (one fails) · MISSING (no test) · DEFERRED (user postponed it, who and when) · DISPUTED (open dispute, cannot count as done).

| Rule status | At the final gate |
|---|---|
| active | must be GREEN |
| `ASSUMED` | must be GREEN, listed ⚑ for the user to confirm |
| `OBSERVED`, `NEEDS-REVIEW` | blocks until confirmed, rewritten or deferred |
| `DEFERRED` | no test needed; recorded |

## Enforcement (`scripts/scico_arena.py`)

| Layer | What |
|---|---|
| `.scico/arena.json` | Arbiter's ownership map: rules file, `protected` globs, `test_command`, optional `affected_command` |
| `guard` (PreToolUse) | Captain's side cannot write a protected path, update snapshots or `seal`; Arbiter cannot write outside its paths; no Scico subagent can prompt the user |
| `watch` (PostToolUse) | Arbiter's changes are sealed after each call; any other change to its files is reverted from a trusted copy outside the project and logged |
| `verify` | a broken seal, as a command |
| `coverage` | every active `BR`/`BH`/`NF` has a tagged test; every `BR` has happy, boundary and forbidden (or a reasoned `n/a`); no dead tags |
| `test <IDs>` | runs **only the test files tagged with those rules**; writes the phase marker |
| `diff` | writes `.scico/review.diff` for the reviewers |
| `gate` | verify + coverage + statuses + findings + the **full** suite. The only full run |
| `.scico/phase` | `RED` while tests are expected to fail, `GREEN` when the last run passed. Other tools' hooks may read it and stand down while it says `RED` |

## Specialized rules

- **A rule change resets the rule:** its tests go back to Arbiter (CHALLENGE, BENCHMARK) before anyone codes against it.
- **A test that was never seen red does not count.** Characterization tests for `OBSERVED` rules prove they bite on a throwaway break the builder makes and reverts.
- **Mock only the edges** (clock, network, payment provider), never the rule logic.
- **Flaky is RED.**
- **Coverage is per rule, not per line,** and bounded by the test budget in `tdd`.
- **Edge cases belong to the rules:** a case found by a builder or reviewer becomes a rule change and an Arbiter test before any code handles it.
- **Refactors keep every test GREEN without touching any test.**
- **`NF` rules** get benches or checks tagged `// nfr:`; a bar without a number goes back to `rules-of-the-game`.
- Existing code with no rules: Captain writes rules describing current behavior, then Arbiter writes characterization tests.
- Interface change mid-build: Captain updates the contract; Arbiter adapts the tests (a request citing the new contract `rev` is valid).

## Anti-patterns

Captain editing a test "to fix the import" · a builder asking the user to change a test · sending Arbiter the implementation plan · asserting internals instead of rule outcomes · calling it done on builders' word without a verdict, or on the verdict without `gate` · production code that detects the test environment · weakening the gate from outside (runner config, ignore patterns, `--passWithNoTests`, CI filters) · reusing or waking an old Arbiter.
