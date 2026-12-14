---
name: motion
description: Use whenever an animation or transition is added, tuned or fixed - including when motion feels floaty, slow, stiff, janky, cheap, bouncy or takes too long to settle - and for micro-interactions, springs and easing, page transitions, stagger, parallax, scroll-linked storytelling, 3D and gesture physics. Owns the motion numbers (named easing curves, four duration bands scaled by distance, stagger caps, the 1/3 rule, anticipation and follow-through), a diagnosis table for motion that feels wrong, and a catalog of 30 motion styles. Asks goal and appetite before proposing a few. Part 1 sets the product's motion personality and language (tone matrix, Playful/Premium/Corporate/Energetic, hero/support/texture ranking, restraint rules, consistency check) and saves it into design-system/MASTER.md; use it on "define the motion style for our app", when animations feel inconsistent across screens, or before a launch page.
---

# Motion

Motion explains change. Every animation must do a job, and the user decides how much motion their product wants.

## Principles

1. **Ask before animating.** Goal and appetite first; motion that fights the product's personality is worse than none. If `design-system/MASTER.md` has a motion section, it is the brief.
2. **Three pillars before any number:** *intent* (what should the user feel or understand), *narrative* (what changes, from where to where, in what order), *craft* (curves, timing, physics). Decide them in that order.
3. **Purpose per animation:** show cause and effect, keep orientation during a change, give feedback, or direct attention. No purpose, no animation.
4. **Three layers, ranked:** *primary* (hero: the one change the user must follow), *secondary* (support: related elements reacting), *ambient* (texture: background life). Primary gets the most time and the strongest curve; ambient never competes with it.
5. **Propose a few, never the catalog.** 2–4 motion ideas that match the answers, each tied to a moment in the UI.
6. **Transform and opacity.** Animate compositor-friendly properties; everything else needs a reason and a profile.
7. **Respect `prefers-reduced-motion`.** Every effect has a reduced fallback.

## Part 1: direction (once per product)

Before building individual animations, the product needs one motion language: a personality, one easing family, one base timing, one stagger rhythm and a ranking of its key moments. If `MASTER.md` already has a Motion section, that is the direction: skip to the interview rounds.

Otherwise, or when animations feel inconsistent across screens, read `references/direction.md` and run it: tone matrix → personality → language spec and ranking → motion lab → save into `MASTER.md` through `design-system`. One short round is usually enough. Default when the user has no opinion: Corporate for product UI, Playful for illustration-led products (say it is a default).

Everything below is Part 2: each animation, inside that direction.

## Interview rounds

**Round 1: goal.** What should motion achieve here (feedback, delight, storytelling, guiding focus, premium feel)? Product type and audience? Where: app UI, marketing site or both?

**Round 2: appetite.** Pick a level (the `motion` dial in `design` maps onto it: 1–3 subtle, 4–7 expressive, 8–10 cinematic):
- **Subtle** (functional only: fades, small slides, press feedback) [default for apps]
- **Expressive** (springs, stagger, shared-element transitions)
- **Cinematic** (parallax, scroll storytelling, 3D, kinetic type) [marketing and launches]

**Round 3: specifics.** Ask only what the level makes relevant:
- Parallax or scroll-driven sections? Pinned "scrollytelling"?
- Translations and transforms: slide directions, scale/zoom, rotation?
- 3D: tilt on hover, card flips, depth zoom, 3D carousels or WebGL scenes?
- Gestures: drag, swipe, pull-to-refresh, inertia?
- Brand feel: snappy, smooth, bouncy, or weighty? (Or point at the personality from Part 1.)
- Devices: low-end phones in scope? (limits 3D and blur)

**Round 4: proposal.** 2–4 picks from `references/catalog.md`, each as: where it appears, its layer (primary/secondary/ambient), why it serves the goal, duration band and curve by token name, tech, and the reduced-motion fallback. Prototype the riskiest one before building.

## Where to prototype

- **Claude Design** (recommended): call the claude-artifacts `guide` tool with intent `design` and prototype the motion in the design it creates.
- **Figma** only if the user asks for it (never offer it). Load its motion and 3D-transform skills before using Figma tools.
- **Code**: a tryable `artifact` with sliders for duration, easing, distance and stagger, so the user tunes the feel and copies the values back.

## Motion tokens (the source of truth)

Every other Hydro skill refers to these names; change values only here.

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
