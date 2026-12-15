#!/usr/bin/env python3
"""Scico arena enforcement.

  guard     PreToolUse hook: only Arbiter writes Arbiter's files, and Arbiter writes nothing else;
            no Scico subagent ever prompts the user
  seal      Arbiter records hashes of its files in .scico/arena.lock
  verify    any Arbiter file changed since the last seal is reported
  coverage  every active BR/BH/NF rule has a test that names the bug it catches (`catches: <the bug>`) or a
            `verify:` check with its reason; a tag that names no bug fails; no tag points at a dead rule.
            There is no minimum or maximum number of tests: a test exists because a bug could happen
  watch     PostToolUse hook: Arbiter's changes are sealed automatically; any other change to its files is reverted
  test      run only the test files tagged with the given rule IDs (test BR-01 BH-02 ...)
  diff      write the shared review diff to .scico/review.diff (base: argument, upstream, or the default branch);
            with a commit as the argument, only what changed since that commit (a re-review after fixes)
  phase     print the marker in .scico/phase: RED while tests are expected to fail, GREEN once the last run passed
  gate      the full-suite step: seal intact, coverage complete, a test_command that keeps the runner's cache, rule statuses settled, no blocking finding, docs layers clean,
            full suite green

Config lives in .scico/arena.json, written by Arbiter when it first writes tests:
  Rules are always read from scico/business/ (every area file but index.md).
  {"protected": ["tests/rules/**", "vitest.config.*"], "test_command": "npx vitest run",
   "affected_command": "npx vitest run {files}"}      # optional; the default is test_command followed by the files.
  {file} or {stem} instead of {files} runs the command once per file, e.g. Rust: "cargo test --test {stem}"
"""
from __future__ import annotations

import fnmatch
import glob
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

CONFIG = ".scico/arena.json"
LOCK = ".scico/arena.lock"
NOTES = ".scico/arbiter-notes.md"
FINDINGS = ".scico/findings.md"
PHASE = ".scico/phase"
REVIEW_DIFF = ".scico/review.diff"
REVIEW_FILES = ".scico/review.files"
LARGE_DIFF = 1500
RULE_ID = re.compile(r"(?:BR|BH|NF)-\d+")
ALWAYS_ARBITER = (CONFIG, LOCK, NOTES)
WRITE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")

RULE_LINE = re.compile(r"^\s*(~~)?((?:BR|BH|NF)-\d+)(?!\d)(~~)?(.*)$")
TAG = re.compile(r"\b(?:rule|behavior|nfr)\s*:\s*((?:BR|BH|NF)-\d+)(?!\d)")
CATCHES = re.compile(r"\bcatches\s*:\s*(\S.*)")
VERIFY = re.compile(r"\bverify\s*:\s*(\S.*)")
BUG = re.compile(r"\bbug\s*:\s*([\w.-]+)")
MIN_CATCH_WORDS = 3
CACHE_BUSTERS = re.compile(r"(?<![\w-])--(?:force|no-cache|no-cached|runInBand|forceExit)\b|\bNX_SKIP_NX_CACHE\b|\bTURBO_FORCE\b")
BLOCKING = {"critical", "bug", "blocker"}
SNAPSHOT_UPDATE = re.compile(
    r"--updateSnapshot|--update-snapshots?\b|UPDATE_SNAPSHOTS?=|INSTA_UPDATE=|insta\s+accept|"
    r"\b(?:jest|vitest)\b[^|;&]*\s-u\b"
)

DENY_CAPTAIN = (
    "Scico arena: {path} belongs to Arbiter (it is a rule test, fixture, helper or runner config). "
    "Captain's side never edits it. If the test is wrong, send Arbiter a test-change request (judge test change) citing the rule ID."
)
SCICO_SUBAGENTS = ("scico-agent", "arbiter", "scico-reviewer", "scico-quality-reviewer", "gray-hunter",
                   "consensus-reviewer", "explorer")
