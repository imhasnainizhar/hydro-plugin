# refactor

Behavior stays; shape changes.

- [ ] Affected tests green **before** you start (if red, stop: not a refactor)
- [ ] One structural move per step: extract, inline, rename, split, move
- [ ] Affected tests after each step; red → revert that step
- [ ] No test edited, no signature other files call changed without Captain's approval
- [ ] No new feature, no bug fix riding along; note bugs you see under `Open`
- [ ] Files stay under 1,000 lines; nothing gets a new abstraction used once
- [ ] Final: affected tests green, lint clean, diff smaller or simpler than before

Report the moves made and the before/after shape in two lines.
