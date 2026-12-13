# Motion catalog (30 styles)

Timings here are starting points inside the bands defined in `../SKILL.md`; the token names there win.

Propose only the 2–4 that serve the user's goal and appetite (S = subtle, E = expressive, C = cinematic).

| # | Style | Level | Use for | Tech | Timing | Reduced-motion fallback |
|---|---|---|---|---|---|---|
| 1 | Fade | S | appear/disappear, content swaps | CSS opacity | `duration-base`, `ease-enter` / `ease-exit` | keep (opacity only) |
| 2 | Slide / translate | S | drawers, toasts, menus entering from their origin | transform translate | 200–300ms ease-out | fade |
| 3 | Scale / zoom | S | popovers, modals growing from their trigger | transform scale (0.95→1) + fade | 150–250ms | fade |
| 4 | Press feedback | S | buttons, cards on tap | scale 0.97 on press | 100ms | color change |
| 5 | Skeleton shimmer | S | loading placeholders | gradient translate | 1.2–1.6s loop | static skeleton |
| 6 | Number counter / odometer | S | stats, prices updating | tween values, tabular figures | 400–800ms | instant value |
| 7 | Stagger | E | lists and grids entering | per-item delay: lists 40–80ms, grids 20–40ms | whole group ≤ 600–800ms | fade all at once |
| 8 | Spring bounce | E | playful confirmations, toggles, drops | spring physics | spring-bouncy | no overshoot |
| 9 | Shared element / morph | E | thumbnail → detail, card → modal | View Transitions, Motion `layoutId`, FLIP | 300–450ms | crossfade |
| 10 | Layout animation (FLIP) | E | reorder, filter, expand/collapse | FLIP, Motion `layout` | 250–350ms | instant |
| 11 | Micro-interaction bursts | E | like, favorite, success check | SVG/Lottie/Rive | 300–600ms | static state change |
| 12 | Page / route transition | E | navigation between views | View Transitions API | 250–400ms | crossfade or none |
| 13 | Gesture drag with inertia | E | carousels, sheets, swipe-to-dismiss | pointer events + springs | velocity-based | snap without momentum |
| 14 | Magnetic hover | E | CTAs, cursor-attracting buttons | pointer position → translate | spring-smooth | none |
| 15 | Text reveal (lines/words) | E | headlines entering | split text + clip/translate | 400–700ms, staggered | fade |
| 16 | Line drawing | E | icons, diagrams, signatures | SVG stroke-dashoffset | 600–1200ms | show drawn |
| 17 | SVG path morph | E | icon state changes (play↔pause, menu↔close) | path interpolation (flubber, GSAP MorphSVG) | 200–300ms | instant swap |
| 18 | Marquee / infinite loop | E | logo strips, tickers | CSS translate loop | linear, slow | static row, pausable |
| 19 | Parallax layers | C | heroes, storytelling depth | scroll-linked translate at different speeds | scroll-bound | flat layers |
| 20 | Scroll-triggered reveal | C | sections entering on scroll | IntersectionObserver / `animation-timeline: view()` | 400–600ms once | visible immediately |
| 21 | Scroll-linked scrubbing | C | progress bars, product rotations tied to scroll | scroll timelines, GSAP ScrollTrigger scrub | scroll-bound | static frames |
| 22 | Pinned scrollytelling | C | step-by-step product stories | sticky sections + scrub | scroll-bound | stacked static sections |
| 23 | 3D tilt on hover | C | cards, product shots | perspective + rotateX/Y from pointer | spring-smooth, ≤ 10° | none |
| 24 | 3D card flip | C | reveal back side, quizzes | rotateY 180°, backface-visibility | 400–600ms | crossfade |
| 25 | 3D carousel / cylinder | C | galleries, showcases | rotateY on a ring with perspective | spring or 500ms | flat carousel |
| 26 | Depth zoom (z-axis) | C | entering a section "into" the screen | translateZ / scale with perspective | 500–800ms | fade |
| 27 | Kinetic typography | C | campaigns, launches, music | per-letter transforms, variable font axes | choreographed | static type |
| 28 | Ambient gradient drift | C | hero backgrounds, AI products | animated mesh/conic gradients | 10–30s loop | static gradient |
| 29 | Particles / WebGL shaders | C | immersive heroes, data art | Three.js, OGL, shaders | continuous, GPU | static image |
| 30 | Cursor follower / trail | C | creative portfolios | pointer-linked elements with lag | spring | native cursor only |

Pairing guide:
- **Apps:** 1–4, 7, 9–10, 12 (+ 5, 6 where relevant).
- **Marketing:** 15, 19–22, 23, 28.
- **Premium product launch:** 21–22, 26, 27, 29, with strict fallbacks.