DENY_ASK = (
    "Scico: subagents never prompt the user. The user talks at the start and gets the result at the end. "
    "Put the question under Open in your report and Captain decides. Scico-agents with a wrong Arbiter test file "
    "TEST-CHANGE: <test> | <rule> | <reason> | <evidence> instead."
)
DENY_ARBITER = (
    "Scico arena: Arbiter writes only its own files (the 'protected' globs in .scico/arena.json). "
    "{path} is production code or unlisted. If it is a test file, add its glob to 'protected' first; "
    "if production code must change, report it to Captain."
)
REPORT_WRITERS = ("scico-reviewer", "scico-quality-reviewer", "gray-hunter")
REPORTS_DIR = ".scico/reports/"
DENY_REPORT = (
    "Scico: reviewers are read-only. The only thing you may write is your report, under .scico/reports/ "
    "({path} is outside it). Return a short summary and the report's path."
)


def agent_name(event: dict) -> str:
    return str(event.get("agent_type") or "").split(":")[-1]


def is_arbiter(event: dict) -> bool:
    return agent_name(event) == "arbiter"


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


def owned_by_arbiter(path: str, cfg: dict) -> bool:
    return path in ALWAYS_ARBITER or matches(path, cfg.get("protected", []))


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


def check_write(path: str | None, arbiter: bool, cfg: dict, root: str = ".") -> str | None:
    if path is None:
        return None
    owned = owned_by_arbiter(path, cfg) or shares_inode_with_protected(root, path, cfg)
    if owned and not arbiter:
        return DENY_CAPTAIN.format(path=path)
    if arbiter and not owned and not path.startswith(".scico/"):
        return DENY_ARBITER.format(path=path)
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


def touches_store(command: str) -> bool:
    store = default_store()
    return "scico-arena" in command or store in command or os.path.basename(store) in command.split("/")


def touches_lock(command: str) -> bool:
    """Fail closed: a command naming the lock passes only as one plain read with no shell syntax at all."""
    if "arena.lock" not in command:
        return False
    if re.search(r"[&;|<>(){}$`\\\n*?\[\]]", command):
        return True
    try:
        words = shlex.split(command)
    except ValueError:
        return True
    if not words:
        return True
    cmd = os.path.basename(words[0])
    if cmd == "git":
        return len(words) < 2 or words[1] not in READ_ONLY_GIT or any(w.startswith("-") for w in words[2:])
    return cmd not in READ_ONLY


def guard(event: dict, root: str) -> str | None:
    if (event.get("tool_name") == "AskUserQuestion" and agent_name(event) in SCICO_SUBAGENTS
            and os.path.isdir(os.path.join(root, ".scico"))):
        return DENY_ASK
    cfg = load_config(root)
    arbiter = is_arbiter(event)
    tool = event.get("tool_name", "")
    data = event.get("tool_input") or {}
    if agent_name(event) in REPORT_WRITERS:
        targets = []
        if tool in WRITE_TOOLS:
            targets = [data.get("file_path") or data.get("notebook_path")]
        elif tool == "Bash":
            cwd = event.get("cwd") or root
            targets = [os.path.join(cwd, t) for t in write_targets(data.get("command", ""))]
        for target in filter(None, targets):
            where = rel(root, target)
            if where is not None and not where.startswith(REPORTS_DIR):
                return DENY_REPORT.format(path=where)
    if cfg is None:
        return None
    if tool in WRITE_TOOLS:
        path = data.get("file_path") or data.get("notebook_path")
        store = os.path.realpath(default_store())
        if path and not arbiter and (os.path.realpath(os.path.join(root, path)) + os.sep).startswith(store + os.sep):
            return "Scico arena: the watchdog's trusted copy is Arbiter's. Captain's side never reads or writes it."
        return check_write(rel(root, path) if path else None, arbiter, cfg, root)
    if tool != "Bash":
        return None
    command = data.get("command", "")
    if not arbiter:
        if touches_store(command):
            return ("Scico arena: the watchdog's trusted copy is Arbiter's. Captain's side never reads or writes it.")
        if re.search(r"scico", command, re.I) and re.search(r"seal", command, re.I) or touches_lock(command):
            return "Scico arena: only Arbiter seals its tests. Captain runs `verify`, `coverage` or `gate`."
        if SNAPSHOT_UPDATE.search(command):
            return "Scico arena: updating snapshots rewrites Arbiter's expectations. Send Arbiter a test-change request instead."
    cwd = event.get("cwd") or root
    for target in write_targets(command):
        reason = check_write(rel(root, os.path.join(cwd, target)), arbiter, cfg, root)
        if reason:
            return reason
    return None


