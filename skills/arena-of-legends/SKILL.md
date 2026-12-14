---
name: arena-of-legends
description: The law of a Scico session. Cross-verification protocol between Chief, who defines business rules, data and design and builds the code, and Co-Chief, who independently turns the rules into tests the code must pass. Defines the roles, rounds, modes, dispute handling and the verdict. Use for any feature with business logic, and whenever Chief and Co-Chief disagree.
---

# Arena of Legends

One source of truth: **the business rules**. Chief builds against them, Co-Chief tests against them, and nobody grades their own work.

## Principles

1. **Separation of powers.** The side that writes the code never writes or edits the tests that judge it.
2. **Rules before code.** No production code for a rule until that rule is accepted and its tests exist and fail.
3. **Independence is protected.** Co-Chief sees the rules, the data model and the interface contract, never Chief's plan, design notes or production code before its tests exist.
4. **Evidence over argument.** Disputes are settled by citing a rule ID, never by "the code doesn't do that".
5. **Enforced, not promised.** The walls between the sides are checked by a hook and a script (below), not by goodwill.

## Sides

| | Chief's side | Co-Chief |
|---|---|---|
| Members | Chief (main chat; orchestrates, writes no production code), scico-agent (the builders) | Co-Chief only (one standing agent per session) |
| Writes | rules, data model, design, interface contract and the `scico/` and `rules/` files (Chief); stubs and all production code (scico-agents) | tests, fixtures, test helpers, test-runner config, `.scico/arena.json`, `.scico/cochief-notes.md` |
| Reads | everything | rules, data model, interface contract; production code only after its tests exist |
| May not | edit, skip, weaken, `.only` or snapshot-update any Co-Chief file | edit production code, or read Chief's plan |

## Rounds and modes

1. **Rules.** Chief writes `scico/business-rules.md` (and files each related decision in its own `scico/` category file) with business rules (`BR-01`…) and desired behaviors (`BH-01`…). Each rule names an actor, condition and outcome, and is testable (`model-the-business`).
2. **Challenge** (`MODE: CHALLENGE`). Co-Chief returns contradictions, gaps and untestable rules. Chief amends the rules. Loop until no blocking objection is left, before the user's go. At most 3 loops; if one objection survives them, the user decides before the go, or Chief takes the stricter reading as `ASSUMED` after it.
3. **Interface.** Chief writes the interface contract (`architect`): `scico/interface-contract.md` plus stub code for every public entry point a rule is observed through (functions, routes, CLI commands, error types). Stub bodies only throw `NotImplemented` (or `todo!()`). This is TDD's "smallest code": it lets the first red be an assertion instead of an import error. The contract holds signatures and error types only, never the plan.
4. **Benchmark** (`MODE: BENCHMARK`). Co-Chief writes behavior tests (`scico-no-peeking-under-the-hood`) against the contract, tagged with the rule ID and, for a `BR`, the kind (`// rule: BR-04 [boundary]`, `// behavior: BH-02`, `// nfr: NF-01`). Each `BR` gets `happy`, `boundary` and `forbidden` tests from `tdd`'s edge-case sweep, or a kind marked `n/a: <reason>`. Each must **fail for the right reason**: an assertion or `NotImplemented`, not an import or compile error. Co-Chief records each test's first failure line in `.scico/cochief-notes.md` (the red witness), Its files are sealed automatically after each of its tool calls.
5. **Build.** Chief briefs scico-agents, which implement until the tests pass; independent slices run in parallel (`scico-swarm`).
6. **Test-change request** (`MODE: DISPUTE`). The only way a Co-Chief test ever changes after it is sealed:
   ```
   builder ─TEST-CHANGE─► Chief ─TC-n: test, rule, reason, evidence─► Co-Chief ─ACCEPT / REJECT / RULE-CHANGE─► Chief ─► builder
   ```
   The builder files it in its report and never asks the user. Chief logs it as `TC-n`, forwards the test, the rule ID, the reason and the evidence (not the plan, not the code) and relays the answer; Chief never judges or edits the test. Co-Chief checks the reason against the rule text and the shortcut check in `co-chief.md`, and changes the test itself only on a valid reason. One round per request: a rejected builder may re-file once with new evidence, then the rule stays RED and the stuck rule applies. No one asks the user at any step.
7. **Verdict** (`MODE: VERDICT`). Co-Chief reruns the tests and returns `rule → tests → status`. Chief does not take the table on trust: it runs `verify` and `coverage` (below) itself.

A contract change (renamed entry point, new error type) is a rule-level change for the tests that use it: Co-Chief updates them, Chief never does.

## Verdict states

| State | Meaning |
|---|---|
| GREEN | every test for the rule passes |
| RED | at least one fails |
| MISSING | the rule has no test yet |
| DEFERRED | the user explicitly postponed it (record who and when) |
| DISPUTED | an open dispute, so the rule cannot count as done |

Rule-text statuses (from `model-the-business`) decide whether a GREEN rule may pass the gate:

| Rule status | At the final gate |
|---|---|
| active | must be GREEN |
| `ASSUMED` | must be GREEN, and is listed as ⚑ for the user to confirm in the done notification |
| `OBSERVED`, `NEEDS-REVIEW` | blocks until the user confirms (becomes active), rewrites or defers it |
| `DEFERRED` | needs no test; recorded with who and when |

A feature is **done** only when every rule is GREEN or DEFERRED and no rule is `OBSERVED` or `NEEDS-REVIEW`.

## Enforcement

`scripts/scico_arena.py` in the plugin (run it as `python3 <plugin>/scripts/scico_arena.py <command>` from the project root; requires `python3`):

