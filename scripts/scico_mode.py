#!/usr/bin/env python3
"""Scico mode memory: the session stays in Scico mode, with the user's rules, across compaction.

  on             Captain runs it when Scico mode starts from a chat request (the hook records it)
  off            Captain runs it on "stop scico" (the hook records it)
  watch          PostToolUse hook: records `on` / `off` for the calling session (main chat only)
  prompt         UserPromptSubmit hook: `/scico-mode` turns it on, "stop scico" turns it off, and while it
                 is on every prompt gets a one-line reminder: you are Captain, record any rule first
  session-start  SessionStart hook: after compaction or resume, says the mode is on and prints the rules ledger

State lives in the project: `.scico/mode.json` (which sessions are on) and `.scico/rules.md` (the ledger). After
compaction the banner also prints `scico/index.md`, the map of the project's decided truth, when it exists.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import sys
import time

MODE_FILE = os.path.join(".scico", "mode.json")
LEDGER_FILE = os.path.join(".scico", "rules.md")
LEDGER_LINES = 200
INDEX_FILE = os.path.join("scico", "index.md")
INDEX_LINES = 40
STALE_SECONDS = 30 * 24 * 3600
SCRIPT_WORD = re.compile(r"scico_mode(\.py)?$")
START_PROMPT = re.compile(r"^\s*/(scico:)?scico-mode\b", re.I)
STOP_PROMPT = re.compile(r"^\s*(stop|exit|quit)\s+scico\b", re.I)
RULE_ROW = re.compile(r"^\|\s*U-\d+", re.M)

CAPTAIN_CARD = """\
CAPTAIN CARD. Enough to carry on without reloading the skill. Phase detail is in the scico-mode skill's
references/phases.md: read only the phase you are in, and re-invoke the skill only if this card is not enough.
- You talk to the user at the start (phase 1: the pre-flight closes every open discussion before the go) and give one result at the end (phase 7). After the go nobody disturbs the user except for an emergency (references/preflight.md).
- You write no production code and never edit a test. Delegate by scicobook task; every agent is spawned fresh.
- Ledger first: append each rule the user states, verbatim, to .scico/rules.md before you reply.
- Phases: 1 rules, 2 tests (Arbiter), 3 build, 4 verdict, 5 sync and review, 6 refactor, 7 gate, 8 consensus only if asked.
  A new or changed rule goes back to 2. One batched Arbiter verdict after all fixes.
- Work with affected tests (scico_arena.py test <IDs>); the full suite runs only at the gate.
- Spawn budget: 30 spawns without a newly GREEN rule means stop, write .scico/state.md and report.
- Resume from .scico/state.md; never restart the rules interview."""

LEDGER_HEADER = """# Scico rules ledger

Every rule, preference, constraint and decision the user stated, verbatim, in the order they said it.
Append-only: a changed rule gets a new row, and the old row's status becomes `superseded by U-xx`.
Kinds: business (promote to BR/BH/NF in scico/business/), working (how we work; coding rules go to rules/ when the
project uses it), constraint (scope, limits: scico/scope-and-constraints.md).

| id | said (verbatim) | kind | status | lives in |
|---|---|---|---|---|
"""


def project_root(event: dict | None = None) -> str:
    return os.environ.get("CLAUDE_PROJECT_DIR") or (event or {}).get("cwd") or os.getcwd()


def session_key(event: dict) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", str(event.get("session_id") or ""))


def load(root: str) -> dict:
    try:
        with open(os.path.join(root, MODE_FILE)) as f:
            data = json.load(f)
        return data if isinstance(data.get("sessions"), dict) else {"sessions": {}}
    except (OSError, ValueError, AttributeError):
        return {"sessions": {}}


def save(root: str, data: dict) -> None:
    path = os.path.join(root, MODE_FILE)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.tmp.{os.getpid()}"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)


def is_on(root: str, session: str) -> bool:
    return bool(session) and bool(load(root)["sessions"].get(session, {}).get("on"))


def others_on(root: str, session: str) -> bool:
    return any(v.get("on") for k, v in load(root)["sessions"].items() if k != session)


def set_mode(root: str, session: str, on: bool, now: float | None = None) -> bool:
    """Record the mode for one session. Returns False when it was already in that state."""
    now = time.time() if now is None else now
    data = load(root)
    sessions = {k: v for k, v in data["sessions"].items() if now - v.get("since", now) < STALE_SECONDS}
    was = bool(sessions.get(session, {}).get("on"))
    if was == on:
        return False
    sessions[session] = {"on": on, "since": now}
    save(root, {"sessions": sessions})
    if on:
        ensure_ledger(root)
    return True


def ensure_ledger(root: str) -> None:
    path = os.path.join(root, LEDGER_FILE)
    if not os.path.exists(path):
        with open(path, "w") as f:
            f.write(LEDGER_HEADER)


def ledger(root: str) -> str:
    try:
        with open(os.path.join(root, LEDGER_FILE)) as f:
            return f.read()
    except OSError:
        return ""


def project_index(root: str) -> str:
    """The map of the project's decided truth (scico/index.md), capped, or "" when the folder is not in use."""
    try:
        with open(os.path.join(root, INDEX_FILE)) as f:
            lines = f.read().splitlines()
    except OSError:
        return ""
    cut = len(lines) > INDEX_LINES
    return "\n".join(lines[:INDEX_LINES] + ([f"...truncated at {INDEX_LINES} lines: read {INDEX_FILE}."] if cut else []))