def protected_files(root: str, cfg: dict) -> list[str]:
    found = set()
    for pattern in cfg.get("protected", []):
        for path in glob.glob(os.path.join(root, pattern), recursive=True):
            if os.path.isfile(path) or os.path.islink(path):  # a link at a protected path is watched too
                found.add(os.path.relpath(path, root).replace(os.sep, "/"))
    return sorted(p for p in found if p and not p.startswith(".."))


def digest(root: str, path: str) -> str:
    full = os.path.join(root, path)
    if os.path.islink(full):  # never follow: a link never matches a sealed file
        return "link:" + os.readlink(full)
    with open(full, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def require_config(root: str) -> dict:
    cfg = load_config(root)
    if cfg is None:
        raise SystemExit(f"Scico arena: {CONFIG} not found. Arbiter writes it when it writes the tests.")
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
        return [f"{LOCK} missing: Arbiter has not sealed its tests"]
    current = {p: digest(root, p) for p in protected_files(root, cfg)}
    problems = [f"changed since seal: {p}" for p in sealed if p in current and current[p] != sealed[p]]
    problems += [f"removed since seal: {p}" for p in sealed if p not in current]
    problems += [f"added since seal: {p}" for p in current if p not in sealed]
    return problems


def parse_rules(root: str, cfg: dict) -> dict[str, str]:
    """rule id -> status: ACTIVE, ASSUMED, OBSERVED, NEEDS-REVIEW, DEFERRED or DEPRECATED."""
    rules: dict[str, str] = {}
    for path in rule_files(root, cfg):
        with open(path) as f:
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


def rule_files(root: str, cfg: dict) -> list[str]:
    """The business rules: every area file in scico/business/ (index.md is generated and skipped)."""
    path = os.path.join(root, "scico", "business")
    return sorted(p for p in glob.glob(os.path.join(path, "**", "*.md"), recursive=True)
                  if os.path.basename(p) != "index.md")


def tags(text: str) -> list[dict]:
    """Every rule tag in a test file: {rule, line, catches, verify, bug}. A tag line reads
    `// rule: BR-04 catches: a refund above the captured amount is accepted` (add `bug: F-12` for a regression test),
    or `// rule: BR-05 verify: <how it is checked, and why no test>`. A catch needs at least 3 words."""
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        matches = list(TAG.finditer(line))
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(line)
            rest = line[m.end():end]
            catches, verify, bug = CATCHES.search(rest), VERIFY.search(rest), BUG.search(rest)
            clean = lambda x: x.group(1).strip().rstrip("*/").strip() if x else ""
            catch_text = clean(catches)
            found.append({
                "rule": m.group(1), "line": number,
                "catches": catch_text if len(catch_text.split()) >= MIN_CATCH_WORDS else "",
                "verify": clean(verify), "bug": bug.group(1) if bug else "",
            })
    return found


def coverage(root: str) -> dict:
    cfg = require_config(root)
    rules = parse_rules(root, cfg)
    catching: set[str] = set()
    tagged: set[str] = set()
    verified: dict[str, list[str]] = {}
    unnamed: list[str] = []
    for path in protected_files(root, cfg):
        with open(os.path.join(root, path), errors="replace") as f:
            text = f.read()
        for t in tags(text):
            tagged.add(t["rule"])
            if t["catches"]:
                catching.add(t["rule"])
            elif t["verify"]:
                verified.setdefault(t["rule"], []).append(t["verify"])
            else:
                unnamed.append(f"{path}:{t['line']} {t['rule']}")
    needs_test = [r for r, s in rules.items() if s not in ("DEFERRED", "DEPRECATED")]
    return {
        "rules": rules,
        "missing": sorted(r for r in needs_test if r not in catching and r not in verified),
        "unnamed": unnamed,
        "verified": {r: sorted(v) for r, v in verified.items() if r in needs_test},
        "orphans": sorted(t for t in tagged if rules.get(t, "DEPRECATED") == "DEPRECATED"),
        "assumed": sorted(r for r, s in rules.items() if s == "ASSUMED"),
        "unsettled": sorted(r for r, s in rules.items() if s in ("OBSERVED", "NEEDS-REVIEW")),
    }


def write_phase(root: str, value: str) -> None:
    """RED while tests are expected to fail, GREEN once the last run passed. Other tools' hooks may read it."""
    try:
        os.makedirs(os.path.join(root, ".scico"), exist_ok=True)
        with open(os.path.join(root, PHASE), "w") as f:
            f.write(value + "\n")
    except OSError:
        pass


def read_phase(root: str) -> str:
    try:
        with open(os.path.join(root, PHASE)) as f:
            return f.read().strip() or "none"
    except OSError:
        return "none"


def tagged_files(root: str, cfg: dict, ids: list[str]) -> list[str]:
    wanted = set(ids)
    found = []
    for path in protected_files(root, cfg):
        with open(os.path.join(root, path), errors="replace") as f:
            if wanted & {t["rule"] for t in tags(f.read()) if t["catches"]}:
                found.append(path)
    return found


def affected_commands(cfg: dict, files: list[str]) -> list[str]:
    """{files}: one run with every file. {file} or {stem}: one run per file (runners that take one filter, like cargo)."""
    template = cfg.get("affected_command")
    if template and ("{file}" in template or "{stem}" in template):
        return [template.replace("{file}", shlex.quote(f))
                .replace("{stem}", shlex.quote(os.path.splitext(os.path.basename(f))[0])) for f in files]
    quoted = " ".join(shlex.quote(f) for f in files)
    if template:
        return [template.replace("{files}", quoted)]
    base = cfg.get("test_command")
    return [f"{base} {quoted}"] if base else []


def run_affected(root: str, ids: list[str]) -> tuple[int, str]:
    """Run only the tests tagged with these rules. The full suite belongs to `gate`."""
    cfg = require_config(root)
    bad = [i for i in ids if not RULE_ID.fullmatch(i)]
    if not ids or bad:
        return 64, "usage: test <BR-01 BH-02 NF-03 ...>" + (f" (not a rule ID: {', '.join(bad)})" if bad else "")
    files = tagged_files(root, cfg, ids)
    if not files:
        return 1, f"no test file is tagged with {', '.join(ids)}: the rule has no test yet"
    commands = affected_commands(cfg, files)
    if not commands:
        return 1, "no test_command in .scico/arena.json"
    code, output = 0, ""
    for command in commands:
        result = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True)
        output += result.stdout + result.stderr
        code = code or result.returncode
    tail = "\n".join(output.strip().splitlines()[-25:])
    write_phase(root, "GREEN" if code == 0 else "RED")
    verdict = "PASS" if code == 0 else f"FAIL (exit {code})"
    return code, f"{verdict}: {', '.join(ids)} in {len(files)} file(s)\n{tail}"


