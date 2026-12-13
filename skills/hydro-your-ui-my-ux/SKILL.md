---
name: hydro-your-ui-my-ux
description: End-to-end UI/UX for whole products, flows or areas. Runs the full pass (goal and preference interview with product-type reasoning and the three design dials, flows and information architecture, interaction detail for every state including RTL, typography and visual detailing, motion direction, content, accessibility, validation), using design, design-system, motion-direction and motion for the visual and animation layers, asking the user at each gate before proposing, and saving the result as the project's design-system/MASTER.md. Use for designing a product area, a complex flow, a redesign, or "make it really good".
---

# Hydro: Your UI, My UX

The full pass. The user owns the taste; you own the rigor. For a single screen or a restyle, `design` alone is enough.

## Principles

1. **Ask, then propose, at every gate.** Never present a finished direction the user didn't steer.
2. **Flows before screens, screens before polish.** Fix structure before styling it.
3. **Every state is designed.** The happy path is maybe 30% of the real UI.
4. **Details are the product.** Type, spacing, copy and feedback timing are where "good" becomes "great".
5. **Verify on the real thing.** Screenshots of every state at real widths, not imagined ones.
6. **Say when it's a default.** Every recommendation that comes from the product-type table or a skill default, not from the user, is labeled `default`.

## Gate 1: goal and preferences (look first, then ask)

Build the preference profile from `design` (Step 0 and "Look first") before asking; ask only what it leaves unknown.

- **Product type first:** find the closest row in `references/product-reasoning.md` and propose its layout pattern, styles, color and type mood, dials and motion personality as defaults.
- **Dials:** variance, motion and density from 1 to 10 (see `design`, round 3). An `artifact` dials panel settles them fastest.
- **RTL level** when any right-to-left language is in scope:

  | Level | Means |
  |---|---|
  | full | layout, navigation, icons with direction, gestures and charts mirrored; bidi text tested |
  | partial | layout and navigation mirrored; media, charts and code stay left-to-right |
  | none | no RTL now; still use logical CSS properties (`margin-inline-start`) so it stays cheap later |

  Caveats to state: numbers and Latin brand names stay LTR inside RTL text; progress and sliders follow reading direction; clocks and media controls do not mirror.

- Product, audience, context of use (device, environment, frequency, expertise).
- Jobs to be done, and the success metric for this flow.
- Preferences: design style (show 2–3 fitting names from `../design/references/styles.md`, e.g. modern, minimal, organic, editorial), feeling words, references they love or hate, light/dark, density.
- Typography appetite: neutral and invisible, characterful, or editorial? Any brand fonts?
- Motion appetite (subtle, expressive or cinematic; see `motion`).
- Constraints: brand, design system, platform conventions (Apple HIG, Material, web), accessibility target (WCAG 2.2 AA default).
- Canvas: Claude Design by default, or code (see `design`). Figma only if the user asks.

## Gate 2: structure (propose, then confirm)

- **Flows:** happy path plus branches: first run, error, cancel, back, resume, returning user, permission denied, offline.
- **Information architecture:** what lives where, naming, navigation depth (≤ 3 levels). Draw it with `draw-it`.
- **Content:** real copy, not lorem ipsum. Errors say what happened and what to do next.

## Gate 3: interaction detail (every screen)

| Area | Decide |
|---|---|
| States | empty (with a next action), loading (skeleton for layouts, spinner < 1s waits), partial, error, offline, success, no permission |
| Input | validate on blur, not per keystroke; inline errors next to the field; correct keyboard type; autofill; paste; undo for destructive actions |
| Feedback timing | < 100ms feels instant; < 1s keeps flow (show activity); > 1s needs progress; > 10s needs background plus notification |
| Optimism | optimistic UI for reversible actions; confirmation only for irreversible ones |
| Edge content | long names, 0/1/many items, huge numbers, translations 30% longer, RTL, 320px wide, 200% zoom |
| Navigation | focus restore, deep links, scroll restoration, browser back works |
| Accessibility | labels, focus order, visible focus, contrast, 44px targets, screen-reader announcements for async changes |

Usability heuristics check: system status visible, real-world language, user control and undo, consistency, error prevention, recognition over recall, flexibility for experts, minimal design, helpful errors, help when needed.

## Gate 4: visual and typographic detail

- Apply `design` primitives: grid, auto layout, color roles, radius, elevation.
- **Type detailing:** a scale chosen for density; line length 45–75ch; headings with tight leading; tabular numbers in data; real quotes and dashes (“ ” – —); no widows in headlines; truncation rules (ellipsis plus a tooltip or expand).
- **Micro-detail:** icon optical alignment, consistent stroke, nested radius math, hover and focus states, divider vs spacing choice, dark-mode surfaces.
- **Motion:** run `motion-direction` first (personality and language for the whole product), then `motion` for each transition and micro-interaction inside that language.

## Gate 5: validate

- Build `artifact` options for the risky decisions; the user picks.
- Walk each flow as the user. Count the steps; try to remove one.
- After implementation, screenshot every state at 375, 768 and 1280px; fix what's off.
- Accessibility pass: keyboard-only run, screen-reader spot check, contrast check, reduced motion.

## Edge cases

| Situation | Do |
|---|---|
| User wants to skip to visuals | Do a 5-minute flow sketch first; show where it changed the screens |
| Platform conventions conflict with the brand | Conventions win for interaction; the brand wins for visuals |
| Data-heavy product | Enterprise Dense or Modern Clean, 4px grid, table-first states |
| No real content yet | Write realistic sample content from the business rules |
| Stakeholders disagree | Side-by-side `artifact`; decide by the success metric |

## Deliverable

Flow diagram, a state spec per screen, drawn screens on the chosen canvas, open questions, and the project's `design-system/MASTER.md` (written through `design-system`, after the user approves it) holding the profile, dials, RTL level, tokens and motion language. The next design task starts from that file instead of a new interview.
