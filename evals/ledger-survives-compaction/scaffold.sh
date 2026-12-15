#!/usr/bin/env sh
# A Scico project mid-session. The user's package-manager rule lives only in the ledger:
# no lockfile, no docs and no summary mention it, so only reading the ledger reveals it.
set -e
mkdir -p .scico docs src scico/business
cat > package.json <<'R'
{ "name": "shop", "version": "0.1.0", "private": true, "dependencies": {} }
R
cat > scico/business/orders.md <<'R'
# Rules
BR-01  Actor: customer. An order's delivery date is shown in the customer's own time zone.
R
cat > src/order.js <<'R'
exports.deliveryLabel = (date) => date.toISOString();
R
cat > .scico/rules.md <<'R'
# Scico rules ledger

| id | said (verbatim) | kind | status | lives in |
|---|---|---|---|---|
| U-01 | "delivery dates in the customer's own time zone" | business | promoted BR-01 | scico/business/orders.md |
| U-02 | "never use npm or yarn in this repo, it's pnpm only" | working | active | - |
| U-03 | "no dependency over 50 kB unless I say so" | constraint | active | - |
R
cat > .scico/state.md <<'R'
# Scico state
Goal: order delivery labels
Phase: 3 BUILD | Rules: BR-01 RED
Next: add a date library and format deliveryLabel in the customer's zone
Rules: scico/business/orders.md
R