def _git(root: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def review_diff(root: str, base: str | None = None) -> tuple[int, str]:
    """One diff for every reviewer: from the merge base, working tree and new files included."""
    candidates = [base] if base else ["@{upstream}", "origin/HEAD", "origin/main", "origin/master", "main", "master"]
    merge_base = ""
    for ref in candidates:
        found = _git(root, "merge-base", "HEAD", ref)
        if found.returncode == 0 and found.stdout.strip():
            merge_base = found.stdout.strip()
            break
    if not merge_base:
        return 1, "no base found: pass one (diff <branch>)"
    skip = [":(exclude).scico", ":(exclude)scico"]
    tracked = _git(root, "diff", "-U5", merge_base, "--", ".", *skip).stdout
    others = _git(root, "ls-files", "--others", "--exclude-standard", "--", ".", *skip).stdout.split("\n")
    extra = "".join(_git(root, "diff", "--no-index", "-U5", "--", os.devnull, f).stdout for f in others if f)
    body = tracked + extra
    if not body.strip():
        return 1, f"empty diff against {merge_base[:10]}: nothing changed"
    os.makedirs(os.path.join(root, ".scico"), exist_ok=True)
    with open(os.path.join(root, REVIEW_DIFF), "w") as f:
        f.write(body)
    files = len(re.findall(r"^diff --git ", body, flags=re.M))
    plus = len(re.findall(r"^\+(?!\+\+)", body, flags=re.M))
    minus = len(re.findall(r"^-(?!--)", body, flags=re.M))
    sizes = []
    for chunk in re.split(r"^(?=diff --git )", body, flags=re.M):
        name = re.match(r"diff --git a/(\S+)", chunk)
        if name:
            changed = len(re.findall(r"^[+-](?![+-]{2} )", chunk, flags=re.M))
            sizes.append((changed, name.group(1)))
    sizes.sort(reverse=True)
    with open(os.path.join(root, REVIEW_FILES), "w") as f:
        f.write("".join(f"{n}\t{p}\n" for n, p in sizes))
    text = f"{REVIEW_DIFF}: {files} file(s), +{plus} -{minus}, base {merge_base[:10]}"
    if plus + minus > LARGE_DIFF:
        text += (f"\nLARGE: {plus + minus} changed lines. Three reviewers reading all of it costs three times as much. "
                 f"Give each reviewer a disjoint share of the files in {REVIEW_FILES} instead.")
    return 0, text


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


def revert_count(root: str, store: str | None = None) -> int:
    log = os.path.join(project_store(root, store or default_store(), create=False), "reverts.log")
    try:
        with open(log) as f:
            return sum(1 for _ in f)
    except FileNotFoundError:
        return 0


def docs_problems(root: str) -> list[str]:
    """Layering and generated-file problems in scico/, for projects that use the business/ folder layout."""
    if not os.path.isdir(os.path.join(root, "scico/business")):
        return []
    import scico_docs  # imported here because scico_docs imports this module
    return [f"docs: {p}" for p in scico_docs.check(root)]


def gate(root: str, run_tests: bool = True) -> list[str]:
    cfg = require_config(root)
    failures = verify(root)
    report = coverage(root)
    failures += [f"MISSING test for {r}" for r in report["missing"]]
    failures += [f"{where}: a test tagged {rule} must say which bug it catches (`catches: <the bug>`, 3 words or more) "
                 "or give a `verify:` check; if it catches no bug, delete it"
                 for where, rule in (u.rsplit(" ", 1) for u in report["unnamed"])]
    failures += [f"test tagged with dead rule {r}" for r in report["orphans"]]
    command = cfg.get("test_command") or ""
    if CACHE_BUSTERS.search(command):
        failures.append(f"test_command defeats the runner's cache ({CACHE_BUSTERS.search(command).group(0)}): ask "
                        "Arbiter to drop it, and to use the runner's affected mode for the full suite")
    failures += [f"{r} is {report['rules'][r]}: the user must confirm, rewrite or defer it" for r in report["unsettled"]]
    failures += blocking_findings(root)
    failures += docs_problems(root)
    if run_tests:
        command = cfg.get("test_command")
        if not command:
            failures.append("no test_command in .scico/arena.json")
        else:
            result = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True)
            if result.returncode != 0:
                tail = (result.stdout + result.stderr).strip().splitlines()[-15:]
                failures.append(f"test suite failed (exit {result.returncode}):\n    " + "\n    ".join(tail))
                write_phase(root, "RED")
            elif not failures:
                write_phase(root, "GREEN")
    return failures


