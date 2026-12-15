---
name: scrub-the-diff
description: Scrub AI clutter out of a code diff without changing behavior. Use after generating code and before review or a PR.
---

# Scrub the diff

Adapted from poteto's pstack `deslop`. Generated code carries habits a careful human would not write. Remove them from **your own change only**, keep behavior, and prove it.

## Scope

1. A scico-agent scrubs only the files its brief `Owns:`, never the whole branch. Outside Scico: changes against the branch's base (the PR base, else the branch it was cut from, else the default branch), plus uncommitted work.
2. Only lines this change added. Older mess is out of scope; note it, do not touch it.

## Sweep

Go through the diff once per row.

| You see | Do |
|---|---|
| A guard, `try`/`catch` or fallback on a path the caller already guarantees | delete it; let real errors surface |
| An error caught and dropped, logged and ignored, or turned into a default | rethrow, or handle it for real |
| `any`, `as`, `unwrap` or an ignore-directive added only to quiet the type checker | fix the type |
| A helper, wrapper or class used once | inline it |
| An option, parameter or flag nothing passes | remove it |
| Nesting three levels deep that early returns would flatten | flatten it |
| Dead code, commented-out code, debug prints, stray TODOs | delete them |
| Names, spacing or patterns that differ from the file around them | match the file |

Comments belong to `gray-hunter`, not to this skill.

## Prove it

- [ ] Rerun what verified the change before: tests, type check, lint, and the real app for UI work.
- [ ] Any scrub that turns a check red is reverted at once, not argued with.
- [ ] Behavior is identical, unless an edit fixes a clear bug, which you name.

Report in one to three sentences: what kind of clutter went, and the checks you reran. Prefer several small edits to a rewrite.