def rule_count(root: str) -> int:
    return len(RULE_ROW.findall(ledger(root)))


# ---------- what the model is told ----------

def reminder(root: str) -> str:
    return (f"[Scico mode is ON in this session. You are Captain (skill scico-mode). If this message states a rule, "
            f"preference, constraint or decision, append it verbatim to {LEDGER_FILE} as the next U-xx row before you "
            f"reply, then file it in its scico/ category file. Captain orchestrates: delegate all code to scico-agents. "
            f"Ledger: {rule_count(root)} rules.]")


def active_ledger_lines(text: str) -> tuple[list[str], int]:
    """The ledger without rows whose status says `superseded`: they no longer apply and only cost tokens."""
    kept, hidden = [], 0
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if RULE_ROW.match(line) and len(cells) >= 4 and cells[3].lower().startswith("superseded"):
            hidden += 1
        else:
            kept.append(line)
    return kept, hidden


def restore_banner(root: str, source: str) -> str:
    text = ledger(root)
    lines, hidden = active_ledger_lines(text)
    if hidden:
        lines.append(f"({hidden} superseded rows hidden: they no longer apply. The full ledger is in {LEDGER_FILE}.)")
    cut = len(lines) > LEDGER_LINES
    shown = "\n".join(lines[:LEDGER_LINES]) or "(the ledger is empty)"
    index = project_index(root)
    memory = ([
        "",
        f"## The project's decided truth ({INDEX_FILE}). Read the files it points to before you act on any rule; "
        "never rebuild a rule from the summary",
        index,
    ] if index else [])
    return "\n".join([
        f"SCICO MODE IS ON for this session (restored after {source or 'a restart'}). You are Captain.",
        CAPTAIN_CARD,
        "",
        f"## The user's rules ({LEDGER_FILE}, {rule_count(root)} rules; these override anything the summary says)",
        shown,
        f"...truncated at {LEDGER_LINES} lines: read {LEDGER_FILE} for the rest." if cut else "",
        *memory,
    ]).rstrip() + "\n"


# ---------- hooks ----------

def script_args(command: str) -> tuple[str, list[str]] | None:
    try:
        words = shlex.split(command)
    except ValueError:
        return None
    for i, w in enumerate(words):
        if SCRIPT_WORD.search(w) and i + 1 < len(words):
            return words[i + 1], words[i + 2:]
    return None


def watch(event: dict, root: str) -> str | None:
    if event.get("tool_name") != "Bash" or event.get("agent_id"):
        return None  # only the main chat (Captain) turns the mode on or off
    call = script_args(str((event.get("tool_input") or {}).get("command") or ""))
    session = session_key(event)
    if not call or call[0] not in ("on", "off") or not session:
        return None
    on = call[0] == "on"
    changed = set_mode(root, session, on)
    if on:
        return ("Scico mode is ON for this session and will survive compaction. "
                f"Record every rule the user states in {LEDGER_FILE}." if changed else "Scico mode was already ON.")
    return "Scico mode is OFF for this session." if changed else "Scico mode was already OFF."


def prompt(event: dict, root: str) -> str:
    session = session_key(event)
    if not session:
        return ""
    text = str(event.get("prompt") or "")
    if STOP_PROMPT.search(text):
        set_mode(root, session, False)
        return "[Scico mode is now OFF for this session. Drop the Captain role and say so.]"
    if START_PROMPT.search(text):
        set_mode(root, session, True)
    return reminder(root) if is_on(root, session) else ""


def session_start(event: dict, root: str) -> str:
    session = session_key(event)
    source = str(event.get("source") or "")
    if is_on(root, session):
        return restore_banner(root, source)
    if source in ("startup", "resume") and others_on(root, session):
        return (f"Scico mode was on in an earlier session of this project. It is off here until the user asks; "
                f"`/scico-mode` resumes it with the rules in {LEDGER_FILE}.")
    return ""


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else ""
    if command in ("watch", "prompt", "session-start"):
        try:
            event = json.load(sys.stdin)
            root = project_root(event)
            if command == "watch":
                message = watch(event, root)
                if message:
                    print(message, file=sys.stderr)
                    return 2
                return 0
            print(prompt(event, root) if command == "prompt" else session_start(event, root))
            return 0
        except Exception as e:  # a broken memory hook must never block the user's prompt
            print(f"Scico mode {command} error (not blocking): {e}", file=sys.stderr)
            return 1
    if command in ("on", "off"):
        print(f"Requested. The Scico hook confirms mode {command.upper()} in its next message; if none comes, the "
              "plugin's hooks are not running and the mode will NOT survive compaction. Tell the user.")
        return 0
    print(__doc__)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv))