# ---------------------------------------------------------------------------
# Watchdog: content-based enforcement. The command-text guard above is an early
# warning; this is the guarantee. After every tool call from Captain's side, Arbiter's
# files are compared with a trusted copy kept outside the project and restored.

BUSY_SECONDS = 300


def default_store() -> str:
    cache = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return os.environ.get("SCICO_ARENA_STORE") or os.path.join(cache, "scico-arena")


def private_dir(path: str) -> None:
    """Create path owned by this user and closed to everyone else; refuse a link or a shared folder."""
    os.makedirs(path, mode=0o700, exist_ok=True)
    st = os.lstat(path)
    if os.path.islink(path) or (hasattr(os, "getuid") and st.st_uid != os.getuid()) or (os.name == "posix" and st.st_mode & 0o077):
        raise PermissionError(f"Scico arena store {path} must be a private folder owned by you (chmod 700)")


def project_store(root: str, store: str, create: bool = True) -> str:
    key = hashlib.sha256(os.path.realpath(root).encode()).hexdigest()[:16]
    path = os.path.join(store, key)
    if create:
        private_dir(store)
        os.makedirs(os.path.join(path, "files"), mode=0o700, exist_ok=True)
    return path


def trusted_config(root: str, sdir: str) -> dict | None:
    """The arena config as Arbiter last left it; Captain editing .scico/arena.json changes nothing."""
    try:
        with open(os.path.join(sdir, "files", CONFIG)) as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return load_config(root)


