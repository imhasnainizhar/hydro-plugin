#!/usr/bin/env sh
# PreCompact: write a mechanical snapshot (git facts only) to .hydro/snapshot.md, so a
# compaction that fires before Claude rewrites .hydro/state.md still leaves current facts.
# Never touches state.md: that file is Claude's curated checkpoint (decisions, next steps).
root="${CLAUDE_PROJECT_DIR:-$PWD}"
[ -d "$root/.hydro" ] || exit 0          # only in projects that use Hydro
cd "$root" || exit 0
trigger=$(cat 2>/dev/null | sed -n 's/.*"trigger" *: *"\([a-z]*\)".*/\1/p')
out=".hydro/snapshot.md"
tmp="$out.tmp.$$"
{
  printf '# Hydro snapshot (%s UTC, before %s compaction)\n' "$(date -u '+%Y-%m-%d %H:%M')" "${trigger:-a}"
  printf 'Mechanical facts only, written by the PreCompact hook. Decisions and next steps live in state.md.\n\n'
  if [ -f .hydro/state.md ]; then
    printf 'state.md last written: %s UTC\n' "$(date -u -r .hydro/state.md '+%Y-%m-%d %H:%M' 2>/dev/null || echo unknown)"
  else
    printf 'state.md: missing (no checkpoint was written)\n'
  fi
  if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    printf 'Branch: %s | HEAD: %s\n' "$(git branch --show-current 2>/dev/null || echo detached)" "$(git log -1 --format='%h %s' 2>/dev/null | cut -c1-80)"
    printf '\n## Uncommitted changes (git status --short, first 30)\n'
    git status --short 2>/dev/null | head -n 30
    printf '\n## Diff size\n'
    git diff HEAD --shortstat 2>/dev/null
    printf '\n## Last 5 commits\n'
    git log -5 --format='%h %s' 2>/dev/null | cut -c1-90
  else
    printf 'Not a git repository: no change list available.\n'
  fi
} > "$tmp" 2>/dev/null && mv "$tmp" "$out"
rm -f "$tmp"
exit 0
