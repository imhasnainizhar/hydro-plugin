# Plan: upgrade Hydro's design and motion skills

Sources (both MIT licensed):
- **UI/UX Pro Max** — nextlevelbuilder/ui-ux-pro-max-skill
- **Motion Skills** — iart-ai/motion-skills

Status: **done** (2026-12-13). Both open questions settled on the recommended answers: no CSV database, no video skill.

## What each source does well

### UI/UX Pro Max
| Idea | Where it lives there | Worth taking? |
|---|---|---|
| 10 rule categories ranked by priority (Accessibility and Touch are CRITICAL; Charts are LOW), each with must-haves and anti-patterns | `ui-ux-pro-max/SKILL.md`, `references/quick-reference.md` | **Yes.** This gives our `design` skill an order of work. |
| Product-type reasoning: product type → layout pattern, style, color mood, type mood, effects, anti-patterns | `data/ui-reasoning.csv` (~190 rows) | **Yes, condensed** to about 20 common product types. |
| Detect the stack from project files and never assume one | Step 1 | **Yes.** |
| Saved design system: `design-system/<project>/MASTER.md` plus page overrides that win over Master; never overwrite Master without asking | Step 2b | **Yes.** This fits `recall` and `arena-of-legends` (one source of truth). |
| Three-layer tokens: primitive → semantic → component; export as CSS vars or W3C DTCG JSON | `design-system` skill | **Yes.** |
| Design dials from 1 to 10: variance (calm ↔ bold), motion (subtle ↔ choreographed), density (spacious ↔ dashboard) | Step 2c | **Yes.** These also make a good `artifact` panel. |
| Never fake search results; say when guidance comes from defaults | "If a search returns 0 results" | **Yes.** This matches our honesty rules. |
| RTL levels (full, partial, caveats) for styles and products | Query contract | **Yes, short.** |
| Pre-delivery checklist (icons, touch feedback, light/dark contrast, safe areas, accessibility) | `references/pro-rules.md` | **Yes.** |
| Searchable CSV database plus a Python search script (styles, palettes, fonts, icons, 23 stacks) | `data/`, `scripts/search.py` | **Your call** (question 1). |
| Logo, CIP, banner, slide and brand generation with AI image APIs | `design`, `brand`, `banner-design`, `slides` | **No.** Off-mission, and it needs API keys. |

### Motion Skills
| Idea | Where it lives there | Worth taking? |
|---|---|---|
| Three pillars to settle before any number: emotional intent, visual narrative, motion craft | `animation-principles` | **Yes.** |
| Three motion layers: primary, secondary, ambient (also called hero, support, texture) | `animation-principles`, `motion-art-direction` | **Yes.** |
| Exact named curves: enter `(0.16,1,0.3,1)`, exit `(0.7,0,0.84,0)`, move `(0.65,0,0.35,1)`, pop `(0.34,1.56,0.64,1)` | `animation-principles` | **Yes.** This replaces our vague "ease-out". |
| Duration scales with distance and size; four duration bands up to cinematic | `animation-principles` | **Yes.** |
| Stagger 40–80ms for lists and 20–40ms for grids, with the whole group capped at about 600–800ms | `animation-principles` | **Yes.** This fixes our current rule (20–40ms for everything). |
| The 1/3 rule: no element travels more than 1/3 of the screen in one move, and at most 1/3 of elements move at once | `animation-principles` | **Yes.** |
| Anticipation (60–120ms), follow-through, arcs | `animation-principles` | **Yes.** |
| Diagnosis table: stiff, floaty, cheap or mechanical → cause → fix | `animation-principles` | **Yes.** |
| Motion language spec: one easing family, one base timing unit, one transition family, stagger rhythm, intensity budget, hold discipline | `motion-art-direction` | **Yes.** This becomes a new skill. |
| Tone matrix (calm/kinetic × soft/sharp) and four personalities (Playful, Premium, Corporate, Energetic) with numbers | `motion-art-direction` | **Yes.** |
| Restraint rules ("one wow moment per piece") and a consistency check before sign-off | `motion-art-direction` | **Yes.** |
| Twelve animation principles with numeric examples | `references/twelve-principles.md` | **Yes**, as a reference file. |
| Video production: Remotion, explainers, chart races, lower thirds, canvas films rendered to MP4 | 7 other skills plus the `iart-local` package | **Your call** (question 2). These are video skills, not UI. |

