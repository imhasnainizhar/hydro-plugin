#!/usr/bin/env sh
# SessionStart(startup|resume|compact): put the saved Scico state back into context.
root="${CLAUDE_PROJECT_DIR:-$PWD}"
state="$root/.scico/state.md"
snapshot="$root/.scico/snapshot.md"
source_event=$(cat 2>/dev/null | sed -n 's/.*"source" *: *"\([a-z]*\)".*/\1/p')

# The PreCompact snapshot is shown when it is newer than the checkpoint, or there is no checkpoint.
if [ -f "$snapshot" ] && { [ ! -f "$state" ] || [ "$snapshot" -nt "$state" ]; }; then
  show_snapshot=1
fi
if [ ! -f "$state" ]; then
  [ -n "$show_snapshot" ] || exit 0
  printf 'Scico: no .scico/state.md checkpoint exists, only the mechanical snapshot below. Rebuild the goal and next steps from it, git log and scico/design-decisions.md, then write .scico/state.md.\n\n'
  head -n 50 "$snapshot"
  exit 0
fi
printf 'Scico state restored (%s, from .scico/state.md). Continue from it; recall details from the files it points to.\n' "${source_event:-session start}"
if [ "$source_event" != "compact" ]; then
  printf 'This is a new or resumed session: agent IDs in the state are stale and never reused. Spawn every agent fresh; .scico/arbiter-notes.md carries the Arbiter'"'"'s memory.\n'
fi

# Staleness: files changed after the last checkpoint mean the state may be behind the work
# (for example, auto-compaction fired mid-task before state.md was rewritten).
changed=$(cd "$root" && find . \( -name .git -o -name .scico -o -name node_modules -o -name target -o -name dist -o -name build -o -name .next \) -prune \
  -o -type f -newer "$state" -print 2>/dev/null | head -n 6)
if [ -n "$changed" ]; then
  printf '\nWARNING: .scico/state.md is older than these files, so it may be stale:\n'
  printf '%s\n' "$changed" | head -n 5 | sed 's|^\./|  |'
  [ "$(printf '%s\n' "$changed" | wc -l)" -gt 5 ] && printf '  ...and more\n'
  printf 'Before continuing, check git status and rerun the tests, then rewrite .scico/state.md to match.\n'
fi

printf '\n'
head -n 80 "$state"
if [ -n "$show_snapshot" ]; then
  printf '\n---\nNewer mechanical snapshot (from .scico/snapshot.md, written just before compaction). Where it disagrees with the state above, it is the more recent fact:\n\n'
  head -n 50 "$snapshot"
fi
