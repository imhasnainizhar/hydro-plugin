#!/usr/bin/env node
"use strict";
const { spawnSync } = require("node:child_process");

const MARKETPLACE_REPO = "imhasnainizhar/hydro-plugin";
const MARKETPLACE = "scico";
const PLUGIN = "scico";
const args = process.argv.slice(2);
const has = (f) => args.includes(f);

const HELP = `Usage: npx @thehasnainizhar/scico-plugin [options]

Installs the Scico plugin for Claude Code:
  claude plugin marketplace add ${MARKETPLACE_REPO}
  claude plugin install ${PLUGIN}@${MARKETPLACE}

Options:
  --uninstall   remove the plugin and its marketplace
  --dry-run     print the commands without running them
  --help        show this help`;

function has_cmd(cmd, probe) {
  const r = spawnSync(cmd, probe, { stdio: "ignore", shell: process.platform === "win32" });
  return r.status === 0;
}

function run(cmd, cmdArgs, dry) {
  console.log(`$ ${cmd} ${cmdArgs.join(" ")}`);
  if (dry) return 0;
  return spawnSync(cmd, cmdArgs, { stdio: "inherit", shell: process.platform === "win32" }).status ?? 1;
}

function pythonHint() {
  const hints = {
    darwin: "xcode-select --install",
    win32: "winget install -e --id Python.Python.3.13",
    linux: "sudo apt install -y python3   (Fedora: sudo dnf install -y python3)",
  };
  return hints[process.platform] || "install Python 3 from python.org";
}

function main() {
  if (has("--help") || has("-h")) return console.log(HELP);
  const dry = has("--dry-run");

  if (!dry && !has_cmd("claude", ["--version"])) {
    console.error("Claude Code (`claude`) was not found on your PATH. Install it first: https://claude.com/claude-code");
    process.exit(1);
  }
  if (!has_cmd("python3", ["--version"]) && !has_cmd("python", ["--version"])) {
    console.warn(`Warning: Python 3 not found. Scico's hooks need it. Install with: ${pythonHint()}`);
  }

  if (has("--uninstall")) {
    run("claude", ["plugin", "uninstall", `${PLUGIN}@${MARKETPLACE}`], dry);
    process.exit(run("claude", ["plugin", "marketplace", "remove", MARKETPLACE], dry));
  }

  if (run("claude", ["plugin", "marketplace", "add", MARKETPLACE_REPO], dry) !== 0) process.exit(1);
  if (run("claude", ["plugin", "install", `${PLUGIN}@${MARKETPLACE}`], dry) !== 0) process.exit(1);
  console.log(dry ? "\nDry run: nothing was installed." : "\nScico installed. Start Claude Code and type /scico-mode.");
}

main();
