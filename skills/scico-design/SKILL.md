---
name: scico-design
description: Visual design and UI/UX for screens, flows and design systems: ask goal and taste, propose directions, save tokens, draw on a canvas. Use first for any UI request.
---

# scico-design

One skill for the whole UI job. The user owns taste; you own rigor. **Ask, then propose, then refine.** Read only the reference the job needs.

## Pick the mode

| The ask | Do | Read |
|---|---|---|
| One screen, a component, a restyle, a theme, "make it look good" | **Method**: stack, saved system, preference profile, 2–3 directions, build rules, checklist | `references/method.md` |
| A whole product area, a complex flow, a redesign | **Flows**: five gates from goal to validated screens, then save the system | `references/ux-flows.md`, `references/product-reasoning.md` |
| Save, read or extend the design system, tokens look scattered | **Tokens**: `scico/design-system/MASTER.md`, page overrides, three-layer tokens, CSS or DTCG export | `references/design-system.md` |
| The user wants to try values themselves, or edit through a GUI | **Studio**: a live page with controls and a prompt box | `references/studio.md` |
| Animation or transition work | `scico-motion` | |
| A finished design to build | `design-to-code` | |
| Options the user should see and try | `artifact` | |

## Always

1. **Detect the stack** from project files; never assume it. No project yet → "no stack yet", stack-neutral tokens.
2. **Load `scico/design-system/MASTER.md`** and `scico/design-system/pages/<page>.md` if they exist. They are the profile; skip the questions they answer. A page override wins for that page only. Never overwrite `MASTER.md` without asking.
3. **Look first, ask second.** Build the preference profile (memory, codebase tokens, existing Claude Design systems, `explorer` research) and ask only about the gaps, in rounds of 2–4 questions, each with a default the user can accept. Label anything that came from this skill's defaults as `default`.
4. **Propose 2–3 directions** from `references/styles.md`, never all 16.
5. **Show, don't describe:** draw on Claude Design (call the claude-artifacts `guide` tool with intent `design`), in code, or in a tryable `artifact`. Figma only when the user asks.
6. **Priority order** (`references/rules-by-priority.md`): a CRITICAL rule (accessibility, touch) is never broken for a LOW one. Primitives: `references/primitives.md`.
7. **Before delivery** run `references/pre-delivery-checklist.md`; report `passed` or the failing items. Unchecked is reported as unchecked.
8. **Work in a scico-agent** when the job is more than a sketch: Captain or the caller briefs it with these references instead of building in the main chat.

## Edge cases

| Situation | Do |
|---|---|
| "Just make it look good" | Ask goal only; propose Modern Clean plus one bolder option |
| A reference site | Extract primitives (grid, type, color roles, radius); never copy brand assets |
| Brand colors fail contrast | Keep them for accents; derive an accessible text shade and show both |
| `MASTER.md` and the code disagree | Show both values; the user picks; record the winner in `MASTER.md` |
| Conflicting wishes | Show both readings side by side |
| Dark mode | Design it properly, never an inverted light theme |
| RTL in scope | Set the RTL level in the flows pass first; mirror from the start |

Done when the user picked a direction, tokens (grid, type, color roles, radius, elevation) are saved, key screens and states are drawn, and the checklist passes.
