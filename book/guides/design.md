---
description: The six design and UI skills and how they meet Scico mode.
---

# Design and UI skills

Six skills that design **with** you. They ask your goal and taste first, propose two or three fitting options, draw them where you can react, and iterate.

| Skill | Use for |
|---|---|
| `design` | the foundation: stack detection, interview, primitives, 16 style directions, priority rules, pre-delivery checklist, and **studio mode** |
| `design-system` | the saved system: `design-system/MASTER.md`, page overrides, three-layer tokens, CSS or DTCG export |
| `motion` | Part 1: the product's motion personality. Part 2: each animation, with named curves, duration bands and 30 styles |
| `scico-your-ui-my-ux` | whole flows: five gates from goal to validated screens |
| `design-to-code` | implement a Claude Design, Figma or screenshot design in your stack with a token-compliance pass |
| `artifact` | a live options panel or motion lab to try choices before committing |

## A session

```
look first ─► goal ─► taste ─► primitives ─► 2–3 directions ─► draw ─► your feedback ─► refine ─► build
```

1. **Look first.** The agent builds a preference profile from your code tokens, saved preferences, Claude Design systems and `explorer` research. It shows you and asks only about gaps.
2. **Ask.** Two to four questions per round, each with a default.
3. **Propose.** Only the directions that fit, each with a mini token set.
4. **Draw** on Claude Design (default), Figma (only on request) or in code.
5. **Loop** until you're happy, then **build** with `design-to-code`.

## Studio mode

Ask to "design with an artifact" or tweak it yourself. The agent opens a live page with controls for every token and a prompt box. It reads both back and redraws until you approve.

## Quality bar (always on)

Contrast 4.5:1 for text and 3:1 for UI; touch targets of at least 44px; visible focus; empty, loading, error and long-content states; `prefers-reduced-motion`; screenshots at 375, 768 and 1280px.

## Where design meets Scico mode

| Design output | Lives in |
|---|---|
| Tokens, type, color, motion personality | `design-system/MASTER.md` |
| What a user can see or do ("the cart shows savings") | `BH-xx` in `scico/business-rules.md`, so it gets a Co-Chief test |
| Accessibility, speed bars | `NF-xx` rules |
| The chosen direction and why | `scico/design-decisions.md` row pointing at `MASTER.md` |

Chief doesn't draw or code the UI. It routes to `design`, records the outcome, and a scico-agent builds from the saved system.
