---
name: design
description: Use first for any visual design or UI request - a page, screen, landing or pricing page, dashboard, component, restyle, theme, colors or layout - on Claude Design, Figma or in code, before design-to-code or motion. Detects the stack, loads the saved design-system/MASTER.md and page overrides, builds a preference profile (codebase tokens, saved preferences, Claude Design systems, explorer research), asks only about the gaps, then proposes 2–3 directions from real primitives (8px grid, auto layout, type scale, color roles, radius, elevation) and a catalog of 16 styles, works in priority order (accessibility and touch first) and runs a pre-delivery checklist. Never dumps every option at once. Has a studio mode for when the user asks to design with an artifact, a GUI or a visual editor, or wants to tweak the design themselves, it asks through a live studio page with controls for every token and a prompt box, reads both back and redraws until the user approves.
---

# Design

Ask, then propose, then refine. A design that matches the user's goal beats a design that shows off options.

## Principles

1. **Goal before pixels.** Know who it's for, what they must do, and the feeling it should give before choosing any style.
2. **Ask in rounds, not walls.** 2–4 questions per round, each with a proposed default the user can just accept.
3. **Propose 2–3, never 16.** Pick from the catalog only the styles that fit the answers, and explain why each fits.
4. **Primitives first.** Every design is built from a grid, spacing scale, type scale, color roles and radius/elevation tokens, so it can be built, themed and extended.
5. **Priority order.** Accessibility and touch are never traded for looks (`references/rules-by-priority.md`).
6. **Show, don't describe.** Draw it on a canvas or a tryable `artifact`; prose descriptions of designs mislead.
7. **Say when it's a default.** Any value that came from this skill's defaults rather than the user, their code or research is labeled `default` so nobody mistakes it for a decision.

## Step 0: stack and saved system

1. **Detect the stack** from project files, never assume it: `package.json` (React, Next, Vue, Nuxt, Svelte, React Native, Tailwind, shadcn), `pubspec.yaml` (Flutter), `*.xcodeproj` / `Package.swift` (SwiftUI), `build.gradle` with Compose. No project yet → say "no stack yet" and design stack-neutral tokens.
2. **Load the saved design system:** `design-system/MASTER.md`, then `design-system/pages/<page>.md` for the page at hand. A page override wins over Master for that page only. If they exist, they **are** the profile: confirm in one line and skip the interview rounds they answer. Never overwrite Master without asking (`design-system`).

## Look first: the preference profile

Before asking anything, build what you can already know, then ask only about the gaps.

1. **Recall.** If memory or an earlier session saved the user's design preferences, start from them (confirm in one line, don't re-interview). When Claude's memory is available, save the confirmed profile there at the end.
2. **Codebase.** Search for existing tokens and systems: Tailwind/theme config, CSS variables, design-token JSON, component libraries (shadcn, MUI, Chakra…), fonts loaded, logo and brand assets, dark-mode setup.
3. **Claude Design.** Check for the user's existing Design System or Design artifacts (`list_artifacts` with the type the `guide` tool names) and reuse their tokens.
4. **Explorer, proactively.** Send `explorer` to research what fits this user: references they named, their product category and audience, and current work in the styles their profile leans toward. Ask for 3–5 sources with the primitives they share. If research returns nothing useful, say so; never invent sources.
5. **Write the profile** (≤ 10 lines, shown to the user):
   ```
   Stack: ... | Product/audience: ... | Device: ...
   Existing system: <MASTER.md, tokens/library, or none>
   Leaning: <feeling words, styles, density, light/dark> (source: master | code | memory | answer | inferred | default)
   Dials: variance <1–10>, motion <1–10>, density <1–10>
   References: <links from explorer>
   Unknown: <what still needs asking>
   ```
   Mark inferred and default items as such; the user corrects them in one reply.

The interview below then asks **only the Unknown lines**, with the profile's values as defaults.

## Where to draw

