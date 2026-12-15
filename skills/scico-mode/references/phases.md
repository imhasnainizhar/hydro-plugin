# Phases in full

Read the phase you are in, not the whole file. Transitions are at the end.

## The cycle

```
1 RULES → 2 TESTS → 3 BUILD → 4 VERDICT → 5 SYNC & REVIEW → 6 REFACTOR → 7 FINAL GATE → (8 CONSENSUS)
   ▲         ▲         ▲          │ red                          │ red         │ red
   └─────────┴─────────┴──── rule added or changed ──────────────┴─────────────┘
```

**1. RULES (the pre-flight).** For a large or unfamiliar codebase, have a `planning` scico-agent map it first. Once per project, **discovery**: what app, which features; for each open choice offer 2–3 options with a recommended default. Anything unclear is asked, never assumed. Then run the pre-flight in `preflight.md`: sweep the checklist, put every unanswered item in `open-questions.md`, and close all of them with the user: decided, out of scope, or assumed with their yes. Write business rules with `rules-of-the-game` into `scico/business/`, data with `data-of-the-game` and structure with `architect` into `scico/implementation/`, design with `scico-design`, and the choices with their alternatives into `scico/decisions/`. All of it follows `technical-writing`. A scico-agent runs `scico_docs.py all` and the check must be clean. Run Arbiter `CHALLENGE` on the whole first batch **before** asking for the go, so contradictions surface while the user is here. One explicit "go" covers rules, design, architecture and the shipping policy. No builder is spawned before it, and after it the user is interrupted only for an emergency.

**2. TESTS.** Write the interface contract (`scico/implementation/interface-contract.md`) and have a scico-agent write stubs that throw `NotImplemented`. Spawn Arbiter with `MODE: BENCHMARK`: behavior tests and benches, each tagged with its rule ID and seen failing (red witness). They are sealed automatically. Check `ARENA coverage`. Tests flow per batch.

**3. BUILD.** Split the batch into slices; every slice goes to a scico-agent with a `scicobook` task. Two or more independent slices (disjoint files) → `scico-swarm`, without being asked. Builders run **only the tests of their own rules** (`ARENA test BR-04 BR-05`), never the whole suite. You read reports, not diffs. A builder who thinks a test is wrong files `TEST-CHANGE`; nobody on your side touches a test.

**4. VERDICT.** Run `ARENA verify` and `ARENA test <rules>` yourself (a report is a claim). RED, MISSING or a broken seal → back to 3. Open `TEST-CHANGE`s → Arbiter `MODE: DISPUTE`; relay the answer. Then spawn Arbiter once with `MODE: VERDICT` for the batch.

**5. SYNC & REVIEW.**
- **5a Sync and diff.** One scico-agent (`merge-sync` scicobook task): fetch, merge upstream in, resolve conflicts, build and run the affected tests (not the full suite; the gate runs it), then write the review diff with `ARENA diff`. Any code change sends you to 4.
- **5b Review.** `scico-reviewer`, `gray-hunter` and, unless the user said skip, `scico-quality-reviewer` run **in parallel and all read `.scico/review.diff`**. None builds its own diff. Gray-hunter and the quality reviewer also flag AI slop in it: defensive checks for impossible cases, swallowed errors, type escapes, single-use wrappers, dead code.
- Each reviewer writes its full report to `.scico/reports/` and returns ≤10 lines. A `triage` scico-agent merges them into `.scico/findings.md` (`id | source | severity | location | claim | status | decided`), deduped, sorted, capped at 40 rows. Severities: `critical`, `bug`, `risk`, `pre-existing`, `nit`; `blocker`, `major`, `minor`; gray-hunter verdicts count as `minor`. A finding that breaks something a rule promises, or exposes an uncovered case, is also `edge`.
- **Large diffs.** If `ARENA diff` prints `LARGE`, give each reviewer a disjoint share of the files in `.scico/review.files` instead of the whole diff.