## Planned changes

### Design
1. **`design`: rewrite**
   - Order the work by the 10-category priority table, with must-haves and anti-patterns for each.
   - Step 0: detect the stack from project files. Never assume one.
   - Load the saved `MASTER.md` and any page override first, if they exist.
   - Before delivery, run the pre-delivery checklist.
   - New files: `references/rules-by-priority.md` and `references/pre-delivery-checklist.md`.
2. **`design-system`: new skill**
   - Three-layer tokens (primitive → semantic → component), with motion tokens (durations, easings) included.
   - The `MASTER.md` and page-override pattern, with a rule never to overwrite Master without asking.
   - Export to CSS vars or DTCG JSON.
   - A component spec template that covers anatomy, variants, states and tokens used.
3. **`hydro-your-ui-my-ux`: extend**
   - Add product-type reasoning (`references/product-reasoning.md`, about 20 types).
   - Add the three design dials, RTL levels, and a "say when it's a default" rule.
   - Its output becomes the project's `MASTER.md`.
4. **`design-to-code`: extend**
   - Token-compliance pass: no raw hex values or magic px in components.
   - Per-stack notes in `references/stacks.md` (React/Next, Vue/Nuxt, Svelte, SwiftUI, Compose, Flutter, React Native, Tailwind/shadcn).
5. **`artifact`: extend**
   - Add a standard dials panel (variance, motion, density, motion personality) that prints the chosen values back for `MASTER.md`.

### Motion
6. **`motion`: rewrite**
   - The three pillars and three layers.
   - Named cubic-bezier curves and four duration bands, with distance scaling.
   - Fixed stagger rules and caps, the 1/3 rule, anticipation and follow-through, arcs.
   - Spring vs duration-based motion, and the diagnosis table.
   - Keep our existing performance and reduced-motion sections.
   - New files: `references/easing-curves.md` and `references/twelve-principles.md`.
7. **`motion-direction`: new skill**
   - The motion language spec, tone matrix, four personalities, hero/support/texture ranking, restraint rules and consistency check.
   - Default personality: Corporate for product UI, Playful for illustration and lifestyle.
   - The spec is saved into `MASTER.md` next to the design tokens.
8. **`hydro-your-ui-my-ux`**: in step 4 ("Visual and motion"), run `motion-direction` first, then `motion`.

### Wiring
9. **Routing in the `hydro` skill**: add `design-system` and `motion-direction` to the UI row of the skill-protocols table.
10. **README**: update the skill count and the UI/UX group, and add an attribution line for the two MIT sources.

## How it will be written
- All text is written in our own words. Numbers and named curves are facts and can be reused as they are.
- If any files are copied over (question 1), they keep their MIT license notice in a `THIRD_PARTY_NOTICES.md`.

## Verification
- `claude plugin validate .` passes.
- Headless trigger checks with `claude --plugin-dir . -p "<prompt>"`:
  - "design a SaaS pricing page" loads `design` (and `design-system` when nothing is saved yet).
  - "this animation feels floaty" loads `motion`.
  - "define the motion style for our app" loads `motion-direction`.
- No conflicting numbers left between `design`, `motion` and `motion-direction`.

## Open questions
1. **Searchable database.** Should we copy UI/UX Pro Max's CSV data and Python search script (thousands of rows: palettes, fonts, styles, 23 stacks)? Recommended: **no**. Rewriting it as condensed reference tables keeps the plugin small, avoids a Python dependency, and loads only what is needed. Their full database is still available by installing their plugin next to ours.
2. **Video skills.** Should we add a `hydro-motion-video` skill (Remotion and canvas to MP4)? Recommended: **not now**. It's a different job from UI motion and needs Node, ffmpeg and Chrome. If you make videos, install iart's plugin alongside ours.
