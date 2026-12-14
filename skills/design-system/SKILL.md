---
name: design-system
description: Create, read and maintain the project's saved design system - design-system/MASTER.md plus per-page overrides - with three-layer tokens (primitive → semantic → component) for color, type, spacing, radius, elevation and motion, exported as CSS variables or W3C DTCG JSON, and a component spec template. Never overwrites MASTER.md without asking. Use after design picks a direction, when tokens are scattered or inconsistent, when starting a UI with no saved system, or on "set up our design system / tokens".
---

# Design System

One source of truth for how the product looks and moves. `design` and `motion` decide; this skill records the decision so every later screen starts from it instead of re-asking.

## Principles

1. **Rules live once.** A value is defined in one place (Master), and everything else references it by name.
2. **Three layers.** Primitives (raw scales) → semantic roles (what a value means) → component tokens (where it is used). Components use only semantic or component tokens.
3. **Master is the user's.** Never overwrite `MASTER.md` without asking; show the diff and get a yes.
4. **Overrides are local.** A page override changes only what that page needs and wins only on that page.
5. **Exportable.** Tokens leave the markdown as code the stack uses, never retyped by hand.

## Files

```
design-system/
  MASTER.md              the system: profile, dials, tokens, motion language, rules
  pages/<page>.md        overrides for one page or area (only the differences)
  tokens.css | tokens.json   generated export (CSS variables or DTCG JSON)
  components/<name>.md   component specs (optional, for shared components)
```

## MASTER.md shape

```
# <Product> design system  (updated <date>, by <who>)
Stack: <detected> | Style: <catalog names or mix> | RTL: <full | partial | none>
Dials: variance <n>, motion <n>, density <n>
Feeling: <3 words>

## Primitives      color ramps (OKLCH, 50–950), spacing scale, type scale, radius scale, elevation levels
## Semantic        bg, surface, text-*, border-*, accent*, status*; type roles (display, title, body, caption, mono)
## Components      button-*, input-*, card-* … (only those that differ from semantic defaults)
## Motion          personality and language from `motion` Part 1; duration, easing and spring tokens from `motion`
## Themes          light / dark / high-contrast: which semantic tokens each one swaps
## Rules           project-specific do / don't (e.g. "no shadows; elevation by border")
## Decisions       pointer to scico/design-decisions.md rows
```

Values marked `default` came from skill defaults, not from the user, and are the first to revisit.

## Procedure

1. **Read what exists:** `MASTER.md`, page overrides, and the code's tokens (Tailwind config, CSS variables, theme files). List the conflicts between them.
2. **Write or update the primitives** from `design`'s chosen direction (`../design/references/primitives.md`).
3. **Map semantics:** every role points at a primitive. Check contrast for every text/background pair in every theme.
4. **Add motion:** the personality and language from `motion` Part 1, and token values copied by name from `motion` (never invent new durations here).
5. **Component tokens** only where a component needs to differ from the semantic default.
6. **Show the diff** of `MASTER.md` to the user (new file: show it whole). Write it only after a yes.
7. **Export** for the stack:
   - Web: `tokens.css` with `:root { --color-accent: oklch(...); }` and `[data-theme="dark"] { ... }`; Tailwind reads the variables.
   - Native, Flutter, cross-tool: `tokens.json` in W3C DTCG format (`{"color": {"accent": {"$type": "color", "$value": "{color.blue.600}"}}}`), then the platform's generator.
8. **Log** the change in `recipe-pls`.

## Page overrides

- Create one only when a page truly differs (a marketing hero with a bolder variance, a dense admin table).
- It lists only the changed tokens and why: `variance: 7 (launch page)`, `density: 8 (orders table)`.
- If more than a third of Master is overridden, the page is a different product area: discuss a second Master with the user.

## Component spec template

```
# <Component>
Purpose: <one line>
Anatomy: <parts: container, icon, label, helper text …>
Variants: <primary | secondary | ghost …>, sizes <sm | md | lg>
States: default, hover, focus-visible, pressed, disabled, loading, error, selected
Tokens: <part → token name>, e.g. container bg → button-primary-bg
Behavior: <keyboard, touch, motion token used on press/enter/exit>
Accessibility: <role, name source, announcements>
Do / Don't: <2–3 each>
```

## Edge cases

| Situation | Do |
|---|---|
| No `MASTER.md`, code has tokens | Generate Master from the code's tokens; mark gaps `default`; ask before writing |
| Code and Master disagree | List each conflict; the user picks; update the loser |
| Brand guide exists (PDF, site) | Primitives from the brand; semantics still checked for contrast |
| Many one-off values in code | Snap them to the nearest scale step in a cleanup pass; list the visible changes |
| Monorepo with several apps | One Master per product; shared primitives in a common file both import |

## Done when

`MASTER.md` reflects the chosen direction with all three layers and motion, every text pair passes contrast in every theme, the export exists in the stack's format, and the user approved the write.
