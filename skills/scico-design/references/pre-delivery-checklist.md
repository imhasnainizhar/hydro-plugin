# Pre-delivery checklist

Run it on every screen before you hand it over. Each item is `pass`, `fail → fix` or `unchecked (why)`. Never mark an item pass without looking.

## Accessibility and touch
- [ ] Text contrast ≥ 4.5:1 (large ≥ 3:1) in light **and** dark themes
- [ ] Icons, borders of inputs and focus rings ≥ 3:1
- [ ] Every interactive element has a visible focus state and a name (label, `aria-label` or visible text)
- [ ] Tab order follows the visual order; no keyboard traps
- [ ] Touch targets ≥ 44×44px with ≥ 8px spacing
- [ ] Nothing important is hover-only
- [ ] Works at 200% zoom and at 320px wide
- [ ] Reduced motion: movement replaced by fades or instant changes

## States
- [ ] Empty (with a next action), loading, error, success, offline where relevant
- [ ] Long content: longest name, many items, huge numbers, 30% longer translations
- [ ] Every interactive component: default, hover, focus-visible, pressed, disabled, loading

## Visual consistency
- [ ] Spacing on the grid; no off-scale values
- [ ] Colors only through semantic tokens; no raw hex in components
- [ ] One icon set, one stroke width, optically aligned to text
- [ ] Radius and elevation from their scales; nested radius = outer − padding
- [ ] Type from the scale; tabular figures in tables and prices

## Platform
- [ ] Safe areas respected on notched phones (top, bottom home indicator)
- [ ] Dark surfaces raised by lightness, not shadow
- [ ] RTL: layout mirrored at the agreed RTL level, icons with direction flipped
- [ ] Images have alt text and reserved aspect ratios

## Matches the system
- [ ] Every token used exists in `scico/design-system/MASTER.md` (or the page override)
- [ ] Any new token is named by role and added to the system, not hard-coded
