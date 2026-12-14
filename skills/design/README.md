# Hydro UI skills

Six skills that design **with** you, not at you: they ask your goal and taste first, propose a few fitting options, draw them on a canvas you can react to, and iterate on your feedback.

| Skill | Use it for |
|---|---|
| [design](SKILL.md) | foundation: stack detection, goal and taste interview, primitives, style directions, themes and color, priority rules and a pre-delivery checklist; studio mode lets you edit the design in a live page and prompt Claude from it |
| [design-system](../design-system/SKILL.md) | the saved system: `design-system/MASTER.md`, page overrides, three-layer tokens, CSS/DTCG export |
| [motion](../motion/SKILL.md) | the product's motion personality and language (Part 1), then each animation: curves, duration bands, stagger, diagnosis, 30 motion styles |
| [hydro-your-ui-my-ux](../hydro-your-ui-my-ux/SKILL.md) | whole flows: five gates from goal to validated screens |
| [design-to-code](../design-to-code/SKILL.md) | turning a Claude Design / Figma / screenshot design into production code |
| [artifact](../artifact/SKILL.md) | tryable options panels, prototypes and motion labs for decisions |

## How a design session goes

```
look first ─► your goal ─► your taste ─► primitives ─► 2–3 directions ─► drawn on canvas ─► your feedback ─► refine ─► build
  (profile)       (ask gaps)  (ask gaps)        (ask+default)   (propose)        (Claude Design)      (live loop)
```

0. **Look first:** the agent builds a preference profile from your codebase tokens, saved preferences, existing Claude Design systems and explorer research, shows it to you, and asks only about what it could not find.
1. **Goal (ask):** what it is, who uses it, on which device, the one action that matters, any brand.
2. **Taste (ask):** three feeling words, sites you love, light/dark.
3. **Primitives (ask, with a recommended default):** grid, density, type, color hierarchy, corners.
4. **Directions (propose):** only the 2–3 styles that fit your answers, each with why it fits and a mini token set. Never the whole catalog.
5. **Draw:** on the canvas (below).
6. **Feedback loop:** you react (comment, pick, tweak values in an options panel); the agent reads your feedback and redraws. Repeat until you're happy.
7. **Build:** `design-to-code` turns the chosen design into code using your tokens.

Each round is 2–4 questions, and every question comes with a default you can simply accept.

## Canvases

| Canvas | Status | Notes |
|---|---|---|
| **Claude Design** | recommended | designs are created inside Claude from your account's Design type (the agent calls the artifacts `guide` tool with intent `design`). Brand tokens and components go into a Design System type. Best integration: the agent can read your changes and iterate in the same session |
| **Figma** | only on request | the agent never asks about Figma. If you want it, say so; run `/mcp` and authorize Figma |
| **Code** | when going straight to product | built in your components and tokens, then screenshotted at 375 / 768 / 1280px |

Only the standalone [Claude Design](https://claude.com/product/design) website (claude.ai/design) is closing on December 14, 2026. The feature itself is moving into Claude as an artifact type on every plan (Free, Pro, Max, Ultra, Team and Enterprise). The skills use that in-Claude Design type, not the standalone site.

## Primitives (from [references/primitives.md](references/primitives.md))

- **Spacing:** 8px grid (8, 16, 24, 32, 48, 64…), 4px steps for fine detail; 4px base for dense data UIs.
- **Layout grid:** 4 / 8 / 12 columns for mobile / tablet / desktop, set gutters and margins, max content 1200–1440px.
- **Auto layout:** every frame is a stack with gap and padding from the scale; children hug, fill or fixed; absolute positioning only for overlays.
- **Type:** scale ratio 1.2–1.333; body ≥ 16px; at most 2 families; tabular numbers in data; six vetted pairings.
- **Color hierarchy:** primitive ramps (50–950, OKLCH) → semantic roles (`bg`, `surface`, `text-primary/secondary/tertiary`, `accent`, status) → component tokens; 60-30-10 balance; one action accent; contrast 4.5:1 for text, 3:1 for UI.
- **Themes:** dark mode designed, not inverted (raised surfaces get lighter, accents desaturated, text ~90% white); themes swap semantic tokens only.
- **Radius, elevation, icons, states:** a radius scale with nested-radius math, 5 elevation levels, one icon set, and all 6 interactive states on every component.

## Style options (16, from [references/styles.md](references/styles.md))

Modern Clean · Minimal · Swiss/International · Organic/Natural · Neo-Brutalism · Glassmorphism · Bento Grid · Editorial/Magazine · Dark Tech · Material You · Claymorphism · Luxury/Elegant · Playful/Illustrated · Retro/Y2K · Enterprise Dense · Aurora/Gradient Mesh. Mixes are welcome (e.g. Modern Clean app + Aurora hero).

## Motion options (30, from [../motion/references/catalog.md](../motion/references/catalog.md))

The agent first asks your appetite, then proposes from that level:

- **Subtle** (apps): fade, slide/translate, scale, press feedback, skeleton shimmer, number counter.
- **Expressive:** stagger, spring bounce, shared-element morph, layout (FLIP), micro-interaction bursts, page transitions, drag with inertia, magnetic hover, text reveal, line drawing, SVG path morph, marquee.
- **Cinematic** (marketing): parallax, scroll-triggered reveals, scroll-linked scrubbing, pinned scrollytelling, 3D tilt, 3D card flip, 3D carousel, depth zoom, kinetic typography, ambient gradient drift, particles/WebGL, cursor follower.

Every motion has tokens (duration band, named curve, spring) and a reduced-motion fallback. The product's overall personality (Playful, Premium, Corporate, Energetic) comes from `motion` Part 1 and is saved in `MASTER.md`.

## Discovery: finding what's new

The agent sends **[explorer](../../agents/explorer.md)** proactively, at the start and whenever your answers shift the direction. Explorer researches what matches your preferences (references you named, your product category, current work in the styles you lean toward) and returns 3–5 recent sources with links and the primitives they share. The agent proposes from those, citing the sources.

## Quality bar (always on)

- Contrast checks pass; touch targets are ≥ 44px; visible focus states.
- Empty, loading, error and long-content states are designed, not just the happy path.
- `prefers-reduced-motion` is respected.
- Screens are checked as real screenshots at mobile, tablet and desktop widths.
