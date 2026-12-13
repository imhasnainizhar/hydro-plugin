---
name: motion-direction
description: Set a product's motion personality and motion language before any animation is built - tone (calm or kinetic, soft or sharp), one of four personalities (Playful, Premium, Corporate, Energetic) with concrete numbers, the hero/support/texture ranking, restraint rules and a consistency check - and save it into design-system/MASTER.md. Use on "define the motion style for our app", when animations feel inconsistent across screens, before a launch page, or at the motion step of hydro-your-ui-my-ux. motion then builds individual animations inside this direction.
---

# Motion Direction

`motion` makes one animation feel right. This skill makes all of them feel like the same product.

## Principles

1. **One language per product.** One easing family, one base timing, one transition family, one stagger rhythm. Exceptions are named.
2. **Personality before parameters.** Pick how the product should feel in motion, then let the numbers follow from it.
3. **Restraint is the default.** One wow moment per view. Everything else supports it or stays still.
4. **Numbers come from `motion`.** This skill picks among the tokens defined there; it never invents new durations or curves.

## Procedure

1. **Read** `design-system/MASTER.md` (feeling words, dials, style) and the product type.
2. **Place it on the tone matrix** (ask one question with a recommended answer):

   | | Soft | Sharp |
   |---|---|---|
   | **Calm** | Premium | Corporate |
   | **Kinetic** | Playful | Energetic |

3. **Take the personality's defaults** from the table below; adjust only with a reason.
4. **Write the motion language** (spec below) and the **ranking** of the product's key moments.
5. **Prove it:** a motion-lab `artifact` with the same three moments (enter a modal, add a list item, confirm an action) in the chosen personality, next to one neighbor personality for contrast. The user picks.
6. **Save** the spec into the Motion section of `MASTER.md` through `design-system` (ask before writing).

Default when the user has no opinion: **Corporate** for product UI and tools, **Playful** for illustration-led, lifestyle and kids products. Say it is a default.

## Personalities

| | Playful | Premium | Corporate | Energetic |
|---|---|---|---|---|
| Feel | friendly, bouncy, rewarding | calm, confident, expensive | clear, efficient, invisible | fast, bold, punchy |
| Base duration | `duration-base` (250–300ms) | `duration-base` high end → `duration-emphasis` | `duration-base` low end (200ms) | `duration-micro` → `duration-base` low end |
| Enter / exit | `ease-pop` / `ease-exit` | `ease-enter` / `ease-exit` | `ease-enter` / `ease-exit` | `ease-enter` / `ease-exit`, shorter |
| Gestures | `spring-bouncy` | `spring-smooth` | `spring-snappy` | `spring-snappy` |
| Overshoot | yes, on confirmations | never | never | rarely, small |
| Stagger | lists 60–80ms | lists 60ms, grids 30ms | lists 40ms, grids 20ms | lists 40ms, grids 20ms |
| Anticipation | yes, small | no | no | yes |
| Wow moment | celebratory micro-interaction | a slow, precise reveal | none needed | a fast, bold transition |
| Avoid | bounce on errors and money | anything quick or springy | decoration | slowness, long holds |

## Motion language spec (saved to MASTER.md)

```
## Motion
Personality: <Playful | Premium | Corporate | Energetic> (<default | chosen by user>)
Easing family: enter <token>, exit <token>, move <token>, pop <token or none>
Base timing: <token and value>; exits <x>% faster
Transitions: <one family, e.g. fade+rise 8px for enters, fade for exits, shared-element for drill-in>
Stagger: lists <ms>, grids <ms>, group cap <ms>
Intensity budget: <max simultaneous moving elements>, <max distance>, wow moments per view: 1
Hold: <how long a hero state holds before the next move>
Ranking:
  hero    <the 1–2 moments that get the strongest motion>
  support <moments that react to the hero>
  texture <ambient motion, or "none">
Reduced motion: <the global rule, e.g. "fades only, no parallax, no autoplay">
```

## Restraint rules

- One wow moment per view; if two compete, demote one to support.
- Texture never runs during a hero moment.
- Repeated actions (typing, scrolling, toggling a filter) get the shortest motion, or none.
- Errors and money never bounce.
- If removing an animation loses no meaning, remove it.

## Consistency check (before sign-off)

- [ ] Every animation in the product uses only the tokens named in the spec
- [ ] Same kind of change → same transition everywhere (all modals enter the same way)
- [ ] Ranking respected: no support motion longer or stronger than the hero
- [ ] Stagger and group cap match the spec
- [ ] Reduced-motion rule applied to every animation
- [ ] The motion lab still matches the shipped product

## Edge cases

| Situation | Do |
|---|---|
| Brand wants Playful, product is a finance tool | Playful on onboarding and empty states only; Corporate in flows that touch money |
| Marketing site and app share a brand | One personality; the marketing site gets a higher intensity budget, not a different language |
| Existing animations all differ | Inventory them, map each to the nearest spec token, list the visible changes, then migrate |
| User wants "like Apple" / "like Stripe" | Name the personality it maps to (usually Premium), then confirm in the motion lab |

## Done when

The personality is chosen (or marked default), the language spec and ranking are saved in `MASTER.md`, the user saw it in a motion lab, and the consistency check passes.
