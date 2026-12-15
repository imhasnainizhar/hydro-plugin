---
name: design-to-code
description: Implement a design (Claude Design, Figma, screenshot) as production code that matches it, with proof.
---

# Design to code

The design is the intent; the code is the truth. Match the intent and say where the code must differ. A scico-agent does the build.

## Pipeline

| Stage | Do |
|---|---|
| **Read** | Claude Design: read the artifact (`read_artifact`, `list_files`) for tokens and structure. Figma: if connected, load the Figma design-to-code skill, then pull context and variables; if not, tell the user to run `/mcp` and authorize figma, or work from screenshots. Screenshot: measure it and confirm doubtful values. List the frames, components, tokens, states and breakpoints present and missing |
| **Map** | each value to an existing token; each component to an existing component and variant (add a variant if close, a new component only if not, and say so); icons from the project's set, never mixed; layout to flex or grid with `gap` from the scale. A near miss (15px vs a 16px token) snaps to the token unless the user says it matters |
| **Build** | semantic structure first (landmarks, ordered headings, buttons versus links), then components and props, then token styling, mobile first. Every state in the design plus hover, focus-visible, pressed, disabled, loading, empty, error. Motion from `scico-motion` tokens. Labels, alt text, focus order, contrast |
| **Comply** | scan the changed files for bypasses (below) |
| **Prove** | screenshots at the design's widths plus 375, 768 and 1280, side by side or overlaid: spacing, alignment, type, color, radius, icon size. Fix, reshoot; two passes minimum |

Token compliance scan:

```bash
grep -rnE '#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|[^-a-z]([1-9][0-9]*)px' <changed component files>
```

Every hit becomes a token or an intentional exception with a reason (a 1px hairline, an SVG path). Durations and easings are motion token names, never raw milliseconds or `cubic-bezier(...)`. Per-stack token wiring: `references/stacks.md`.

## When the design and the system disagree

| Situation | Do |
|---|---|
| Design breaks the design system | Build within the system; list the deviations for the designer |
| A value fails contrast | Use the nearest accessible token and flag it |
| Desktop only | Derive mobile from the same primitives; show it before polishing |
| Fonts not licensed for the web | Flag it; propose the closest licensed one |
| Fake text | Realistic lengths; test the longest |
| Images at the wrong size | Re-export 1× and 2× (SVG for icons); lazy-load below the fold |
| No `scico/design-system/MASTER.md` | Build from the design's values, then record them with `scico-design` (tokens) |

Done when all screens and states come from tokens and components, the scan is clean or its exceptions listed, screenshots match, deviations are listed and accessibility passes.