| Layer | What | Catches |
|---|---|---|
| `.scico/arena.json` | written by Co-Chief at PROVISION: rules file, `protected` globs (its tests, fixtures, helpers, runner config, snapshot dirs), `test_command` | — the ownership map everything else reads |
| PreToolUse hook (`guard`) | before every tool; on Edit/Write/MultiEdit/NotebookEdit/Bash: Chief's side cannot write a protected path, update snapshots or `seal`; Co-Chief cannot write outside its paths | direct edits, `sed -i`, redirects, links, `git checkout --`, `-u`: blocked before they run |
| PostToolUse hook (`watch`) | after **every** tool call: Co-Chief's changes are sealed automatically into `.scico/arena.lock` and a trusted copy outside the project; any other change to Co-Chief's files (or to `arena.json` / the lock) is reverted from that copy, reported to the agent and logged | anything the guard could not see: `python -c`, scripts, generators, MCP tools. Content-based, so how the change was made does not matter |
| `verify` | lists any Co-Chief file that differs from `.scico/arena.lock` | a broken seal at VERDICT |
| `coverage` | every active `BR`/`BH`/`NF` has a tagged test; every `BR` has `happy`, `boundary` and `forbidden` kinds (or a reasoned `n/a`); no tag points at a deprecated or unknown rule | MISSING rules, THIN rules (edge kinds missing), dead tags |
| `gate` | `verify` + `coverage` + rule statuses + blocking findings in `.scico/findings.md` + `test_command` | the final gate, as a command |

The guard is the early warning; the watchdog is the guarantee. A RED `verify` is a phase-4 failure whatever the tests say, and every revert the watchdog made is flagged by `gate` for the user.

## Specialized rules

- **Rule changes reset the rule.** When a rule's text changes, its tests go back to Co-Chief (CHALLENGE, then BENCHMARK) before Chief codes against it.
- **Tests that cannot fail are failures.** TDD is the proof: every test has a red witness, its recorded first failure against the stub. A test that was never seen red does not count. Tests that pass on day one (characterization tests for `OBSERVED` rules) prove they bite on a throwaway break Chief makes on request and reverts; Co-Chief still never edits production code.
- **No mock of the thing under test.** Mock only the edges (clock, network, payment provider), never the rule logic.
- **Flaky = RED.** A test that passes only sometimes does not count as GREEN. Co-Chief fixes the flakiness in the test or reports it as a race in the code.
- **Coverage is per rule.** Line coverage is not the goal; every `BR` gets a happy path, a boundary and a forbidden case, and `coverage` enforces it through the kind tags. An `n/a` kind needs a reason and is shown to the user at the gate.
- **Edge cases belong to the rules.** A rule-level case found by Chief, a delegate or a reviewer becomes a rule change and a Co-Chief test before any code handles it. The builder never tests its own new edge case into the outer loop.
- **Refactors keep the arena.** Pure refactors must keep every test GREEN without touching any test.
- **Non-functional rules** (`NF-xx`: latency, load, accessibility, security bars) get tests too, tagged `// nfr:` and kept in a separate suite when slow. A bar nobody can measure is not a rule yet; send it back to `model-the-business`.

## Edge cases

| Situation | Do |
|---|---|
| No business logic (pure styling, config, docs) | The arena is idle; Co-Chief stays on standby. Chief logs the exemption as a `recipe-pls` row with ⚑. Anything that changes a `BH` (what a user sees or can do) or an `NF` is **not** exempt |
| Rule ambiguous after the user's go | Chief records an assumption in `recipe-pls`, marks the rule `ASSUMED`, and Co-Chief tests the assumption; the final result lists it |
| Existing code with no rules | Chief writes rules describing the current behavior first, then Co-Chief writes characterization tests |
| Rules contradict each other | Found before the user's go: the user chooses. Found after it: Chief takes the stricter reading as `ASSUMED`, logs ⚑, and the final result lists it. Never let tests pick a side silently |
| Bug found in production | Add a rule (or sharpen one), Co-Chief writes the failing repro test, then fix |
| Edge case found mid-build or in review | Same path: rule change (Chief decides it, `ASSUMED` and ⚑ when the user is not in the loop) → CHALLENGE → BENCHMARK (red) → code |
| Test needs a fixture that only Chief understands | Chief describes the data in the rules or data model; Co-Chief builds the fixture |
| Co-Chief lost (compaction, new session) | Wake its saved ID first; only if that fails, re-provision; it reads `.scico/arena.json`, `.scico/cochief-notes.md` and its sealed tests (the watchdog's trusted copy restores them if they were touched). Never let Chief write tests "for now" |
| Interface needs to change mid-build | Chief updates the contract and logs it; Co-Chief adapts the affected tests (a request that cites the new contract `rev` is valid) |

## Anti-patterns

- Chief editing a test "just to fix the import".
- A builder asking the user to change a test, or Chief answering a `TEST-CHANGE` itself.
- Stopping Co-Chief when the cycle looks finished. It stays standing until the session ends.
- Sending Co-Chief the implementation plan "for context".
- Asserting on internals (private fields, call counts) instead of rule outcomes.
- Calling a feature done because the delegates say tests pass, without Co-Chief's verdict.
- Calling it done on Co-Chief's verdict alone, without `gate`.
- Production code that detects the test environment (`NODE_ENV === 'test'`, `cfg!(test)` in non-test code) to pass a rule test.
- Weakening the gate from outside the tests: runner config, ignore patterns, `--passWithNoTests`, CI filters.
