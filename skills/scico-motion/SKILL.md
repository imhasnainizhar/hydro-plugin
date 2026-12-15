---
name: scico-motion
description: Motion for UI: the product's motion personality, then each animation (easing, duration, springs, stagger, diagnosis of janky or floaty motion). Use whenever an animation or transition is added, tuned or fixed.
---

# Motion

Motion explains change. Every animation must do a job, and the user decides how much motion their product wants.

## Principles

1. **Ask before animating.** Goal and appetite first; motion that fights the product's personality is worse than none. If `scico/design-system/MASTER.md` has a motion section, it is the brief.
2. **Three pillars before any number:** *intent* (what should the user feel or understand), *narrative* (what changes, from where to where, in what order), *craft* (curves, timing, physics). Decide them in that order.
3. **Purpose per animation:** show cause and effect, keep orientation during a change, give feedback, or direct attention. No purpose, no animation.
4. **Three layers, ranked:** *primary* (hero: the one change the user must follow), *secondary* (support: related elements reacting), *ambient* (texture: background life). Primary gets the most time and the strongest curve; ambient never competes with it.
5. **Propose a few, never the catalog.** 2–4 motion ideas that match the answers, each tied to a moment in the UI.
6. **Transform and opacity.** Animate compositor-friendly properties; everything else needs a reason and a profile.
7. **Respect `prefers-reduced-motion`.** Every effect has a reduced fallback.

## Part 1: direction (once per product)

Before building individual animations, the product needs one motion language: a personality, one easing family, one base timing, one stagger rhythm and a ranking of its key moments. If `MASTER.md` already has a Motion section, that is the direction: skip to the interview rounds.

Otherwise, or when animations feel inconsistent across screens, read `references/direction.md` and run it: tone matrix → personality → language spec and ranking → motion lab → save into `MASTER.md` through `scico-design` (tokens). One short round is usually enough. Default when the user has no opinion: Corporate for product UI, Playful for illustration-led products (say it is a default).

Everything below is Part 2: each animation, inside that direction.

## Interview: ask only what is still unknown

| Round | Ask | Default |
|---|---|---|
| Goal | what motion should achieve (feedback, delight, storytelling, focus, premium feel); product, audience, app UI or marketing site | |
| Appetite | **Subtle** (fades, small slides, press feedback), **Expressive** (springs, stagger, shared elements) or **Cinematic** (parallax, scroll stories, 3D, kinetic type). The `scico-motion` dial in `scico-design` maps 1–3, 4–7, 8–10 | Subtle for apps, Cinematic for launches |
| Specifics | parallax or pinned scroll stories? slide directions, scale, rotation? 3D tilt, flips, WebGL? drag, swipe, inertia? snappy, smooth, bouncy or weighty (or the Part 1 personality)? low-end phones in scope? | only what the level makes relevant |
| Proposal | 2–4 picks from `references/catalog.md`, each with where it appears, layer, why it serves the goal, duration band and curve by token name, tech, and the reduced-motion fallback. Prototype the riskiest one first | |

Prototype in Claude Design (claude-artifacts `guide` with intent `design`), or in a tryable `artifact` with sliders for duration, easing, distance and stagger. Figma only if the user asks.

## Motion tokens (the source of truth)

Every other Scico skill refers to these names; change values only here.

| Token | Value | Use |
|---|---|---|
| `duration-micro` | 100–150ms | press, toggle, checkbox, hover color |
| `duration-base` | 200–300ms | menus, tooltips, cards, small layout changes |
| `duration-emphasis` | 400–500ms | page transitions, modals, large reveals |
| `duration-cinematic` | 600–1000ms | hero moments, scroll stories, launches (never in app flows) |
| `ease-enter` | `cubic-bezier(0.16, 1, 0.3, 1)` | things arriving: fast start, soft landing |
| `ease-exit` | `cubic-bezier(0.7, 0, 0.84, 0)` | things leaving: gentle start, quick finish |
| `ease-move` | `cubic-bezier(0.65, 0, 0.35, 1)` | things moving on screen from A to B |
| `ease-pop` | `cubic-bezier(0.34, 1.56, 0.64, 1)` | playful arrival with a small overshoot |
| `spring-snappy` / `spring-smooth` / `spring-bouncy` | stiffness 400 / 200 / 300, damping 30 / 26 / 15 | gestures and interruptible motion |

