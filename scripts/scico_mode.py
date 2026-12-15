#!/usr/bin/env python3
"""Scico mode memory: the session stays in Scico mode, with the user's rules, across compaction.

  on             Captain runs it when Scico mode starts from a chat request (the hook records it)
  off            Captain runs it on "stop scico" (the hook records it)
  guard          PreToolUse hook: while the mode is on, the main chat (Captain) only leads: it runs no command but
                 `MODE` and `CONSENSUS on|status`, reads and writes only its own notes (`.scico/`, `scico/`, `rules/`),
                 never searches the web, and may not spawn an opus or fable agent without `COMPLEX: <why>` in the brief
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
CAPTAIN CARD. Enough to carry on; the whole workflow is the scico-mode skill (one file). Re-invoke it only if
this card is not enough.
- Steps: 1 talk, 2 tests (Arbiter), 3 build, 4 suite once, 5 review (reviewers+gray-hunter in one turn, fixes in one shot, affected tests only), 6 comments (done in 5),
  7 consensus only after /scico-consensus, 8 ship (a PR per feature by open-pr, then pamper-pr; never merge),
  9 done. The step you are in is in .scico/state.md.
- The user talks in steps 1-2 and gets the result in step 9. In between, only an emergency interrupts them.
- You lead and never execute: no command (only MODE, CONSENSUS on|status), no reading of code, no web, no edits outside
  .scico/, scico/, rules/. A hook blocks it. Hand the whole subtask, not the single command, to one scico-agent
  (run-checks for any bundle of checks and git reads) or one explorer question, and take a short report.
- Spawn every independent agent in one turn. Sonnet by default; opus only for really complex work, with COMPLEX: <why>.
- Small tasks: slices of about 10 turns, never one giant task; split opus work, keep only the complex core on opus.
- Tests: only ones that catch a named bug (no cap, no quota); a bug found later gets one red-first regression test from Arbiter; cached runner, only what depends on the change. Every agent is spawned fresh.
- Ledger first: append each rule the user states, verbatim, to .scico/rules.md before you reply.
- A new or changed rule: update it in scico/business/, then a fresh Arbiter rewrites its tests (step 2, that rule only).
- A test that looks wrong: a fresh Arbiter judges the test-change request; only Arbiter changes tests.
- Resume from .scico/state.md; never restart the talk."""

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


# ---------- Captain's boundary ----------

CAPTAIN_DIRS = (".scico", "scico", "rules")
READ_TOOLS = {"Read", "Grep", "Glob"}
WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
WEB_TOOLS = {"WebSearch", "WebFetch"}
SPAWN_TOOLS = {"Agent", "Task"}
SHELL_OPERATORS = re.compile(r"[;&|<>`\n]|\$\(")
HELPERS = re.compile(r"scico_(mode|consensus)(\.py)?$")
HELPER_ARGS = {"scico_mode": {"on", "off"}, "scico_consensus": {"on", "status"}}
BIG_MODELS = re.compile(r"opus|fable", re.I)

HAND_OVER = ("Captain leads and never executes. Give the whole subtask this call belongs to to a scico-agent "
             "(sonnet; a `run-checks` brief covers any bundle of checks and git reads) and ask for a short report; "
             "put every independent subtask in the same turn. ")


def _inside(root: str, path: str, cwd: str) -> bool:
    full = os.path.realpath(path if os.path.isabs(path) else os.path.join(cwd, path))
    base = os.path.realpath(root)
    return any(full == os.path.join(base, d) or full.startswith(os.path.join(base, d) + os.sep) for d in CAPTAIN_DIRS)


def _plugin_skills(path: str, cwd: str) -> bool:
    plugin = os.environ.get("CLAUDE_PLUGIN_ROOT")
    full = os.path.realpath(path if os.path.isabs(path) else os.path.join(cwd, path))
    return bool(plugin) and full.startswith(os.path.join(os.path.realpath(plugin), "skills") + os.sep)


def helper_call(command: str) -> bool:
    """True for exactly `[python3] .../scico_mode.py on|off` or `.../scico_consensus.py on|status [flags]`."""
    if SHELL_OPERATORS.search(command):
        return False
    try:
        words = shlex.split(command)
    except ValueError:
        return False
    for i, w in enumerate(words):
        m = HELPERS.search(w)
        if m and all(re.fullmatch(r"python3?(\.\d+)?", x) for x in words[:i]):
            return i + 1 < len(words) and words[i + 1] in HELPER_ARGS["scico_" + m.group(1)]
    return False


def guard(event: dict, root: str) -> str | None:
    """Deny text when the main chat, in Scico mode, does something only an agent should do. None allows it."""
    if event.get("agent_id") or not is_on(root, session_key(event)):
        return None
    tool = str(event.get("tool_name") or "")
    data = event.get("tool_input") or {}
    cwd = str(event.get("cwd") or root)
    if tool == "Bash":
        if helper_call(str(data.get("command") or "")):
            return None
        return ("Scico: " + HAND_OVER + "A search is an `explorer`. Your only commands are `MODE on|off` and "
                "`CONSENSUS on|status`.")
    if tool in READ_TOOLS:
        path = data.get("file_path") or data.get("path") or ""
        if path and (_inside(root, path, cwd) or _plugin_skills(path, cwd)):
            return None
        return ("Scico: Captain reads only its own notes (.scico/, scico/, rules/) and the plugin's skills. Ask "
                "`explorer` what you need to know, as one question with a short answer, or put the reading inside "
                "the brief of the scico-agent that needs it.")
    if tool in WRITE_TOOLS:
        path = data.get("file_path") or data.get("notebook_path") or ""
        home_claude = os.path.join(os.path.expanduser("~"), ".claude")
        if path and (_inside(root, path, cwd) or os.path.realpath(path).startswith(home_claude + os.sep)):
            return None
        return "Scico: Captain writes only its own notes (.scico/, scico/, rules/). Code, config and tests go to a scico-agent."
    if tool in WEB_TOOLS:
        return "Scico: web research is `explorer`'s. Spawn it with the question and ask for the conclusion and links."
    if tool in SPAWN_TOOLS:
        model = str(data.get("model") or "")
        if BIG_MODELS.search(model) and "COMPLEX:" not in str(data.get("prompt") or ""):
            return ("Scico: opus is for really complex work only (concurrency, security or auth, money, crypto, "
                    "unsafe code, live-data migration, subtle invariants). Write `COMPLEX: <why>` in the brief, or "
                    "leave the model at sonnet.")
    return None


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
    if command in ("watch", "prompt", "session-start", "guard"):
        try:
            event = json.load(sys.stdin)
            root = project_root(event)
            if command == "guard":
                reason = guard(event, root)
                if reason:
                    print(reason, file=sys.stderr)
                    return 2
                return 0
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
