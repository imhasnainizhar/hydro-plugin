#!/usr/bin/env python3
"""Hydro arena enforcement.

  guard     PreToolUse hook: only Co-Chief writes Co-Chief's files, and Co-Chief writes nothing else
  seal      Co-Chief records hashes of its files in .hydro/arena.lock
  verify    any Co-Chief file changed since the last seal is reported
  coverage  every active BR/BH/NF rule has a tagged test; no tag points at a dead rule
  gate      final gate: seal intact, coverage complete, rule statuses settled, no blocking finding, suite green

Config lives in .hydro/arena.json, written by Co-Chief at PROVISION:
  {"rules": "docs/business-rules.md", "protected": ["tests/rules/**", "vitest.config.*"], "test_command": "npx vitest run"}
"""
from __future__ import annotations

import fnmatch
import glob
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys

CONFIG = ".hydro/arena.json"
LOCK = ".hydro/arena.lock"
NOTES = ".hydro/cochief-notes.md"
FINDINGS = ".hydro/findings.md"
ALWAYS_COCHIEF = (CONFIG, LOCK, NOTES)
WRITE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")

RULE_LINE = re.compile(r"^\s*(~~)?((?:BR|BH|NF)-\d+)(?!\d)(~~)?(.*)$")
TEST_TAG = re.compile(r"\b(?:rule|behavior|nfr)\s*:\s*((?:BR|BH|NF)-\d+)")
BLOCKING = {"critical", "bug", "blocker"}
SNAPSHOT_UPDATE = re.compile(
    r"--updateSnapshot|--update-snapshots?\b|UPDATE_SNAPSHOTS?=|INSTA_UPDATE=|insta\s+accept|"
    r"\b(?:jest|vitest)\b[^|;&]*\s-u\b"
)

DENY_CHIEF = (
    "Hydro arena: {path} belongs to Co-Chief (it is a rule test, fixture, helper or runner config). "
    "Chief's side never edits it. If the test is wrong, wake Co-Chief with MODE: DISPUTE and cite the rule ID."
)
DENY_COCHIEF = (
    "Hydro arena: Co-Chief writes only its own files (the 'protected' globs in .hydro/arena.json). "
    "{path} is production code or unlisted. If it is a test file, add its glob to 'protected' first; "
    "if production code must change, report it to Chief."
)


def is_cochief(event: dict) -> bool:
    return str(event.get("agent_type") or "").split(":")[-1] == "co-chief"


def load_config(root: str) -> dict | None:
    try:
        with open(os.path.join(root, CONFIG)) as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def rel(root: str, path: str) -> str | None:
    """Project-relative path after resolving symlinks and '..', or None when it lands outside the project."""
    real_root = os.path.realpath(root)
    full = os.path.realpath(os.path.join(root, path))
    r = os.path.relpath(full, real_root)
    return None if r == ".." or r.startswith(".." + os.sep) else r.replace(os.sep, "/")


def matches(path: str, patterns: list[str]) -> bool:
    for p in patterns:
        if fnmatch.fnmatch(path, p):
            return True
        if p.endswith("/**") and (path == p[:-3] or path.startswith(p[:-2])):
            return True
    return False


def owned_by_cochief(path: str, cfg: dict) -> bool:
    return path in ALWAYS_COCHIEF or matches(path, cfg.get("protected", []))


def shares_inode_with_protected(root: str, path: str, cfg: dict) -> bool:
    try:
        st = os.stat(os.path.join(root, path))
    except OSError:
        return False
    if st.st_nlink < 2:
        return False
    for p in protected_files(root, cfg):
        o = os.stat(os.path.join(root, p))
        if (o.st_ino, o.st_dev) == (st.st_ino, st.st_dev):
            return True
    return False


def check_write(path: str | None, cochief: bool, cfg: dict, root: str = ".") -> str | None:
    if path is None:
        return None
    owned = owned_by_cochief(path, cfg) or shares_inode_with_protected(root, path, cfg)
    if owned and not cochief:
        return DENY_CHIEF.format(path=path)
    if cochief and not owned and not path.startswith(".hydro/"):
        return DENY_COCHIEF.format(path=path)
    return None


