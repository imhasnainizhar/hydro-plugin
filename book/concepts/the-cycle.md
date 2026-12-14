---
description: The eight-phase cycle from rules to final gate and consensus.
---

# The cycle

```
                    you  ──►  /scico-mode  ──►  Chief (orchestrator, writes no code)
                                                  │
 ┌─► 1 RULES        Chief + you: BR / BH / NF rules, filed in scico/ and .scico/rules.md
 │                                                │
 │   2 TESTS        Co-Chief reads briefing pointers, scico/ and rules/, then writes
 │                  sealed red tests and benches (TDD); a scico-agent adds stubs
 │                                                │
 │   3 BUILD        scico-agents build; independent slices fan out via scico-swarm
 │                                                │
 │   4 VERDICT      Co-Chief reruns tests, Chief runs verify on the seal
 │                                                │── RED ──► back to 3 (stuck after 3 cycles: ask you)
 │                                                ▼ GREEN
 │   5 SYNC &       5a  merge upstream into the branch, rerun the suite
 │     REVIEW       5b  scico-reviewer + gray-hunter
 │                  5c  scico-quality-reviewer (optional)
 │                                                │
 │   6 REFACTOR     Chief accepts or rejects each finding; scico-agents fix
 │                                                │── any code change ──► back to 4
 │                                                ▼
 │   7 FINAL GATE   scico_arena.py gate, Co-Chief verdict, verify, CI checks
 │                                                │── RED ──► back to 3
 │                                                ▼ GREEN
 │                              ┌─────────────────┴─────────────────┐
 │                              │ /scico-consensus not on           │ /scico-consensus on (optional)
 │                              ▼                                   ▼
 │                            DONE              8 CONSENSUS   2 fresh, blind reviewers vote on one
 │                                                            committed diff; any new commit voids votes
 │                                                                  │── BLOCK ──► back to 3
 │                                                                  ▼ both APPROVE + gate green
 │                                                                DONE
 │
 └── a new or changed rule, at any time, returns to 2 (Co-Chief rewrites its tests)
```

| Phase | Who | What | Exit |
|---|---|---|---|
| 1 Rules | Chief + you | Business rules `BR-xx`, behaviors `BH-xx`, quality bars `NF-xx`, then data, glossary, limits, benchmark numbers, each in its own `scico/` file | you accept the batch |
| 2 Tests | Chief, Co-Chief, a scico-agent | `CHALLENGE` the rules; Chief writes the interface contract; a scico-agent writes `NotImplemented` stubs; `BENCHMARK`: Co-Chief writes red, sealed tests and benches | `coverage` clean |
| 3 Build | scico-agents | One agent per slice; independent slices run in parallel via `scico-swarm`, automatically | target tests pass |
| 4 Verdict | Co-Chief, Chief | Co-Chief reruns tests; Chief runs `verify` on the seal | every rule GREEN |
| 5 Sync & review | a scico-agent, then reviewers | **5a** merge upstream into the branch locally and rerun the suite; **5b** `scico-reviewer` + `gray-hunter`; **5c** `scico-quality-reviewer` (optional) | findings listed |
| 6 Refactor | Chief decides, scico-agents fix | Accept or reject each finding; any code change reruns the verdict | verdict GREEN again |
| 7 Final gate | all | `scico_arena.py gate`, Co-Chief verdict, the verify skill, the CI checks | done |
| 8 Consensus | 2 fresh reviewers | Only after `/scico-consensus`; see [Consensus mode](../guides/consensus.md) | quorum |

## Hard rules

- No code for a rule before its failing test exists.
- No review before the verdict is green.
- A rule added or changed goes back to phase 2; Co-Chief rewrites its tests, never Chief.
- **Stuck limit:** a rule still RED after 3 build cycles stops the loop; Chief investigates with `interrogate` and asks you.

{% hint style="success" %}
**Shipping is yours.** Syncing upstream into your branch is local. Pushing, opening or merging a PR happens only when you ask.
{% endhint %}

## Verdict states

`GREEN`, `RED`, `MISSING` (no test), `DEFERRED` (you postponed it), `DISPUTED` (open dispute). A feature is done when every rule is GREEN or DEFERRED and none is `OBSERVED` or `NEEDS-REVIEW`.
