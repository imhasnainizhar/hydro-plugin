# Easing curves

Four named curves cover nearly all UI motion. Token names are defined in `../SKILL.md`; this file is how to use them.

| Token | cubic-bezier | Shape | Use | Avoid on |
|---|---|---|---|---|
| `ease-enter` | `0.16, 1, 0.3, 1` | strong ease-out: most of the move happens early, long soft landing | modals, menus, toasts, cards arriving | elements leaving (they seem to linger) |
| `ease-exit` | `0.7, 0, 0.84, 0` | ease-in: slow start, accelerates away | dismissals, items removed, screens leaving | entrances (they seem to arrive late) |
| `ease-move` | `0.65, 0, 0.35, 1` | symmetric ease-in-out | an element moving between two on-screen positions, reordering, carousels | appear/disappear |
| `ease-pop` | `0.34, 1.56, 0.64, 1` | overshoots ~10% then settles | playful confirmations, badges, likes | serious UI, large elements, anything repeated often |

`linear` only for continuous loops (spinners, marquees, progress tied to time) and scroll-scrubbed motion.

## In code

```css
:root {
  --ease-enter: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-exit:  cubic-bezier(0.7, 0, 0.84, 0);
  --ease-move:  cubic-bezier(0.65, 0, 0.35, 1);
  --ease-pop:   cubic-bezier(0.34, 1.56, 0.64, 1);
}
```

| Library | How |
|---|---|
| Motion (Framer Motion) | `transition={{ ease: [0.16, 1, 0.3, 1], duration: 0.25 }}`; springs: `{ type: "spring", stiffness: 400, damping: 30 }` |
| GSAP | `CustomEase.create("enter", "0.16,1,0.3,1")` |
| SwiftUI | `.timingCurve(0.16, 1, 0.3, 1, duration: 0.25)`; springs: `.spring(response:dampingFraction:)` (convert stiffness/damping) |
| Jetpack Compose | `CubicBezierEasing(0.16f, 1f, 0.3f, 1f)`; `spring(stiffness = 400f, dampingRatio = …)` |
| Flutter | `Cubic(0.16, 1, 0.3, 1)` |
| React Native Reanimated | `Easing.bezier(0.16, 1, 0.3, 1)`; `withSpring(v, { stiffness: 400, damping: 30 })` |

## Distance scaling

| Travel | Band |
|---|---|
| ≤ 100px or a small element | low end of `duration-base` (≈ 200ms), or `duration-micro` for state changes |
| up to 1/3 of the screen | `duration-base` high end (≈ 300ms) |
| full-screen change (route, sheet) | `duration-emphasis` |
| storytelling, hero | `duration-cinematic` |

Device factor: tablet ×1.3, desktop ×1.0–1.2 for large surfaces, watch ×0.7.

## Springs

| Token | stiffness / damping | Feel |
|---|---|---|
| `spring-snappy` | 400 / 30 | quick, no visible bounce; default for gestures |
| `spring-smooth` | 200 / 26 | soft and calm; premium hover and follow effects |
| `spring-bouncy` | 300 / 15 | visible overshoot; playful only |

A spring has no fixed duration; check that it settles within the band you would have used.
