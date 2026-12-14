# Design primitives

## Spacing grid

- **8px base**: 8, 16, 24, 32, 40, 48, 64, 80, 96, 128. Use **4px** steps (4, 12) for fine detail inside components.
- 4px base for dense data UIs (tables, dashboards, IDEs).
- Related items sit closer than unrelated ones (proximity groups before borders do).
- Padding inside a container ≤ spacing between containers.

## Layout grid

| Breakpoint | Columns | Gutter | Margin |
|---|---|---|---|
| mobile 360–599 | 4 | 16 | 16–24 |
| tablet 600–1023 | 8 | 24 | 32 |
| desktop 1024–1439 | 12 | 24 | 48–80 |
| wide ≥ 1440 | 12 (max content 1200–1440) | 32 | auto |

Text measure 45–75 characters. Align to the column edges; the baseline grid follows the line height.

## Auto layout (canvas and code)

- Every frame is an auto-layout stack (vertical or horizontal) with `gap` and `padding` from the spacing scale. In code that is flex/grid with `gap`.
- Children are **hug** (size to content), **fill** (take remaining space) or **fixed** (icons, avatars). Text containers fill; buttons hug.
- Nest stacks instead of using absolute positions; absolute only for badges, overlays and floating elements.
- Set min/max widths on fill elements so they don't stretch past readability.

## Type

- Scale ratio 1.2 (dense UI) to 1.25 (default) to 1.333 (editorial). Example 1.25: 12, 14, 16, 20, 25, 31, 39, 49.
- Body 16px minimum on the web (14px only in dense UIs). Line height 1.4–1.6 for body, 1.1–1.25 for headings.
- At most 2 families: a text face plus an optional display face. Weights: regular, medium, semibold, bold (skip the rest).
- Pairings: Inter + Inter Display (neutral); Geist + Geist Mono (technical); Söhne/General Sans + Instrument Serif (editorial); Satoshi + Fraunces (warm); IBM Plex Sans + Plex Mono (enterprise); DM Sans + DM Serif Display (friendly premium). Check licensing.
- Numbers in tables: tabular figures (`font-variant-numeric: tabular-nums`).

## Color hierarchy

**Layers of tokens**: primitive ramps (`blue-50…950`) → semantic roles (`accent`, `text-primary`) → component tokens (`button-bg`). Components use only semantic or component tokens.

**Ramps**: 11 steps (50–950), built in OKLCH so lightness steps look even; keep chroma lower at the extremes.

**Roles (light theme example)**:

| Role | Use |
|---|---|
| `bg` | page background (neutral-50 / white) |
| `surface` / `surface-raised` | cards, panels / menus, popovers |
| `border-subtle` / `border-strong` | dividers / inputs and focus outlines |
| `text-primary` / `secondary` / `tertiary` / `disabled` | 4 levels of emphasis (neutral-900 / 700 / 500 / 400) |
| `accent` / `accent-hover` / `on-accent` | primary actions, links, selection |
| `success` / `warning` / `danger` / `info` | status, each with a subtle bg and a strong fg variant |

**Hierarchy rules**
- 60-30-10: roughly 60% neutral background, 30% surfaces and secondary color, 10% accent.
- One accent for actions. A second accent only for a clearly different job (e.g. highlights in charts).
- Emphasis order: size → weight → color → position. Don't make everything bold or colored.
- Never color alone for meaning: pair it with an icon, text or shape.
- Contrast: text 4.5:1, large text (≥ 24px or 19px bold) 3:1, UI borders and icons 3:1.

## Themes

- **Dark mode is designed, not inverted.** Background near-black but not pure (#0B0B0F–#141418); raise elevation by **lighter surfaces**, not shadows; reduce accent chroma slightly; text primary ~ 90% white, not 100%.
- Themes swap semantic tokens only; components never change.
- High-contrast theme: borders on every interactive element, no meaning from subtle tints.

## Radius, elevation, borders

- Radius scale: 0, 2, 4, 8, 12, 16, 24, full. Nested radius = outer radius − padding.
- Elevation 0–4: none, card (subtle shadow or border), dropdown, modal, toast. Shadows soft and layered (two shadows: a tight one plus a large diffuse one).
- Borders 1px; use `border-subtle` for structure and `border-strong` for inputs.

## Icons and imagery

- One icon set, one stroke width (1.5 or 2px), on a 24px grid (16/20 in dense UIs).
- Icons align to text cap height; icon-only buttons need a label for screen readers and a 44px hit target.
- Images: consistent aspect ratios (1:1, 4:3, 16:9), rounded to the radius scale, with alt text.

## Components and states

Each interactive component: default, hover, focus-visible (2px outline, 2px offset, 3:1 contrast), pressed, disabled (not below 3:1 for its label if still informative), loading, and selected where relevant. Touch targets ≥ 44×44px.
