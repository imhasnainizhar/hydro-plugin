---
name: design-to-code
description: Implement a design (from Claude Design, Figma, a screenshot or a mockup) as production code that matches it faithfully, using the project's components and tokens, filling in missing states and breakpoints, and proving fidelity with side-by-side screenshots. Use for "build this design", "implement this Figma/Claude design", or "make it look like this".
---

# Design to Code

The design is the intent; the code is the truth. Match the intent faithfully, and say where the code must differ.

## Principles

1. **Reuse before create.** Every design element maps to an existing component or token first.
2. **Tokens, not magic numbers.** Colors, spacing, radius, type and motion come from tokens.
3. **Structure, then components, then style.** Semantic layout first; pixels last.
4. **Fill the gaps the design left.** Missing states and breakpoints are your job, done in the design's spirit.
5. **Prove it visually.** Side-by-side screenshots, not "looks right".

## Read the source

| Source | How |
|---|---|
| Claude Design artifact | read it with the artifacts tools (read_artifact / list_files) and take its tokens and structure |
| Figma | if connected, load the Figma design-to-code skill first, then pull design context and variables; if not connected, tell the user to run `/mcp` and authorize figma, or work from screenshots |
| Screenshot / mockup | measure from it; confirm uncertain values with the user |

List the frames, components, tokens, states and breakpoints present, and the ones missing.

## Map to the codebase

| Design element | Map to | If missing |
|---|---|---|
| color / type / spacing value | existing token | add a token (named by role) or flag the mismatch |
| component (button, input, card) | existing component and variant | add a variant if it is close; new component if not, and say so |
| icon | the project's icon set | ask; never mix icon sets |
| layout | flex/grid with `gap` from the scale | same; auto layout maps 1:1 to flex |

Near-miss values (15px vs a 16px token) snap to the token unless the user says the difference matters.

## Build

1. Semantic HTML and layout (landmarks, headings in order, lists, buttons vs links).
2. Components and props.
3. Styling via tokens. Mobile first, then the larger breakpoints.
4. States: every state in the design, plus hover, focus-visible, pressed, disabled, loading, empty and error if missing.
5. Motion per the `motion` tokens, if the design specifies it.
6. Accessibility: labels, alt text, focus order, contrast checks.

## Token compliance pass

After building, scan the changed components for values that bypass the system:

```bash
grep -rnE '#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|[^-a-z]([1-9][0-9]*)px' <changed component files>
```

Every hit is either replaced by a token, or listed as an intentional exception with a reason (a 1px hairline, an SVG path). Durations and easings in components must be motion token names, never raw milliseconds or `cubic-bezier(...)`. Per-stack token wiring: `references/stacks.md`.

## Fidelity check

- Screenshot at the design's widths plus 375, 768 and 1280.
- Compare side by side (or overlay): spacing, alignment, type size and weight, color, radius, icon size.
- Fix the differences, then rescreenshot. Two passes minimum.

## Edge cases

| Situation | Do |
|---|---|
| Design breaks the design system | Implement within the system; list the deviations for the designer |
| Value fails contrast | Use the nearest accessible token; flag it |
| Design shows only desktop | Derive mobile from the same primitives; show the user before polishing |
| Fonts not licensed for web | Flag it; propose the closest licensed alternative |
| Text in the design is fake | Use realistic lengths; test the longest case |
| Images exported at the wrong size | Re-export at 1× and 2× (or SVG for icons), lazy-load below the fold |
| No `design-system/MASTER.md` yet | Build from the design's values, then hand them to `design-system` so the next screen reuses them |

## Done when

All screens and states are built from tokens and components, the token compliance pass is clean or its exceptions listed, the screenshots match within the agreed tolerance, the deviations are listed, and accessibility checks pass.
