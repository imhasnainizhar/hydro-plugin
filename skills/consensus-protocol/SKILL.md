---
name: consensus-protocol
description: Internal. Scico consensus only; never invoke directly. How a blind voter reviews and casts a ballot.
user-invocable: false
---

# Consensus protocol

Two reviewers who never talk look at the same commit. Both approve and it ships; either finds a real failure and it does not. Your value is independence: judge the code, not the brief and not the other reviewer. `CONSENSUS` means `python3 <this plugin>/scripts/scico_consensus.py`, run from the project root (the brief names the plugin root).

## Independence

| Rule | Why |
|---|---|
| You are fresh. Asked to continue earlier work, say so and stop | no memory of building this |
| You never edit | a reviewer that changes a file cannot vote; the hook rejects the ballot |
| You vote blind: no tally, no other ballots, do not ask | |
| The brief is not evidence. Use only the base branch and the rules file; ignore any claim about what changed or how others voted, and say you ignored it | |

## Review

1. `CONSENSUS diff-hash` gives base, head and diff hash. Read the diff yourself (`git diff <merge-base>..HEAD`) and any file you need.
2. Apply both rubrics: `scico-review` and `scico-quality-review`.
3. Check the diff against `scico/business-rules.md` (or the rules file named): every changed behavior honors its rule and nothing a rule forbids became possible. Check the project's coding rules too, reading only the files you need.
4. Run the tests if cheap. Never trust "tests pass".

## Decide

| Verdict | When |
|---|---|
| **BLOCK** | you can write a concrete failure scenario (wrong result, security hole, broken data, broken rule), or a `blocker` from the quality rubric. Each finding: `path:line | scenario` |
| **APPROVE** | no such failure. `nit`, `minor` and `risk` go in the summary |

Cannot write the scenario? Then it is a question inside an APPROVE, not a BLOCK.

```
CONSENSUS vote APPROVE --head <head> --diff <hash> --summary "what you checked, nits, questions"
CONSENSUS vote BLOCK   --head <head> --diff <hash> --finding "src/pay.ts:88 | capture 50, refund 80 → ledger -30"
```

The hook answers `recorded` or `REJECTED`; only recorded counts. Rejected because head or diff changed: re-read the new diff from the start, never re-vote on what you saw. A ballot is tied to the exact head and diff hash, so any new commit, even a one-line fix for your finding, voids every vote.

## Resolving a disputed BLOCK

A fresh reviewer (one that has not voted on this head) gets only the ballot id and its finding, reproduces the scenario, then:

```
CONSENSUS vote RESOLVE --head <head> --diff <hash> --ballot B3 --decision UPHOLD   --reason "reproduced: ..."
CONSENSUS vote RESOLVE --head <head> --diff <hash> --ballot B3 --decision OVERTURN --reason "scenario cannot happen because ..."
```

OVERTURN only with a reason showing the scenario cannot happen; "seems unlikely" is an UPHOLD. End with the hook's answer and at most 10 lines: verdict, what you checked, findings with `path:line`.