Curve shapes, CSS and library equivalents: `references/easing-curves.md`.

## Timing rules

- **Scale with distance and size.** Small moves (≤ 100px, small elements) take the low end of a band; full-screen moves take the high end or the next band. Tablets run about 30% longer than phones; watches about 30% shorter.
- **Exits are faster** than entrances by about 20–30%: the user already knows what is leaving.
- **Stagger:** lists 40–80ms per item, grids 20–40ms per item. The whole group finishes within 600–800ms; past that, stop staggering and fade the rest in together.
- **The 1/3 rule:** no element travels more than a third of the screen in one move, and no more than a third of the visible elements move at once.
- **Anticipation** (60–120ms small counter-move before a big move) for playful and energetic personalities only. **Follow-through:** let secondary parts settle 50–100ms after the primary. **Arcs:** large moves travel on a slight curve, not a straight line.
- **Springs or durations:** springs for anything a finger drives or that can be interrupted mid-flight; duration curves for scripted transitions. Never mix both on the same element.
- **Hold:** after an emphasis or cinematic move, hold still long enough to read (at least as long as the move took).

## Diagnosis: when it feels wrong

| Feels | Usually because | Fix |
|---|---|---|
| Stiff, robotic | linear or symmetric curve; everything moves at once | `ease-enter` / `ease-exit`; stagger secondaries; add follow-through |
| Floaty, slow | duration too long for the distance; soft curve on a small move | drop one band; snappier curve; exits faster than enters |
| Cheap, cheesy | overshoot everywhere; bounce on serious UI; many effects at once | `ease-pop` only for playful moments; one wow moment per view |
| Mechanical | identical timing on every element; no hierarchy | rank primary/secondary/ambient; vary by distance and size |
| Janky | animating layout properties; heavy blur or shadow while moving | transform and opacity only; promote the layer during the move; profile |
| Disorienting | elements travel too far or from nowhere | the 1/3 rule; enter from the trigger's origin; shared-element transitions |
| Nauseating | parallax or zoom on large areas; no reduced-motion path | smaller ranges; reduced-motion fallback; never autoplay big movement |

The twelve classic principles, with numeric UI examples, are in `references/twelve-principles.md`.

## Build rules

- Interruptible: a new input retargets the running animation, it never queues.
- Gesture-driven motion uses springs so release velocity carries over.
- One focal motion at a time; related elements move together.
- `will-change` only during the animation. Profile on a throttled CPU; target 60fps (120 on capable displays).
- Scroll effects use scroll timelines or IntersectionObserver, never scroll-event handlers doing layout.
- Reduced motion: replace movement with opacity or instant changes; disable parallax, autoplay and 3D.
- Never flash more than 3 times per second.

## Edge cases

| Situation | Do |
|---|---|
| Rapid repeated toggles | Retarget from the current value; no stacking |
| List reorder or filtering | Layout (FLIP) animation with keys; within the stagger cap |
| Route transitions in SPA | View Transitions API where supported; crossfade fallback |
| Heavy 3D or WebGL on mobile | Static or 2D fallback below a capability threshold |
| Motion hides latency | Pair it with real progress; never fake speed |
| User wants "like site X" | Name the motion styles X uses from the catalog; `explorer` can find more references |
| Product has no motion personality yet | Run Part 1 first; one short round is enough |

## Done when

Each animation has a purpose and a layer, uses the tokens above, respects the stagger cap and the 1/3 rule, is interruptible, has a reduced-motion fallback, and runs smoothly on the slowest target device.
