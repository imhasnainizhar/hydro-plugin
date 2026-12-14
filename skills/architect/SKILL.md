---
name: architect
description: Sketch types, signatures and module structure before code, then keep the implementation honest to the sketch. Use for non-trivial work.
---

# Architect

Adapted from poteto's pstack `architect`.

Before writing code, trace every system the change touches. Sketch **two different shapes** for it (types, signatures, module boundaries) and pick the one where each piece of state has one owner, each task has one way to do it, and callers need to know least. Redesign instead of patching if workarounds repeat.

In a Scico cycle the pick is written to `scico/design-decisions.md` (with the rejected shape) and the entry points to `scico/interface-contract.md` as `IF-xx` signatures and error types only, never the plan. A large or contested design goes to `scico-swarm` (race) instead of one sketch.

Before closing each implementation unit, compare accepted deviations with the saved sketch and update it, recording who accepted the change. Keep unaccepted changes visible. Never edit the sketch merely to justify what was built.
