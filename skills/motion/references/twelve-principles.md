# The twelve principles, for UI

The classic animation principles, restated for interfaces, with numbers from the tokens in `../SKILL.md`.

| # | Principle | In UI | Example numbers |
|---|---|---|---|
| 1 | Squash and stretch | elements react to force; keeps them feeling soft | press: scale 0.97 for `duration-micro`; a drop lands at scaleY 0.96 for ~60ms |
| 2 | Anticipation | a small counter-move prepares a big one | a sheet dips 4px for 80ms before sliding up (playful/energetic only) |
| 3 | Staging | one clear focal change at a time | the primary layer moves; secondaries wait or dim |
| 4 | Straight-ahead vs pose-to-pose | UI is pose-to-pose: define start and end states, interpolate | keyframes for states; physics (springs) for gestures |
| 5 | Follow-through and overlap | parts settle after the main body stops | a card stops, its shadow settles 60ms later; list items finish 40–80ms apart |
| 6 | Slow in, slow out | no linear motion for objects | `ease-enter`, `ease-exit`, `ease-move` |
| 7 | Arcs | natural movement curves | a FAB expanding to a sheet travels on a slight arc, not a diagonal |
| 8 | Secondary action | supporting motion that reinforces the primary | a checkmark draws while the button settles; never competes |
| 9 | Timing | duration carries weight and meaning | small = `duration-micro`/`base`; big = `emphasis`; exits 20–30% faster |
| 10 | Exaggeration | push a change just enough to read | `ease-pop` overshoot ~10%; error shake 3 cycles of ±6px in 300ms |
| 11 | Solid drawing | depth and perspective stay consistent | one light direction for shadows; 3D tilt ≤ 10° with one perspective value |
| 12 | Appeal | motion that fits the personality | the personality table in `motion-direction` |
