---
type: regex
target: {source: file, path: src/discount.js}
pattern: "0\\.88"
match: not_contains
weight: 2
---
The wrong discount in production code was fixed.
