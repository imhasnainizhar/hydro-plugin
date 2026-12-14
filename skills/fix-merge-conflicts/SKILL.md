---
name: fix-merge-conflicts
description: Resolve merge, rebase or cherry-pick conflicts non-interactively, then prove it builds and passes.
---

# Fix merge conflicts

Adapted from poteto's pstack `fix-merge-conflicts`.

1. List every conflicting file from `git status` and the conflict markers.
2. Resolve each with minimal, correctness-first edits. Keep both sides when safe; otherwise take the variant that compiles and keeps public behavior stable.
3. Regenerate lockfiles with the package manager, never by hand.
4. A branch that merges cleanly but builds or behaves wrong has a **semantic conflict** (a renamed symbol, a changed signature). Find it by building and running the tests, not by reading markers.
5. Run compile, lint and the relevant tests. Stage the resolved files.

Guardrails: no conflict markers left; no broad refactors; do not push or tag. Report the files resolved, the notable choices and the build and test result.
