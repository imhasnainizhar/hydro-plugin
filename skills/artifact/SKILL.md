---
name: artifact
description: Pre-build only. Before committing to code, build a page the user can see and try in Chrome or any browser: an options panel, prototype, design canvas or data preview. A scico-agent builds it. Use when the ask is visual or ambiguous and one decision is open.
---

# Artifact

Show, then build. A two-minute prototype saves a two-day misunderstanding.

## Pre-build only

An artifact exists to settle one open decision **before** the real code is written. It is never the deliverable, a progress report, a status page or a demo of finished work.

Use it when all of these hold:
- the open question is visual or about feel, and words would not settle it;
- the user has not already decided it;
- the answer changes what gets built.

Skip it, and say so in one line, when the ask is clear, the decision is already in `scico/decisions/` or the ledger, the work has no visual or tunable side (backend, config, refactor), or the build is already underway. After the user decides and the values are recorded, the artifact is done: do not update it to track the build, and do not ship it.

## A scico-agent builds it, always

Even when the user runs this skill on their own, **you do not build the artifact in the main chat.** Spawn a fresh `scico-agent` (`claude-sonnet-5-5`, high) with a brief: the one decision the artifact answers, the kind (table below), the values to expose, the content to use, where to publish, and what to return (the link plus the copied-values format). The main chat keeps the conversation and relays the link; the agent holds the HTML. In a Scico session Captain proposes it during the talk and, on the user's yes, sends the brief with the `prototype` scicobook task: it is throwaway, never production code. The agent never ships or pushes.

## Principles

1. **One decision per artifact.** Find the question the user is unsure about; build only enough to answer it.
2. **Tryable beats pretty.** Controls the user can move teach more than a polished static picture.
3. **Values flow back.** The artifact prints the chosen values so the real build uses exactly them.
4. **Throwaway by design.** Real code lives in the codebase, never in the artifact.

## Pick the kind

| Question | Artifact |
|---|---|
| Which look or direction? | **Claude Design** canvas: call the claude-artifacts `guide` tool with intent `design` and follow its answer |
| Which value feels right (spacing, color, radius, motion timing)? | **Options panel**: one live preview plus sliders, toggles and swatches |
| Which of 2–4 layouts? | **Side-by-side variants**, labeled A/B/C |
| How should the flow feel? | **Clickable prototype** with fake data |
| Is the data shape right? | **Data preview**: table or chart of the real structure |
| Does the animation feel right? | **Motion lab**: preview plus duration, easing, distance and stagger controls |
| What should the product feel like overall? | **Dials panel** (below) |
| The whole design, edited by the user over several rounds | **Design studio**: `scico-design` studio mode |

## Build rules

- **Opens in any browser.** One self-contained HTML file: inline CSS and JS, no build step, no dev server, no network needed to view it (no CDN scripts, no remote fonts or images; use system fonts and inline SVG or data URIs). Standard web features only, no browser-specific APIs; test the layout at 375 px and 1280 px wide. Works from `file://` and from a published link alike.
- **Readable on its own.** A visible title, the one question it answers, and a short "how to use" line at the top. Text contrast and sizes meet the same bar as the product (`scico-design`). Controls work by keyboard, and a `prefers-reduced-motion` setting is honored.
- **Selection survives a reload.** Keep the chosen values in `localStorage`, guarded so the page still works when storage is blocked.
- Real content lengths, not lorem ipsum.
- Controls show their current value and have a "copy values" button that outputs tokens (CSS variables or JSON).
- At most 4 variants side by side; more becomes noise.
- Mobile and desktop previews when layout is the question.
- Apply `scico-design` primitives so the options are realistic, not sketches.

## Standard dials panel

For setting the overall direction (with `scico-design` (flows) or `scico-motion` part 1; inside a `scico-design` studio the inspector already has these dials, so don't build a separate panel):

- One live preview of a representative screen (a card list with a header, a primary button and a modal).
- Four controls: **variance** 1–10 (calm ↔ bold), **motion** 1–10 (subtle ↔ choreographed), **density** 1–10 (spacious ↔ dashboard), **motion personality** (Playful, Premium, Corporate, Energetic).
- Moving a dial changes the preview's spacing, type contrast, radius, accent strength and motion tokens live; a "replay motion" button reruns the entrance.
- "Copy values" prints the block for `MASTER.md`:
  ```
  Dials: variance 4, motion 3, density 6
  Motion personality: Corporate
  ```

## Publish and notify

1. Publish it with the session's artifact tools. When none are available, save the HTML to a file and open it in the user's browser: with the `claude-in-chrome` tools when Chrome is connected (load the `claude-in-chrome` skill first), else the system opener (`xdg-open`, `open`, `start`) for the default browser, else give the absolute file path. Artifacts start private to the user.
2. Read it back before you hand it over: open it in the browser, check it renders at both widths, the controls move the preview and "copy values" prints the block, and the console shows no errors. Report what you saw, not what you built.
3. Give the link or path with one line on what to decide.
4. If the user asked for it and may have stepped away (long build, they said "tell me when ready"), send a PushNotification: `Artifact ready: <title>. Pick a direction`.
5. Collect the choice; ask the user to paste back the copied values if they tweaked them.
6. Build the real thing with exactly those values, and link the artifact in the decision log (`recipe-pls`).

## Edge cases

| Situation | Do |
|---|---|
| Options depend on each other (color × density) | Two controls on one preview, not a grid of every combination |
| User can't decide | Recommend one with a reason; offer to build it and revisit |
| Needs real data that's private | Use realistic synthetic data; never publish real user data |
| Artifact tools unavailable | Local HTML file opened in the browser, plus a screenshot |
| No browser can be opened (headless, remote) | Absolute file path plus a screenshot; never claim the user has seen it |
| Asked to keep updating it during the build | No. It is pre-build only; point to the real build and the recorded values |
| User wants to share it | Say it starts private; they choose who sees it |

## Done when

The user has made the decision the artifact was for, the chosen values are recorded for the real build, and the artifact is not touched again.
