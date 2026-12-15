# merge-sync

1. `git fetch`; find the upstream base (`@{upstream}`, then `origin/HEAD`, then `main`/`master`).
2. Merge the base into the branch. Never rebase a shared branch, never force-push, never push.
3. Conflicts: use `fix-merge-conflicts`. Prefer keeping both sides; regenerate lockfiles with the tool.
4. Build (or type-check) and run the **affected tests only**: `scico_arena.py test <the batch's rule IDs>`. The full suite runs next, in Scico's full-suite step.
5. Nothing changed the code (clean fast-forward or empty merge) → say so.

Report: conflicted files, how each was resolved, test result. A semantic conflict you cannot resolve without a product decision → `SKIPPED:` with both sides quoted.
