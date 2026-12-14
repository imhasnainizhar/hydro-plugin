#!/usr/bin/env sh
# SessionStart: print the tiered skill index so important skills come first.
index="${CLAUDE_PLUGIN_ROOT:-$(dirname "$0")/..}/skills/INDEX.md"
[ -f "$index" ] || exit 0
cat >/dev/null 2>&1
printf 'Scico skill priority (the skill list above is alphabetical; this is the order of importance):\n\n'
cat "$index"
