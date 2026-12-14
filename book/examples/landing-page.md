---
description: A landing page designed with the design skills.
---

# Example: a landing page with the design skills

{% hint style="info" %}
Illustrative. You can use the design skills with or without Scico mode.
{% endhint %}

> **You:** Design a landing page for my invoicing app.

## `design` takes the lead

1. **Look first:** finds your tokens in `tailwind.config`, no saved system, and sends `explorer` to find recent invoicing-tool references. It shows you a profile.
2. **Goal:** "Freelancers; mostly desktop; the one action is *start free*; no brand yet."
3. **Taste:** you answer "calm, trustworthy, a bit warm"; light mode.
4. **Primitives** (each with a default): 8px grid, comfortable density, 1.25 type scale, one accent.
5. **Directions:** three, each with why it fits and a mini token set: *Modern Clean*, *Editorial*, *Organic/Natural*. Not all sixteen.
6. **Draw** on Claude Design. You comment on the hero: "less stock-photo, more product".
7. **Refine** twice, then approve.

## Saved and extended

- `design-system` writes `design-system/MASTER.md` (color ramps in OKLCH → semantic roles → component tokens, radius, elevation, motion).
- `motion` Part 1 asks your appetite and picks *Premium*: subtle fades, one hero reveal, reduced-motion fallbacks.

## Built

`design-to-code` implements the page in your components and tokens, runs the token-compliance pass, and screenshots it at 375, 768 and 1280px. Empty, loading and error states are checked.

## Studio mode variant

> **You:** Let me tweak it myself.

The agent opens a live page: sliders for spacing and radius, color pickers for the accent, a prompt box. You change the accent and type "make the hero shorter"; it reads both and redraws.