def write_targets(command: str) -> list[str]:
    """Paths a shell command writes, as far as can be told from its words."""
    targets: list[str] = []
    for segment in re.split(r"\|\||&&|[;|\n]", command):
        for m in re.finditer(r"\d?>>?\s*([^\s;&|]+)", segment):
            targets.append(m.group(1))
        try:
            words = shlex.split(segment)
        except ValueError:
            words = segment.split()
        if not words:
            continue
        while words and re.match(r"^[A-Z_]+=", words[0]):
            words = words[1:]
        if not words:
            continue
        cmd, args = os.path.basename(words[0]), [w for w in words[1:] if not w.startswith("-")]
        if cmd in ("sed", "perl") and any(w.startswith("-i") or w.startswith("-pi") for w in words[1:]):
            targets += args[1:]
        elif cmd in ("tee", "rm", "truncate", "touch", "unlink", "shred", "chmod"):
            targets += args
        elif cmd in ("mv", "cp", "install", "ln", "rsync") and args:
            flags = [w for w in words[1:] if w.startswith("-")]
            target_dir = next((words[i + 1] for i, w in enumerate(words[:-1]) if w in ("-t", "--target-directory")), None)
            sources = [a for a in args if a != target_dir] if target_dir else args[:-1]
            targets.append(target_dir or args[-1])
            if cmd == "mv":
                targets += sources
            linking = cmd == "ln" or any(f in ("-l", "--link") or (f.startswith("-") and not f.startswith("--") and "l" in f) for f in flags)
            if linking:  # a link (hard or symbolic) to a protected file is a write handle on it
                link_dir = target_dir or (args[-1] if len(sources) > 1 else os.path.dirname(args[-1]))
                for src in sources:
                    targets += [src, os.path.join(link_dir, src)]
        elif cmd == "git" and args and args[0] in ("checkout", "restore", "rm", "mv", "stash", "reset", "apply"):
            targets += args[1:]
        elif cmd == "patch":
            targets += args
    return [t for t in targets if t and not t.startswith("&")]


READ_ONLY = {"cat", "head", "tail", "less", "grep", "rg", "jq", "wc", "ls", "stat", "sha256sum", "diff"}
READ_ONLY_GIT = {"diff", "log", "show", "status", "blame"}
SEGMENT = re.compile(r"\|\||&&|[;|\n`]|\$\(|\)")


def touches_lock(command: str) -> bool:
    """Any non-read mention of the lock file: every segment naming it must be a plain read."""
    if "arena.lock" not in command:
        return False
    if "<<" in command:
        return True
    for segment in SEGMENT.split(command):
        if "arena.lock" not in segment:
            continue
        words = segment.split()
        if re.search(r"\d?>", segment) or not words:
            return True
        cmd = os.path.basename(words[0])
        if cmd == "git" and len(words) > 1 and words[1] in READ_ONLY_GIT:
            continue
        if cmd not in READ_ONLY:
            return True
    return False


def guard(event: dict, root: str) -> str | None:
    cfg = load_config(root)
    cochief = is_cochief(event)
    tool = event.get("tool_name", "")
    data = event.get("tool_input") or {}
    if cfg is None:
        return None
    if tool in WRITE_TOOLS:
        path = data.get("file_path") or data.get("notebook_path")
        return check_write(rel(root, path) if path else None, cochief, cfg, root)
    if tool != "Bash":
        return None
    command = data.get("command", "")
    if not cochief:
        if re.search(r"hydro", command, re.I) and re.search(r"seal", command, re.I) or touches_lock(command):
            return "Hydro arena: only Co-Chief seals its tests. Chief runs `verify`, `coverage` or `gate`."
        if SNAPSHOT_UPDATE.search(command):
            return "Hydro arena: updating snapshots rewrites Co-Chief's expectations. Ask Co-Chief (MODE: DISPUTE)."
    cwd = event.get("cwd") or root
    for target in write_targets(command):
        reason = check_write(rel(root, os.path.join(cwd, target)), cochief, cfg, root)
        if reason:
            return reason
    return None


def protected_files(root: str, cfg: dict) -> list[str]:
    found = set()
    for pattern in cfg.get("protected", []):
        for path in glob.glob(os.path.join(root, pattern), recursive=True):
            if os.path.isfile(path):
                found.add(rel(root, path))
    return sorted(found)


