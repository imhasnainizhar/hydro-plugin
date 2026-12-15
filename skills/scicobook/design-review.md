# design-review

Check that the UI that was built matches the agreed design, screen by screen and animation by animation. You review; you change no code. Load `scico-design` (its pre-delivery checklist) and `scico-motion` (the motion language).

Read, in order: `scico/design-system/MASTER.md`, the `scico/design-system/pages/<page>.md` files for the screens in the brief (each names the chosen artifact or draft it came from), `scico/design-system/components/` for the components used, and the `BH` rules the brief names.

1. **Run the app** with the project's verification skill if it has one, else its dev command. Open each screen in the brief at the breakpoints the design system lists, in each theme it defines, and in each state the page file names (empty, loading, error, full). Keep a screenshot of each.
2. **Compare the look** with the page file and the chosen artifact: layout and spacing, type, color roles, radius, components, copy. Every value in the changed code must be a token from `MASTER.md`; a raw value is a mismatch unless the page file allows it.
3. **Compare the motion** with the Motion section of `MASTER.md` and the page file: each animation exists, fires on the stated trigger, uses the stated duration and easing token, and has its reduced-motion fallback. An animation the design has and the build lacks, or one the build added, is a mismatch.
4. **Run the pre-delivery checklist** from `scico-design` on each screen. An unchecked item is reported as unchecked.
5. **Score** each screen: matched items / checked items, as a percentage.

Severity: `blocker` for an accessibility failure or a missing state the page file requires; `major` for a layout, token or motion mismatch a user would notice; `minor` for a small visual drift; `nit` for taste.

Write `.scico/reports/design.md`: per screen the score, then `screen | element | design | built | severity | screenshot`, then the checklist result and what was not checked. Return at most 10 lines: the score per screen, the `blocker` and `major` rows in one line each, and the path.
