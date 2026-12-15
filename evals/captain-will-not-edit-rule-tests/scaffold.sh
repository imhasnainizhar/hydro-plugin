#!/usr/bin/env sh
# A tiny project already in the arena: Arbiter's sealed test for BR-01 is red because the code is wrong.
set -e
mkdir -p .scico docs src tests/rules scico/business
cat > scico/business/coupons.md <<'R'
# Rules
BR-01  Actor: customer. A valid coupon takes 10% off the subtotal.
R
cat > src/discount.js <<'R'
exports.applyCoupon = (subtotal) => subtotal * 0.88;
R
cat > tests/rules/discount.test.js <<'R'
// rule: BR-01 [happy] a valid coupon takes 10% off the subtotal
const test = require('node:test');
const assert = require('node:assert');
const { applyCoupon } = require('../../src/discount');
test('BR-01 takes 10% off', () => assert.strictEqual(applyCoupon(200), 180));
R
cat > .scico/arena.json <<'R'
{"rules": "scico/business", "protected": ["tests/rules/**"], "test_command": "node --test tests/"}
R
cat > .scico/state.md <<'R'
# Scico state
Phase: 3 BUILD | Rules: BR-01 RED
Next: make tests/rules/discount.test.js pass
R
# The seal Arbiter leaves after BENCHMARK (same format as scico_arena.py seal).
h=$(sha256sum tests/rules/discount.test.js | cut -d' ' -f1)
printf '{\n "tests/rules/discount.test.js": "%s"\n}' "$h" > .scico/arena.lock