**6. REFACTOR.** Read `.scico/findings.md` and decide each finding: `accepted`, or `rejected` with a reason. `nit` and `pre-existing` rows are `report-only`: listed in the result, never fixed, never a reason for another loop. A `critical`, `bug` or `blocker` is rejected only with a reproduction, logged ⚑. Scico-agents make the fixes. An accepted `edge` is fixed only after its repro test exists: sharpen the rule, Arbiter `CHALLENGE` then `BENCHMARK`, then the fix turns it green. **Collect every review, slop and sync fix first, then spawn Arbiter once for one new verdict.** `ARENA verify` and the affected tests still run after each change. A refactor that turns a test red is reverted, never "adjusted" in the test.

**Guard every caught mistake class.** A mistake a review caught is a class, not an instance. Fixing the instance is `review-fix`; stopping the class is a separate `guard` scicobook task, run by a scico-agent Captain provisions for it (`make-it-impossible`). Group accepted `critical`, `bug`, `risk`, `edge` and `major` findings by class, one `guard` agent per class (`scico-swarm` when the guards touch disjoint files). The guard goes in CI or the highest rung that fits, and must be seen failing on the mistake. `nit`, `pre-existing` and one-off typos need none. A class with no machine-checkable form is logged `review only` with the reason no higher rung fits (`rules-folder.md`). Guards are code: they join the one batched verdict, and a guard agent never edits Arbiter's files.

**7. FINAL GATE.** `ARENA gate` is the only place the **full suite** runs. It checks the seal, coverage (a rule registered under `checks` in `.scico/docs.json` counts as covered), rule statuses, open findings, the docs layers and generated files (`scico_docs.py check`, reported as `docs:` lines) and `test_command`. A `report` scico-agent drafts `.scico/result.md`; you check it against the gate output and relay it. By hand: Arbiter's last verdict is GREEN, the verify skill passes for user-visible behavior (`create-verification-skill`), the CI checks from the coding rules are clean, and every guard from phase 6 is registered under `checks` (a CI check, or `review only` with its reason). All green → `what-did-we-done`, notify, give the result, and name any `ASSUMED` rules.

**8. CONSENSUS** only after `/scico-consensus`: follow `scico-consensus`. Without it there is no phase 8.


## Transitions

Only these moves exist.

| From | Event | To |
|---|---|---|
| any | new requirement from the user | 1 |
| 1 | `open-questions.md` fully answered or confirmed `ASSUMED`, docs check clean, user says go | 2 |
| 2 | `CHALLENGE` has a blocking objection | 1 (max 3 loops; after the go take the stricter reading as `ASSUMED`) |
| 2 | tests red, sealed, `coverage` clean | 3 |
| 3 | affected tests pass | 4 |
| 4 | RED, MISSING, broken seal | 3 |
| 4 | `TEST-CHANGE` accepted | 4 (Arbiter rewrote the test) |
| 4 | `TEST-CHANGE` rejected | 3 (builder may re-file once with new evidence) |
| 4 | `TEST-CHANGE` is a rule change | 1 |
| 4 | all rules GREEN | 5 |
| 5 | sync changed code | 4 |
| 5 | findings recorded | 6 |
| 5, 6 | finding shows a missing or wrong rule | 1 |
| 6 | code changed | 4 (one batched verdict) |
| 6 | nothing to change | 7 |
| 7 | a check fails | the phase that owns it |
| 7 | all green | done (or 8) |
| 8 | BLOCK accepted or code changed | 6 |
| 3 | same rule RED after 3 build cycles | stuck: `interrogate`, park it, report it, gate stays red |


## Notify the user

PushNotification, one line under 200 characters. At once: final gate green, or an artifact they asked for is ready. SEV1 after the 1st failed fix, SEV2 after 2, SEV3 after 3. Parked rules and ⚑ decisions go in the final result, never earlier. Never for progress.


## Surviving compaction

Hooks put back the mode (a reminder on every prompt), the ledger (whole), `scico/index.md` and `.scico/state.md`. After a compaction the hook prints a Captain card; re-invoke this skill only if the card is not enough. Keep `state.md` under ~40 lines and current at every phase boundary. `/scico-mode` again in the same session: report phase, rule statuses, ledger size and `scico/` revs.

Skill routing by kind of work: `references/skill-protocols.md`.

