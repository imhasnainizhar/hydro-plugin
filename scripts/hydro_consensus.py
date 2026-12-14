#!/usr/bin/env python3
"""Hydro consensus: no PR until two independent reviewers approve the exact diff. Session-scoped.

  on        turn consensus on for this session (/hydro-consensus runs it; the hook records it)
  diff-hash print base, head and the diff hash a reviewer votes on
  vote      a consensus-reviewer casts a ballot (the hook records it, with the caller's agent id)
  status    the tally for this project's sessions (never for reviewers)
  guard     PreToolUse hook: blocks PR create/merge/ready and pushes to protected branches without quorum
  watch     PostToolUse hook: records `on`, ballots, and which agents wrote files
  session-start  SessionStart hook: says when consensus is on for the session
  off       the human's override: turn consensus off (your own terminal, outside Claude Code)
  overrule  the human's override: clear a BLOCK ballot

Ballots:
  vote APPROVE  --head H --diff D --summary "..."
  vote BLOCK    --head H --diff D --finding "path:line | failure scenario" [--finding ...]
  vote RESOLVE  --head H --diff D --ballot B3 --decision OVERTURN|UPHOLD --reason "..."
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hydro_arena import CLAUDE_ENV, default_store, private_dir, project_root, project_store  # noqa: E402

QUORUM = 2
REVIEWER = "consensus-reviewer"
DEFAULT_PROTECTED = ("main", "master")
WRITE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
SCRIPT_WORD = re.compile(r"hydro_consensus(\.py)?$")


# ---------- storage: one folder per session, inside the arena's private store ----------

def sessions_dir(root: str, store: str, create: bool = False) -> str:
    path = os.path.join(project_store(root, store, create=create), "consensus")
    if create:
        private_dir(path)
    return path


def session_path(root: str, store: str, session: str, create: bool = False) -> str:
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", session or "unknown")
    path = os.path.join(sessions_dir(root, store, create), safe)
    if create:
        os.makedirs(path, mode=0o700, exist_ok=True)
    return path


def load(path: str, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return default


def save(path: str, data) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)


def active_sessions(root: str, store: str) -> list[str]:
    base = sessions_dir(root, store)
    if not os.path.isdir(base):
        return []
    return sorted(s for s in os.listdir(base) if load(os.path.join(base, s, "session.json"), {}).get("on"))


def config(root: str, store: str, session: str) -> dict:
    return load(os.path.join(session_path(root, store, session), "session.json"), {})


def gating_session(event: dict, root: str, store: str) -> str | None:
    """The session whose consensus applies to this call, or None. Subagents are gated by any active session of
    the project, since a subagent's hook input may not carry its parent's session id."""
    active = active_sessions(root, store)
    if not active:
        return None
    session = event.get("session_id")
    if session and re.sub(r"[^A-Za-z0-9_.-]", "_", session) in active:
        return re.sub(r"[^A-Za-z0-9_.-]", "_", session)
    if event.get("agent_id") or not session:
        return active[0]
    return None


# ---------- git facts ----------

def run_git(root: str, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def diff_state(root: str, base: str) -> tuple[str, str]:
    head = run_git(root, "rev-parse", "HEAD")
    merge_base = run_git(root, "merge-base", base, "HEAD") or base
    diff = subprocess.run(["git", "diff", "--no-color", "--no-ext-diff", merge_base, "HEAD"], cwd=root,
                          capture_output=True).stdout
    return head, hashlib.sha256(diff).hexdigest()[:16]


def default_base(root: str) -> str:
    ref = run_git(root, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD")
    if ref:
        return ref.replace("refs/remotes/", "")
    return next((b for b in DEFAULT_PROTECTED if run_git(root, "rev-parse", "--verify", "--quiet", b)), "main")


def tree_clean(root: str) -> bool:
    return run_git(root, "status", "--porcelain", "--untracked-files=no") == ""


def record_gate_green(root: str, store: str, head: str) -> None:
    """Called by `hydro_arena.py gate` when it is GREEN: the arena gate passed at this commit."""
    save(os.path.join(project_store(root, store), "gate-green.json"), {"head": head, "at": time.time()})


def gate_green_head(root: str, store: str) -> str:
    return load(os.path.join(project_store(root, store, create=False), "gate-green.json"), {}).get("head", "")


# ---------- ballots ----------

def ballots(root: str, store: str, session: str) -> list[dict]:
    return load(os.path.join(session_path(root, store, session), "ballots.json"), [])


def writers(root: str, store: str, session: str) -> list[str]:
    return load(os.path.join(session_path(root, store, session), "writers.json"), [])


def tally(root: str, store: str, session: str) -> dict:
    cfg = config(root, store, session)
    head, diff = diff_state(root, cfg.get("base", "main"))
    current = [b for b in ballots(root, store, session) if b["head"] == head and b["diff"] == diff]
    latest: dict[str, dict] = {}
    for b in current:
        if b["verdict"] in ("APPROVE", "BLOCK"):
            latest[b["agent"]] = b
    resolved = {b["ballot"]: b["decision"] for b in current if b["verdict"] == "RESOLVE"}
    resolved.update({k: "OVERTURN" for k in cfg.get("overruled", [])})
    blocks = [b["id"] for b in latest.values() if b["verdict"] == "BLOCK" and resolved.get(b["id"]) != "OVERTURN"]
    return {
        "head": head, "diff": diff, "quorum": cfg.get("quorum", QUORUM),
        "approvals": sum(1 for b in latest.values() if b["verdict"] == "APPROVE"),
        "blocks": blocks,
    }


def parse_vote(args: list[str]) -> tuple[dict, str | None]:
    if not args:
        return {}, "no verdict given"
    ballot: dict = {"verdict": args[0].upper(), "findings": []}
    i = 1
    while i < len(args):
        key, value = args[i], args[i + 1] if i + 1 < len(args) else ""
        if key == "--finding":
            ballot["findings"].append(value)
        elif key.startswith("--"):
            ballot[key[2:]] = value
        i += 2
    verdict = ballot["verdict"]
    if verdict not in ("APPROVE", "BLOCK", "RESOLVE"):
        return ballot, f"unknown verdict {verdict}; use APPROVE, BLOCK or RESOLVE"
    if not ballot.get("head") or not ballot.get("diff"):
        return ballot, "--head and --diff are required (run `hydro_consensus.py diff-hash`)"
    if verdict == "BLOCK" and not any("|" in f and ":" in f.split("|")[0] for f in ballot["findings"]):
        return ballot, "a BLOCK needs at least one --finding 'path:line | failure scenario'"
    if verdict == "RESOLVE" and (ballot.get("decision", "").upper() not in ("OVERTURN", "UPHOLD") or not ballot.get("ballot")
                                 or not ballot.get("reason")):
        return ballot, "RESOLVE needs --ballot, --decision OVERTURN|UPHOLD and --reason"
    ballot["decision"] = ballot.get("decision", "").upper()
    return ballot, None


def cast(event: dict, root: str, store: str, session: str, args: list[str]) -> str:
    agent = str(event.get("agent_id") or "")
    ballot, problem = parse_vote(args)
    cfg = config(root, store, session)
    head, diff = diff_state(root, cfg.get("base", "main"))
    existing = ballots(root, store, session)
    if not problem and (ballot["head"] != head or ballot["diff"] != diff):
        problem = f"the ballot is for head {ballot['head'][:12]} diff {ballot['diff']}, but HEAD is {head[:12]} diff {diff}"
    if not problem and not tree_clean(root):
        problem = "the working tree has uncommitted changes; only committed work can be reviewed"
    if not problem and agent in writers(root, store, session):
        problem = "this reviewer edited files in this session, so it is not independent"
    if not problem and ballot["verdict"] == "RESOLVE":
        target = next((b for b in existing if b["id"] == ballot["ballot"] and b["verdict"] == "BLOCK"), None)
        if not target:
            problem = f"no BLOCK ballot {ballot['ballot']}"
        elif agent in {b["agent"] for b in existing if b["head"] == head}:
            problem = "a resolver must be a fresh reviewer that has not voted on this head"
    if problem:
        return f"Hydro consensus: ballot REJECTED: {problem}."
    ballot.update({"id": f"B{len(existing) + 1}", "agent": agent, "at": time.time()})
    save(os.path.join(session_path(root, store, session, create=True), "ballots.json"), existing + [ballot])
    return f"Hydro consensus: ballot {ballot['id']} ({ballot['verdict']}) recorded for head {head[:12]}."


# ---------- the PR gate ----------

def protected(root: str, cfg: dict) -> set[str]:
    names = set(cfg.get("protect") or DEFAULT_PROTECTED)
    base = cfg.get("base", "")
    if base:
        names.add(base.split("/")[-1])
    return names


def push_targets_protected(words: list[str], root: str, names: set[str]) -> bool:
    if "--all" in words or "--mirror" in words:
        return True
    positional = [w for w in words if not w.startswith("-")]
    refspecs = positional[1:]
    if not refspecs:
        return run_git(root, "rev-parse", "--abbrev-ref", "HEAD") in names
    for spec in refspecs:
        dst = spec.lstrip("+").split(":")[-1]
        if dst.replace("refs/heads/", "") in names or (dst == "HEAD" and run_git(root, "rev-parse", "--abbrev-ref", "HEAD") in names):
            return True
    return False


def ships(event: dict, root: str, cfg: dict) -> str | None:
    """What this call would ship to a protected branch or a PR, or None."""
    tool = str(event.get("tool_name") or "")
    inp = event.get("tool_input") or {}
    names = protected(root, cfg)
    if tool.startswith("mcp__"):
        name = tool.lower()
        if "create_pull_request" in name or "merge_pull_request" in name:
            return tool
        if "update_pull_request" in name and inp.get("draft") is False:
            return tool
        if any(k in name for k in ("push_files", "create_or_update_file", "delete_file")):
            branch = inp.get("branch")
            return tool if not branch or branch in names else None
        return None
    if tool != "Bash":
        return None
    for segment in re.split(r"&&|\|\||;|\||\n", str(inp.get("command") or "")):
        try:
            words = shlex.split(segment)
        except ValueError:
            words = segment.split()
        if len(words) >= 3 and words[0] == "gh" and words[1] == "pr" and words[2] in ("create", "merge", "ready"):
            return f"gh pr {words[2]}"
        if len(words) >= 2 and words[0] == "gh" and words[1] == "api" and any("pulls" in w for w in words):
            writes = {"-f", "-F", "--field", "--raw-field", "--input"} & set(words)
            method = next((words[i + 1] for i, w in enumerate(words[:-1]) if w in ("-X", "--method")), "")
            if writes or method.upper() in ("POST", "PUT", "PATCH"):
                return "gh api (pull request write)"
        if len(words) >= 2 and words[0] == "git" and "push" in words[1:3]:
            if push_targets_protected(words[words.index("push") + 1:], root, names):
                return "git push to a protected branch"
    return None


def readiness(root: str, store: str, session: str) -> list[str]:
    t = tally(root, store, session)
    missing = []
    if not tree_clean(root):
        missing.append("commit or stash the uncommitted changes first; reviewers vote on commits")
    if t["approvals"] < t["quorum"]:
        missing.append(f"{t['approvals']} of {t['quorum']} independent approvals for head {t['head'][:12]}")
    if t["blocks"]:
        missing.append(f"open BLOCK ballot(s) {', '.join(t['blocks'])}: fix and re-review, or a fresh reviewer RESOLVEs")
    if gate_green_head(root, store) != t["head"]:
        missing.append("`hydro_arena.py gate` has not passed at this HEAD")
    return missing


# ---------- hooks ----------

def script_args(command: str) -> tuple[str, list[str]] | None:
    """('vote', [...]) when the command runs hydro_consensus with a subcommand."""
    try:
        words = shlex.split(command)
    except ValueError:
        return None
    for i, w in enumerate(words):
        if SCRIPT_WORD.search(w) and i + 1 < len(words):
            return words[i + 1], words[i + 2:]
    return None


def is_reviewer(event: dict) -> bool:
    return str(event.get("agent_type") or "").split(":")[-1] == REVIEWER


def guard(event: dict, root: str, store: str) -> str | None:
    command = str((event.get("tool_input") or {}).get("command") or "") if event.get("tool_name") == "Bash" else ""
    call = script_args(command) if command else None
    if call:
        sub = call[0]
        if sub in ("off", "overrule"):
            return f"Hydro consensus: `{sub}` is the human's override. The user runs it in their own terminal."
        if sub == "on" and event.get("agent_id"):
            return "Hydro consensus: only the main chat turns consensus on, through /hydro-consensus."
        if sub == "vote" and not is_reviewer(event):
            return "Hydro consensus: only a consensus-reviewer agent votes. Spawn a fresh one."
        if sub == "status" and is_reviewer(event):
            return "Hydro consensus: reviewers vote blind. Review the diff, not the tally."
    session = gating_session(event, root, store)
    if not session:
        return None
    if is_reviewer(event) and "consensus" in command and "hydro_consensus" not in command:
        return "Hydro consensus: reviewers vote blind and may not read the ballot store."
    what = ships(event, root, config(root, store, session))
    if not what:
        return None
    missing = readiness(root, store, session)
    if not missing:
        return None
    return ("Hydro consensus is on for this session: no PR or push to a protected branch without consensus. "
            f"Blocked: {what}. Still needed: " + "; ".join(missing) + ".")


def watch(event: dict, root: str, store: str) -> str | None:
    tool = event.get("tool_name")
    session_id = event.get("session_id") or ""
    if tool in WRITE_TOOLS and event.get("agent_id"):
        session = gating_session(event, root, store)
        if session:
            path = os.path.join(session_path(root, store, session, create=True), "writers.json")
            save(path, sorted(set(load(path, [])) | {str(event["agent_id"])}))
        return None
    if tool != "Bash":
        return None
    call = script_args(str((event.get("tool_input") or {}).get("command") or ""))
    if not call:
        return None
    sub, args = call
    if sub == "on" and not event.get("agent_id"):
        opts = dict(zip(args[::2], args[1::2]))
        cfg = {"on": True, "quorum": QUORUM, "base": opts.get("--base") or default_base(root),
               "protect": [p for p in opts.get("--protect", "").split(",") if p] or list(DEFAULT_PROTECTED),
               "since": time.time(), "overruled": []}
        save(os.path.join(session_path(root, store, session_id, create=True), "session.json"), cfg)
        return (f"Hydro consensus is ON for this session (quorum {cfg['quorum']}, base {cfg['base']}, protected "
                f"{', '.join(cfg['protect'])}). PRs and pushes to protected branches now need two independent approvals.")
    if sub == "vote" and is_reviewer(event):
        session = gating_session(event, root, store)
        if not session:
            return "Hydro consensus: ballot REJECTED: consensus is not on in this session."
        return cast(event, root, store, session, args)
    return None


def session_banner(event: dict, root: str, store: str) -> str:
    session = re.sub(r"[^A-Za-z0-9_.-]", "_", event.get("session_id") or "")
    if session not in active_sessions(root, store):
        return ""
    t = tally(root, store, session)
    return (f"Hydro consensus is ON for this session: {t['approvals']} of {t['quorum']} approvals at head "
            f"{t['head'][:12]}, open blocks: {', '.join(t['blocks']) or 'none'}. No PR or protected push without quorum.")


# ---------- the human's overrides ----------

def require_human(interactive: bool, environ: dict, what: str) -> None:
    if not interactive or any(environ.get(k) for k in CLAUDE_ENV):
        raise PermissionError(f"Hydro consensus: `{what}` is the human's override. Run it yourself in your own "
                              "terminal, outside Claude Code.")


def human_off(root: str, store: str, interactive: bool, environ: dict, ask) -> int:
    require_human(interactive, environ, "off")
    active = active_sessions(root, store)
    if not active or ask(f"Turn consensus off for {len(active)} session(s) of this project? Type OFF: ") != "OFF":
        return 0
    for session in active:
        path = os.path.join(session_path(root, store, session), "session.json")
        save(path, {**load(path, {}), "on": False, "off_at": time.time()})
    return len(active)


def human_overrule(root: str, store: str, ballot_id: str, interactive: bool, environ: dict, ask) -> bool:
    require_human(interactive, environ, "overrule")
    for session in active_sessions(root, store):
        if any(b["id"] == ballot_id and b["verdict"] == "BLOCK" for b in ballots(root, store, session)):
            if ask(f"Clear BLOCK {ballot_id}? Type OVERRULE: ") != "OVERRULE":
                return False
            path = os.path.join(session_path(root, store, session), "session.json")
            cfg = load(path, {})
            save(path, {**cfg, "overruled": sorted(set(cfg.get("overruled", [])) | {ballot_id})})
            return True
    return False


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else ""
    if command in ("guard", "watch", "session-start"):
        try:
            event = json.load(sys.stdin)
            root = project_root(event)
            if command == "session-start":
                print(session_banner(event, root, default_store()))
                return 0
            message = (guard if command == "guard" else watch)(event, root, default_store())
        except Exception as e:  # a broken hook must not brick the session
            print(f"Hydro consensus {command} error (not blocking): {e}", file=sys.stderr)
            return 1
        if message:
            print(message, file=sys.stderr)
            return 2
        return 0
    root = project_root()
    if command == "on":
        print("Requested. The Hydro hook confirms consensus is ON in its next message; if none comes, the plugin's "
              "hooks are not running and consensus is NOT enforced.")
        return 0
    if command == "vote":
        print("Ballot submitted. The Hydro hook replies with `recorded` or `REJECTED`; only a recorded ballot counts.")
        return 0
    if command == "diff-hash":
        sessions = active_sessions(root, default_store())
        base = config(root, default_store(), sessions[0]).get("base") if sessions else None
        head, diff = diff_state(root, base or default_base(root))
        print(f"base {base or default_base(root)} | head {head} | diff {diff}")
        return 0
    if command == "status":
        for session in active_sessions(root, default_store()):
            t = tally(root, default_store(), session)
            print(f"session {session}: {t['approvals']}/{t['quorum']} approvals, blocks {', '.join(t['blocks']) or '-'} "
                  f"| still needed: {'; '.join(readiness(root, default_store(), session)) or 'nothing'}")
        return 0
    interactive = sys.stdin.isatty() and sys.stdout.isatty()
    try:
        if command == "off":
            print(f"consensus turned off for {human_off(root, default_store(), interactive, dict(os.environ), input)} session(s)")
            return 0
        if command == "overrule" and len(argv) > 2:
            ok = human_overrule(root, default_store(), argv[2], interactive, dict(os.environ), input)
            print("overruled" if ok else "nothing overruled")
            return 0 if ok else 1
    except PermissionError as e:
        print(e, file=sys.stderr)
        return 1
    print(__doc__)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv))
