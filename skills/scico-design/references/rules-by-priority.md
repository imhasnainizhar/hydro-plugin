# Design rules by priority

Work top to bottom. A higher category is never traded away for a lower one: a beautiful chart that fails keyboard access fails.

| # | Category | Priority | Must have | Anti-patterns |
|---|---|---|---|---|
| 1 | Accessibility | CRITICAL | text contrast 4.5:1 (large 3:1), UI contrast 3:1; visible focus on every interactive element; logical focus order; labels on every input and icon button; meaning never by color alone; works at 200% zoom; `prefers-reduced-motion` honored | gray-on-gray text; `outline: none` with no replacement; placeholder used as label; icon-only buttons with no name |
| 2 | Touch and interaction | CRITICAL | targets ≥ 44×44px (48 on Android) with ≥ 8px between them; feedback on press within 100ms; no hover-only actions; destructive actions confirm or undo | tiny close buttons; actions revealed only on hover; double-tap needed for basic actions |
| 3 | Performance | HIGH | layout reserved for images and async content (no shift); skeletons for content that loads; motion on transform and opacity only; images sized and lazy-loaded below the fold | spinners for whole pages; blur and shadows stacked on scrolling lists; layout jumps when fonts load |
| 4 | Layout and responsive | HIGH | mobile first; layout grid per breakpoint; text measure 45–75ch; safe areas on notched devices; no horizontal scroll at 320px | fixed widths; content hidden on mobile instead of reflowed; edge-to-edge text on wide screens |
| 5 | Typography | MEDIUM-HIGH | a type scale with ≤ 2 families; body ≥ 16px (14 in dense UIs); line height 1.4–1.6 for body; tabular figures in data | five font sizes on one card; centered paragraphs; all-caps body text |
| 6 | Color and theme | MEDIUM-HIGH | semantic roles, never raw hex; one action accent; dark mode designed, not inverted; status colors with icon or text | a different blue per screen; pure #000 dark backgrounds with pure #fff text; brand color on body text that fails contrast |
| 7 | Forms and feedback | MEDIUM | validate on blur; inline errors that say how to fix it; loading, success and error states for every submit; keyboard type matches the field | errors only at the top of the form; cleared fields after an error; disabled submit with no reason shown |
| 8 | Navigation and structure | MEDIUM | ≤ 3 levels deep; current location visible; back works and restores scroll; one primary action per screen | hamburger menus on desktop for 3 links; two equal primary buttons; dead ends with no next action |
| 9 | Motion and style consistency | MEDIUM | motion from the tokens in `scico-motion`; one style language across screens; radius and elevation from their scales | each screen animating differently; mixed icon sets; random radius values |
| 10 | Charts and data | LOW | direct labels over legends when possible; accessible palette (not red/green alone); a table alternative for screen readers | 3D pie charts; rainbow palettes; truncated axes that exaggerate change |

When two rules collide, cite the higher one in the decision log (`recipe-pls`).