def digest(root: str, path: str) -> str:
    with open(os.path.join(root, path), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def require_config(root: str) -> dict:
    cfg = load_config(root)
    if cfg is None:
        raise SystemExit(f"Hydro arena: {CONFIG} not found. Co-Chief writes it at MODE: PROVISION.")
    return cfg


def seal(root: str) -> int:
    cfg = require_config(root)
    hashes = {p: digest(root, p) for p in protected_files(root, cfg)}
    with open(os.path.join(root, LOCK), "w") as f:
        json.dump(hashes, f, indent=1, sort_keys=True)
    return len(hashes)


def verify(root: str) -> list[str]:
    cfg = require_config(root)
    try:
        with open(os.path.join(root, LOCK)) as f:
            sealed = json.load(f)
    except FileNotFoundError:
        return [f"{LOCK} missing: Co-Chief has not sealed its tests"]
    current = {p: digest(root, p) for p in protected_files(root, cfg)}
    problems = [f"changed since seal: {p}" for p in sealed if p in current and current[p] != sealed[p]]
    problems += [f"removed since seal: {p}" for p in sealed if p not in current]
    problems += [f"added since seal: {p}" for p in current if p not in sealed]
    return problems


def parse_rules(root: str, cfg: dict) -> dict[str, str]:
    """rule id -> status: ACTIVE, ASSUMED, OBSERVED, NEEDS-REVIEW, DEFERRED or DEPRECATED."""
    rules: dict[str, str] = {}
    with open(os.path.join(root, cfg.get("rules", "docs/business-rules.md"))) as f:
        for line in f:
            m = RULE_LINE.match(line)
            if not m:
                continue
            rule_id, rest = m.group(2), m.group(4)
            if m.group(1) and m.group(3):
                status = "DEPRECATED"
            else:
                status = next((s for s in ("NEEDS-REVIEW", "OBSERVED", "ASSUMED", "DEFERRED") if s in rest), "ACTIVE")
            rules[rule_id] = status
    return rules


def coverage(root: str) -> dict:
    cfg = require_config(root)
    rules = parse_rules(root, cfg)
    tagged: set[str] = set()
    for path in protected_files(root, cfg):
        with open(os.path.join(root, path), errors="replace") as f:
            tagged.update(TEST_TAG.findall(f.read()))
    needs_test = [r for r, s in rules.items() if s not in ("DEFERRED", "DEPRECATED")]
    return {
        "rules": rules,
        "missing": sorted(r for r in needs_test if r not in tagged),
        "orphans": sorted(t for t in tagged if rules.get(t, "DEPRECATED") == "DEPRECATED"),
        "assumed": sorted(r for r, s in rules.items() if s == "ASSUMED"),
        "unsettled": sorted(r for r, s in rules.items() if s in ("OBSERVED", "NEEDS-REVIEW")),
    }


def blocking_findings(root: str) -> list[str]:
    try:
        with open(os.path.join(root, FINDINGS)) as f:
            lines = f.readlines()
    except FileNotFoundError:
        return []
    blocking = []
    for line in lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or cells[0] in ("id", "") or set(cells[0]) <= set("-: "):
            continue
        if cells[2].lower() in BLOCKING and cells[5].lower() in ("open", "accepted"):
            blocking.append(f"open {cells[2]} finding {cells[0]} at {cells[3]}")
    return blocking


def gate(root: str, run_tests: bool = True) -> list[str]:
    cfg = require_config(root)
    failures = verify(root)
    report = coverage(root)
    failures += [f"MISSING test for {r}" for r in report["missing"]]
    failures += [f"test tagged with dead rule {r}" for r in report["orphans"]]
    failures += [f"{r} is {report['rules'][r]}: the user must confirm, rewrite or defer it" for r in report["unsettled"]]
    failures += blocking_findings(root)
    if run_tests:
        command = cfg.get("test_command")
        if not command:
            failures.append("no test_command in .hydro/arena.json")
        else:
            result = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True)
            if result.returncode != 0:
                tail = (result.stdout + result.stderr).strip().splitlines()[-15:]
                failures.append(f"test suite failed (exit {result.returncode}):\n    " + "\n    ".join(tail))
    return failures


def project_root(event: dict | None = None) -> str:
    return os.environ.get("CLAUDE_PROJECT_DIR") or (event or {}).get("cwd") or os.getcwd()


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else ""
    if command == "guard":
        try:
            event = json.load(sys.stdin)
            reason = guard(event, project_root(event))
        except Exception as e:  # a broken guard must not brick the session; seal/verify is the backstop
            print(f"Hydro arena guard error (not blocking): {e}", file=sys.stderr)
            return 1
        if reason:
            print(reason, file=sys.stderr)
            return 2
        return 0
    root = project_root()
    if command == "seal":
        print(f"sealed {seal(root)} Co-Chief files in {LOCK}")
        return 0
    if command == "verify":
        problems = verify(root)
        print("\n".join(problems) or "arena intact")
        return 1 if problems else 0
    if command == "coverage":
        r = coverage(root)
        print(f"rules: {len(r['rules'])} | missing: {', '.join(r['missing']) or '-'} | "
              f"orphan tags: {', '.join(r['orphans']) or '-'} | ASSUMED (confirm): {', '.join(r['assumed']) or '-'} | "
              f"unsettled: {', '.join(r['unsettled']) or '-'}")
        return 1 if r["missing"] or r["orphans"] else 0
    if command == "gate":
        failures = gate(root, run_tests="--no-tests" not in argv)
        assumed = coverage(root)["assumed"]
        print("\n".join(f"RED  {f}" for f in failures) or "GATE GREEN")
        if assumed:
            print(f"⚑ ASSUMED rules for the user to confirm: {', '.join(assumed)}")
        return 1 if failures else 0
    print(__doc__)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv))
