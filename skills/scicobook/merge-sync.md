# merge-sync

1. `git fetch`; find the upstream base (`@{upstream}`, then `origin/HEAD`, then `main`/`master`).
2. Merge the base into the branch. Never rebase a shared branch, never force-push, never push.
3. Conflicts: use `fix-merge-conflicts`. Prefer keeping both sides; regenerate lockfiles with the tool.
4. Build (or type-check) and run the **affected tests only**: `scico_arena.py test <the batch's rule IDs>`. The full suite belongs to the final gate, which catches anything the merge broke outside those rules and routes it back.
5. Nothing changed the code (clean fast-forward or empty merge) → say so; the reviewers' diff is the branch diff.
6. Write the shared review diff: `python3 <plugin>/scripts/scico_arena.py diff`. Report the path and the stat line.

Report: conflicted files, how each was resolved, suite result, diff path. A semantic conflict you cannot resolve without a product decision → `SKIPPED:` with both sides quoted.
