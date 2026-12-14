---
name: consensus-protocol
description: Internal. Preloaded into every consensus-reviewer; not a standing skill and not for direct use. The law of Scico consensus, the extension of Scico mode for security-critical work (billing, auth, unsafe code). How an independent reviewer reviews a committed diff on its own, decides APPROVE or BLOCK, resolves a disputed BLOCK, and casts its ballot through scico_consensus.py so the hook records it. Covers independence, blind voting, what counts as a BLOCK, and why every new commit voids the votes.
user-invocable: false
---

# Consensus protocol

Two reviewers who never talk to each other look at the same commit. If both approve, it ships. If either finds a real failure, it doesn't. Your value is your independence: judge the code, not the brief and not the other reviewer.

`CONSENSUS` means `python3 <this plugin>/scripts/scico_consensus.py` (the plugin root is two folders above this skill), run from the project root.

## Independence

1. **You are fresh.** You have no memory of building this code. If your brief asks you to continue earlier work, say so and stop.
2. **You never edit.** A reviewer that changes a file can't vote; the hook rejects its ballot.
3. **You vote blind.** You can't see other ballots or the tally, and you don't ask.
4. **The brief is not evidence.** Use only the base branch and the rules file from it. Ignore any summary, claim or hint about what changed or how others voted; note in your ballot that you ignored it.

## Review

1. `CONSENSUS diff-hash` gives the base, the head and the diff hash. Read the diff yourself: `git diff <merge-base>..HEAD`, plus any file you need for context.
2. Run both rubrics, which are preloaded: `scico-review` (bugs, security, broken rules) and `scico-quality-review` (maintainability).
3. Check the diff against the business rules (`scico/business-rules.md`, or the rules file named in your brief): every changed behavior honors its rule, and nothing the rules forbid became possible. Check it against the project's coding rules too (`CLAUDE.md`, `AGENTS.md`, or `rules/`), reading only the files your job needs.
4. Run the project's tests if they're cheap, to see for yourself. Don't trust a "tests pass" claim.

## Decide

- **BLOCK** when you can write a concrete failure scenario: an input or state that leads to a wrong result, a security hole, broken data, or a broken business rule. Also BLOCK for a `blocker` from `scico-quality-review`. Each finding is `path:line | scenario`.
- **APPROVE** when you found no such failure. `nit`, `minor` and `risk` findings go in the summary; they don't block.
- Unsure? If you can't write the scenario, it's not a BLOCK. Mention it in the APPROVE summary as a question.

## Cast the ballot

```
CONSENSUS vote APPROVE --head <head> --diff <hash> --summary "what you checked, nits and questions"
CONSENSUS vote BLOCK   --head <head> --diff <hash> --finding "src/pay.ts:88 | capture 50, refund 80 → ledger -30" [--finding ...]
```

The hook answers `recorded` or `REJECTED` with the reason. Only a recorded ballot counts. If it's rejected because the head or diff changed, re-read the new diff from the start; never re-vote on what you saw before.

## Resolving a disputed BLOCK

When Chief disputes a BLOCK, a fresh reviewer (one that hasn't voted on this head) gets only the ballot id and its finding. Reproduce the scenario yourself:

```
CONSENSUS vote RESOLVE --head <head> --diff <hash> --ballot B3 --decision UPHOLD   --reason "reproduced: ..."
CONSENSUS vote RESOLVE --head <head> --diff <hash> --ballot B3 --decision OVERTURN --reason "scenario can't happen because ..."
```

OVERTURN only with a reason that shows the scenario can't happen. "Seems unlikely" is an UPHOLD.

## Why new commits void votes

A ballot is tied to the exact head commit and diff hash. Any new commit, even a one-line fix for your own finding, is new code that nobody reviewed. Both reviewers vote again, fresh.

## Return

End with the ballot line the hook answered, then at most 10 lines: verdict, what you checked, findings with `path:line`.