def watched_files(root: str, cfg: dict) -> list[str]:
    extra = [p for p in ALWAYS_ARBITER if os.path.isfile(os.path.join(root, p))]
    return sorted(set(protected_files(root, cfg)) | set(extra))


def load_manifest(sdir: str) -> dict | None:
    """None when there is no trusted copy yet; raises ValueError when it exists but is damaged."""
    try:
        with open(os.path.join(sdir, "manifest.json")) as f:
            manifest = json.load(f)
    except FileNotFoundError:
        return None
    if not isinstance(manifest, dict):
        raise ValueError("manifest is not a mapping")
    return manifest


def save_trusted(root: str, sdir: str) -> None:
    cfg = load_config(root)
    if cfg is None:
        return
    files_dir = os.path.join(sdir, "files")
    shutil.rmtree(files_dir, ignore_errors=True)
    manifest = {}
    for path in watched_files(root, cfg):
        dest = os.path.join(files_dir, path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(os.path.join(root, path), dest)
        manifest[path] = digest(root, path)
    with open(os.path.join(sdir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    open(os.path.join(sdir, "seeded"), "w").close()


def restore(root: str, sdir: str, manifest: dict, cfg: dict, keep: frozenset = frozenset()) -> list[str]:
    """Put every watched file back to the trusted copy, except the paths in keep."""
    current = {p: digest(root, p) for p in watched_files(root, cfg) if p not in keep}
    manifest = {p: sha for p, sha in manifest.items() if p not in keep}
    fixed = []
    for path in sorted(set(current) - set(manifest)):
        os.remove(os.path.join(root, path))
        fixed.append(f"removed {path}")
    real_root = os.path.realpath(root)
    for path, sha in sorted(manifest.items()):
        full = os.path.join(root, path)
        dest = os.path.join(os.path.realpath(os.path.dirname(full)), os.path.basename(full))  # the link itself, not its target
        if os.path.isabs(path) or ".." in path.split("/") or not dest.startswith(real_root + os.sep):
            continue  # a manifest entry may never point outside the project
        if current.get(path) != sha:
            dest = os.path.join(root, path)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if os.path.islink(dest):
                os.remove(dest)
            shutil.copy2(os.path.join(sdir, "files", path), dest)
            fixed.append(f"{'restored' if path in current else 'recreated'} {path}")
    return fixed


def stamp(sdir: str, name: str) -> None:
    with open(os.path.join(sdir, name), "w") as f:
        f.write(repr(time.time()))


def read_stamp(sdir: str, name: str) -> float:
    try:
        with open(os.path.join(sdir, name)) as f:
            return float(f.read() or 0)
    except (FileNotFoundError, ValueError):
        return 0.0


def inflight_path(sdir: str, event: dict) -> str:
    call = re.sub(r"[^A-Za-z0-9_-]", "", str(event.get("tool_use_id") or "")) or "unknown"
    return os.path.join(sdir, "captain-inflight", call)


def captain_overlapped(sdir: str) -> bool:
    """Did any Captain-side call start, end or stay in flight during Arbiter's current call?"""
    began = read_stamp(sdir, "arbiter-busy")
    if read_stamp(sdir, "captain-start") >= began or read_stamp(sdir, "captain-end") >= began:
        return True
    inflight = os.path.join(sdir, "captain-inflight")
    try:
        return bool(os.listdir(inflight))  # a record counts until its call ends; an old one fails closed
    except FileNotFoundError:
        return False


def busy_file(sdir: str) -> str:
    return os.path.join(sdir, "arbiter-busy")


def pre_tool(event: dict, root: str, store: str) -> None:
    """Take the trusted copy before the first tool ever runs; mark Arbiter as mid-change."""
    if load_config(root) is None:
        return
    sdir = project_store(root, store)
    if not os.path.exists(os.path.join(sdir, "seeded")) and verify(root) == []:
        save_trusted(root, sdir)  # only a state the lock confirms; never one already tampered with
    if is_arbiter(event):
        stamp(sdir, "arbiter-busy")
        return
    stamp(sdir, "captain-start")
    record = inflight_path(sdir, event)
    os.makedirs(os.path.dirname(record), mode=0o700, exist_ok=True)
    open(record, "w").close()  # one record per Captain call, removed when that call ends


def arbiter_busy(sdir: str) -> bool:
    try:
        with open(busy_file(sdir)) as f:
            return time.time() - float(f.read() or 0) < BUSY_SECONDS
    except (FileNotFoundError, ValueError):
        return False


def arbiter_vouches_for(event: dict, root: str, sdir: str) -> frozenset | None:
    """The files an Arbiter tool call may have changed. Everything else is put back before sealing."""
    data = event.get("tool_input") or {}
    tool = event.get("tool_name")
    if tool in WRITE_TOOLS:
        paths = [data.get("file_path") or data.get("notebook_path")]
    elif tool == "Bash":
        if not captain_overlapped(sdir):
            return None  # its writes may be invisible (a runner, a generator); no Captain call overlapped it
        paths = write_targets(data.get("command", ""))
    else:
        paths = []  # Read, Grep and the like change nothing
    return frozenset(r for r in (rel(root, p) for p in paths if p) if r)


CLAUDE_ENV = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_PROJECT_DIR", "CLAUDE_PLUGIN_ROOT")


def human_seal(root: str, store: str, interactive: bool, environ: dict) -> int:
    """The human's override: accept Arbiter's files exactly as they are now, in the lock and the trusted copy.
    Only from a person's own terminal: an interactive TTY, outside any Claude Code session. Every use is logged
    and flagged by the gate."""
    if not interactive or any(environ.get(k) for k in CLAUDE_ENV):
        raise PermissionError("Scico arena: `seal` is the human's override. Run it yourself in your own terminal, "
                              "outside Claude Code.")
    count = seal(root)
    sdir = project_store(root, store)
    save_trusted(root, sdir)
    with open(os.path.join(sdir, "human-seals.log"), "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC | {count} files\n")
    return count


def human_seal_count(root: str, store: str | None = None) -> int:
    log = os.path.join(project_store(root, store or default_store(), create=False), "human-seals.log")
    try:
        with open(log) as f:
            return sum(1 for _ in f)
    except FileNotFoundError:
        return 0


def log_revert(sdir: str, event: dict, fixed: list[str]) -> None:
    with open(os.path.join(sdir, "reverts.log"), "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC | {event.get('agent_type') or 'main'} | "
                f"{event.get('tool_name')} | {'; '.join(fixed)}\n")


def post_tool(event: dict, root: str, store: str) -> str | None:
    if load_config(root) is None and not os.path.isdir(project_store(root, store, create=False)):
        return None  # not a Scico project: touch nothing
    sdir = project_store(root, store)
    cfg = trusted_config(root, sdir)
    if cfg is None:
        return None
    unconfirmed = ("Scico arena: Arbiter's files could not be confirmed against a seal (the trusted copy is missing "
                   "or damaged, or .scico/arena.lock does not match). Nothing was adopted. Run `verify` and "
                   "the affected tests before trusting any result.")
    try:
        manifest = load_manifest(sdir)
    except ValueError:
        return unconfirmed  # a damaged trusted copy is tampering, never "no copy yet"
    if is_arbiter(event):
        if event.get("tool_name") in WRITE_TOOLS:
            write_phase(root, "RED")
        fixed = []
        if manifest is not None:
            keep = arbiter_vouches_for(event, root, sdir)
            if keep is not None:  # None: Arbiter's own shell call with no Captain activity, accepted whole
                fixed = restore(root, sdir, manifest, cfg, keep=keep)
        seal(root)
        save_trusted(root, sdir)
        try:
            os.remove(busy_file(sdir))
        except FileNotFoundError:
            pass
        if fixed:
            log_revert(sdir, event, fixed)
            return "Scico arena: files Arbiter did not touch had changed and were put back: " + "; ".join(fixed) + "."
        return None
    stamp(sdir, "captain-end")
    try:
        os.remove(inflight_path(sdir, event))
    except FileNotFoundError:
        pass
    if arbiter_busy(sdir):
        return None
    if manifest is None:
        if os.path.exists(os.path.join(sdir, "seeded")):
            return unconfirmed  # the copy existed once: never re-seed it from Captain's side
        if verify(root) == []:
            save_trusted(root, sdir)
            return None  # never adopt an unconfirmed state; report it on every call until Arbiter seals
        return unconfirmed
    fixed = restore(root, sdir, manifest, cfg)
    if not fixed:
        return None
    log_revert(sdir, event, fixed)
    return ("Scico arena: Arbiter's files changed outside Arbiter and were put back: " + "; ".join(fixed) + ". "
            "Captain's side never changes them, by any means. If a test is wrong, send Arbiter a test-change request. "
            "The revert is logged, and `gate` will flag it to the user.")

def project_root(event: dict | None = None) -> str:
    return os.environ.get("CLAUDE_PROJECT_DIR") or (event or {}).get("cwd") or os.getcwd()


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else ""
    if command == "guard":
        try:
            event = json.load(sys.stdin)
            root = project_root(event)
            reason = guard(event, root)
            if not reason:
                pre_tool(event, root, default_store())
        except Exception as e:  # a broken guard must not brick the session; seal/verify is the backstop
            print(f"Scico arena guard error (not blocking): {e}", file=sys.stderr)
            return 1
        if reason:
            print(reason, file=sys.stderr)
            return 2
        return 0
    if command == "watch":
        try:
            event = json.load(sys.stdin)
            reason = post_tool(event, project_root(event), default_store())
        except Exception as e:  # fail closed: the agent is told the arena is unverified (the tool already ran)
            print(f"Scico arena: the watchdog could not check Arbiter's files ({e}). Treat the arena as "
                  "unverified: run `verify` and the affected tests before trusting any result.",
                  file=sys.stderr)
            return 2
        if reason:
            print(reason, file=sys.stderr)
            return 2
        return 0
    root = project_root()
    if command == "seal":
        interactive = sys.stdin.isatty() and sys.stdout.isatty()
        if interactive:
            answer = input("Accept Arbiter's test files exactly as they are now? Type SEAL to confirm: ")
            if answer.strip() != "SEAL":
                print("Not sealed.")
                return 1
        try:
            count = human_seal(root, default_store(), interactive, dict(os.environ))
        except PermissionError as e:
            print(e, file=sys.stderr)
            return 2
        print(f"sealed {count} Arbiter files in {LOCK} and the watchdog's trusted copy")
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
        for tag in r["unnamed"]:
            print(f"UNNAMED {tag}: no `catches:` bug")
        for rule_id, reasons in sorted(r["verified"].items()):
            print(f"verify {rule_id}: {'; '.join(reasons)}")
        return 1 if r["missing"] or r["orphans"] or r["unnamed"] else 0
    if command == "test":
        code, text = run_affected(root, argv[2:])
        print(text)
        return code
    if command == "diff":
        code, text = review_diff(root, argv[2] if len(argv) > 2 else None)
        print(text)
        return code
    if command == "phase":
        print(read_phase(root))
        return 0
    if command == "gate":
        from scico_consensus import record_gate_green_if_clean, tree_state
        before = tree_state(root)
        failures = gate(root, run_tests="--no-tests" not in argv)
        assumed = coverage(root)["assumed"]
        print("\n".join(f"RED  {f}" for f in failures) or "GATE GREEN")
        if not failures and "--no-tests" not in argv and not record_gate_green_if_clean(root, default_store(), before):
            print("⚑ the gate passed, but the tree was not clean (or changed while it ran), so it is not recorded "
                  "for /scico-consensus; commit everything and rerun it")
        if assumed:
            print(f"⚑ ASSUMED rules for the user to confirm: {', '.join(assumed)}")
        verified = coverage(root)["verified"]
        if verified:
            print("⚑ rules checked by a verify step instead of a test, for the user to agree with: "
                  + "; ".join(f"{r} ({', '.join(w)})" for r, w in sorted(verified.items())))
        seals = human_seal_count(root)
        if seals:
            print(f"⚑ {seals} human seal(s) accepted Arbiter's files as they were; confirm each was you")
        reverts = revert_count(root)
        if reverts:
            print(f"⚑ {reverts} change(s) to Arbiter's files were reverted during this work; "
                  f"details: {os.path.join(project_store(root, default_store(), create=False), 'reverts.log')}")
        return 1 if failures else 0
    print(__doc__)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv))

