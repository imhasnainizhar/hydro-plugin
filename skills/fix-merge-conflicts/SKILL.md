---
name: fix-merge-conflicts
description: Resolve merge, rebase or cherry-pick conflicts by reconstructing what each side intended and producing a result that honors both, including semantic conflicts that git doesn't mark, then prove it with build and tests. Use when git stops on conflicts, or when a merged branch builds but behaves wrong.
---

# Fix Merge Conflicts

A conflict is two intentions meeting. Resolve the intentions, not the text.

## Principles

1. **Intent before text.** Know what each side was trying to do before you touch a marker.
2. **Usually both.** Most correct resolutions combine both changes; picking one side wholesale needs a reason.
3. **Semantic conflicts are real conflicts.** Code that merged cleanly can still be broken.
4. **Proof before continue.** Build and tests pass before `git add` and continue.

## Know which side is which

| Operation | "ours" | "theirs" |
|---|---|---|
| `merge feature` into main | main (current) | feature |
| `rebase main` from feature | main (the base being replayed onto) | your feature commit |
| `cherry-pick X` | current branch | commit X |

In a rebase the meanings flip. Check with `git status` before using `--ours`/`--theirs`.

## Procedure

1. **Inventory:** `git status`, `git diff --name-only --diff-filter=U`. Note the operation.
2. **Intent per file, per side:**
   - `git log --oneline --left-right <base>...<other> -- <file>`
   - read each side's commit message and diff for that file
   - write one line each: "ours: renamed `total` to `amount`"; "theirs: added tax to `total`"
3. **Resolve:** combine the intents (here: add tax to `amount`). Turn on `git config merge.conflictStyle zdiff3` to see the base version.
4. **Hunt semantic conflicts:**
   - symbols renamed or removed on one side, still used by new code on the other (`git grep` the old names)
   - signature changes with new call sites on the other side
   - duplicate additions (both sides added the same import, route or migration)
   - migration ordering (two new migrations with the same number or timestamp)
5. **Verify:** build, typecheck, lint, full tests. Run the verify skill if behavior is user-visible.
6. `git add`, then continue (`git rebase --continue` / commit the merge).
7. **Report** each file: intents, how it was resolved, and why.

## Specialized rules

- **Lockfiles:** never hand-merge. Take one side, then rerun the package manager to regenerate it.
- **Generated files:** regenerate from the merged sources.
- **Deleted vs modified:** find out why it was deleted (moved? replaced?), and apply the modification at the new location if it moved.
- **Tests conflicting:** keep both sides' tests unless one side deliberately removed a test (check its commit message).
- **Co-Chief's tests** (Hydro): Chief's side never resolves a conflict by weakening a Co-Chief test; send test-file conflicts to Co-Chief.
- **Never** use `-X ours`/`-X theirs` blindly on a whole merge, and never delete a test to get green.

## Edge cases

| Situation | Do |
|---|---|
| Intents truly contradict | Stop and ask the user, showing both intents |
| Long rebase with the same conflict per commit | Enable `rerere`; or squash first if history isn't needed |
| Conflict in a file you don't understand | Read its history (`recall`) before resolving |
| Tests fail after resolution, but fail on main too | Pre-existing; note it, don't hide it |
| Mid-rebase, unsure | `git rebase --abort` is always available; better than a bad resolution |

## Done when

No conflict markers (`git diff --check`), both intents present, semantic conflicts searched, build and tests green, and each resolution explained.
