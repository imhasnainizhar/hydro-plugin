# Per-stack notes

How the design system's tokens (`scico/design-system/tokens.css` or `tokens.json`) reach components in each stack, and the traps each stack has.

| Stack | Tokens | Layout | Motion | Watch out |
|---|---|---|---|---|
| **React / Next.js** | CSS variables from `tokens.css` in the root layout; theme via `data-theme` on `<html>` | flex/grid with `gap`; container queries for components | Motion (Framer Motion) or CSS transitions; View Transitions for routes | hydration flash of the wrong theme: set the theme in a blocking script or cookie; `next/font` for fonts to avoid layout shift |
| **Vue / Nuxt** | CSS variables; `useColorMode` for themes | same as web | `<Transition>` / `<TransitionGroup>` with CSS classes using token vars | scoped styles hiding token overrides; SSR theme flash as in Next |
| **Svelte / SvelteKit** | CSS variables; theme on `<html>` | same as web | built-in `transition:` and `animate:flip` with the token durations | inline magic numbers in `transition:fly={{ y: 20 }}`: move them to named constants |
| **Tailwind + shadcn/ui** | Tailwind reads the CSS variables (`colors: { accent: 'var(--color-accent)' }`); shadcn already uses `--primary` etc.: map our semantic names onto them | utility classes on the spacing scale only (`gap-4` = 16px) | `tailwindcss-animate` or custom `transitionTimingFunction` entries named after our tokens | arbitrary values (`p-[13px]`, `text-[#333]`) are token violations; lint them |
| **React Native** | a typed `tokens.ts` generated from DTCG JSON; theme via context | flexbox only (column by default); `gap` supported in recent versions | Reanimated (`withTiming` with `Easing.bezier`, `withSpring`) | no CSS variables; Android elevation vs iOS shadow differ: map elevation tokens per platform |
| **SwiftUI** | a `Theme` struct or asset catalog colors generated from DTCG; Dynamic Type for text | stacks with `spacing:` from the scale | `.animation(.timingCurve(...))`, `.spring(...)` | hard-coded `.padding(13)`; respect `accessibilityReduceMotion` |
| **Jetpack Compose** | `MaterialTheme` with a custom `ColorScheme` and `Typography` from tokens; `CompositionLocal` for extras | `Column`/`Row` with `Arrangement.spacedBy` | `tween(easing = CubicBezierEasing(...))`, `spring(...)` | dp vs sp: type in sp so it scales; dynamic color may override the brand: decide explicitly |
| **Flutter** | `ThemeData` + `ThemeExtension` generated from tokens | `Column`/`Row` with `SizedBox` gaps from the scale | `Curves` replaced by `Cubic(...)` constants named after tokens | `MediaQuery.textScaler` for accessibility; Material defaults leaking in |

Rule for every stack: a component never contains a raw color, a spacing number off the scale, a raw duration or a raw curve. If the stack has no way to name a value, generate a constant from the tokens file.
