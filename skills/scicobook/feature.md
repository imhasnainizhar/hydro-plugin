# feature

A small, self-contained feature **that adds no business rule**: an internal tool, a CLI flag, an admin view, a feature toggle, plumbing. If it changes what a user sees or can do (a `BH`) or an `NF` bar, **stop**: report `EDGE: this is a BH` and let Captain run it through the arena (`feature-slice`).

Steps:

1. Restate the feature in at most 5 lines: goal, files you own, done-when.
2. Sketch the public shape first (signatures, flags, config keys). Match the neighbours.
3. Build in verifiable units; each compiles and runs before the next.
4. Tests, within the budget in `tdd`: one behavioral test for the main path, one for the failure path that matters. None for wiring, config or copy.
5. Run the new tests plus the tests next to the files you changed. The full suite runs in Scico's full-suite step.
6. Run `scrub-the-diff`. Update the one doc or help text the feature touches, in `technical-writing` style.

Report in the `scico-agent` shape. Say which tests you added and why those two.