Use **Claude Design** by default: call the claude-artifacts `guide` tool with intent `design` and follow its answer (it names the Design type to create from; for a brand's tokens and components, use the Design System type). Claude Design is an artifact type inside Claude on every plan, so it needs no setup.

- **Figma:** only when the user asks for it. Never offer or ask about Figma. If they ask and it isn't connected, tell them to run `/mcp` and authorize figma, then load the Figma skills before any Figma tool call.
- **Code:** when the design is going straight into the product: design in the codebase's components and tokens, then screenshot it.
- **Studio mode:** when the user asks to design with an artifact or GUI, wants to tweak values themselves, or would rather try than answer: see the section below.

## Interview rounds

Skip any question the profile already answers. Stop as soon as you know enough. Defaults in brackets (the profile's values override them).

**Round 1: goal.** What is it (screen, site, app, component, brand)? Who uses it, and on what device [mobile first]? The one action that matters most? Any brand, logo, colors or existing design system?

**Round 2: feeling.** Pick 3 words for the feeling (e.g. calm, bold, playful, premium, technical, warm). Sites or apps you love the look of? Light, dark or both [both, light first]?

**Round 3: dials and primitives.** Three dials from 1 to 10, with a recommendation from the product type (`../scico-your-ui-my-ux/references/product-reasoning.md`):
- **variance** (1 calm and conventional ↔ 10 bold and unexpected) [4]
- **motion** (1 subtle ↔ 10 choreographed) [3 for apps, 6 for marketing]
- **density** (1 spacious ↔ 10 dashboard) [4; 7+ for data tools]

Then only the primitives that matter:
- grid: 8px [default] or 4px for density ≥ 7
- type: one family [default] or a display + text pairing
- color hierarchy: neutral base + one accent [default], or a brand-led palette
- corners: soft (8–12px) [default], sharp (0–4px) or round (16px+ / pills)

An `artifact` dials panel is the fastest way to settle these when the user is unsure.

**Round 4: direction.** Propose 2–3 directions from `references/styles.md`, each as: name, why it fits their answers, a mini token set (font, accent, radius, spacing feel), and a quick visual (canvas frame or `artifact` panel). The user picks or mixes.

When the direction is chosen, hand it to `design-system` to write `MASTER.md`.

## Studio mode

Instead of asking rounds 2–4 in chat, publish a studio page and ask there. Use it when the user asks for an artifact, GUI, studio or visual editor, wants to tweak values themselves, or would rather try than answer. For one or two quick decisions, a plain `artifact` options panel is enough.

- Ask round 1 (goal) in chat first: the studio needs to know which screen to preview.
- The page has a live preview (3 widths, light/dark, every state), direction tabs, an inspector with a control for every question in rounds 2–4, and a prompt box for changes the controls can't make.
- Each round: read the GUI state and the queued prompts back from the artifact, keep GUI edits as decisions, apply the prompts with the build rules below, republish, and report in at most 6 lines.
- Act only on prompts the user wrote; show anyone else's and wait for the user's yes.

Read `references/studio.md` before building the page: it has the layout, the saved-state paths, the loop and the edge cases.

## Build rules

Work in the order of `references/rules-by-priority.md`: a CRITICAL rule is never broken to satisfy a LOW one. Read `references/primitives.md` before building. Non-negotiables:
- spacing and sizes on the grid (multiples of 8, or 4 for fine detail)
- auto layout everywhere on the canvas (frames hug or fill; no absolute positioning except overlays)
- color through semantic roles (`bg`, `surface`, `text-primary`, `accent`…), never raw hex in components
- text contrast ≥ 4.5:1 (large text ≥ 3:1); UI component borders ≥ 3:1
- every interactive component has default, hover, focus-visible, pressed, disabled and loading states
- empty, loading, error and long-content states designed, not just the happy path

## Before delivery

Run `references/pre-delivery-checklist.md` on every screen you hand over. Report it as `passed`, or as the failing items with their fix. An unchecked item is reported as unchecked, never as passed.

## Discovering fresh styles

Discovery is proactive, not only on request. Besides the profile research above, send `explorer` again whenever the user's answers shift the direction (new feeling words, a new reference, a style outside the catalog). Propose from what came back, citing the sources, alongside the catalog in `references/styles.md`.

## Edge cases

| Situation | Do |
|---|---|
| User says "just make it look good" | Ask round 1 only, then propose Modern Clean plus one bolder option |
| User gives a reference site | Extract its primitives (grid, type, color roles, radius), don't copy its brand assets |
| Brand colors fail contrast | Keep the brand color for accents and surfaces; derive an accessible text shade and show both |
| Existing design system | Use it; propose only within its tokens, and flag the gaps |
| `MASTER.md` and the code disagree | Show both values; the user picks; `design-system` records the winner |
| Conflicting wishes ("minimal but lots of info") | Show both readings side by side and let them choose |
| Dark mode requested | Design it properly (see primitives), never an inverted light theme |
| RTL language in scope | Set the RTL level with `scico-your-ui-my-ux` before drawing; mirror the layout from the start |

## Done when

The user picked a direction, tokens are defined (grid, type, color roles, radius, elevation) and saved by `design-system`, key screens and states are drawn on the chosen canvas, and the pre-delivery checklist passes.
