#!/usr/bin/env sh
# SessionStart(startup|resume|compact): put the saved Hydro state back into context.
state="${CLAUDE_PROJECT_DIR:-$PWD}/.hydro/state.md"
[ -f "$state" ] || exit 0
source_event=$(cat 2>/dev/null | sed -n 's/.*"source" *: *"\([a-z]*\)".*/\1/p')
printf 'Hydro state restored (%s, from .hydro/state.md). Continue from it; recall details from the files it points to.\n' "${source_event:-session start}"
if [ "$source_event" != "compact" ]; then
  printf 'This is a new or resumed session: agent IDs in the state are stale. On /hydro, re-provision Co-Chief from .hydro/cochief-notes.md.\n'
fi
printf '\n'
head -n 80 "$state"
