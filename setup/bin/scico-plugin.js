#!/usr/bin/env node
"use strict";
const { spawnSync } = require("node:child_process");
const { existsSync, mkdirSync, readFileSync, realpathSync, writeFileSync } = require("node:fs");
const { homedir } = require("node:os");
const { dirname, join, sep } = require("node:path");

const MARKETPLACE_REPO = "imhasnainizhar/hydro-plugin";
const MARKETPLACE = "scico";
const PLUGIN = "scico";
const args = process.argv.slice(2);
const has = (f) => args.includes(f);

const HELP = `Usage: npx @thehasnainizhar/scico-plugin [options]

Installs the Scico plugin for Claude Code:
  claude plugin marketplace add ${MARKETPLACE_REPO}
  claude plugin install ${PLUGIN}@${MARKETPLACE}

Commands:
  seal          after you edit Arbiter's tests yourself, accept them (run in your own terminal)
  compact [N]   auto-compact at about N tokens (default 300000): sets env.CLAUDE_CODE_AUTO_COMPACT_WINDOW in
                ~/.claude/settings.json and prints the change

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

function has_python3() {
  for (const cmd of ["python3", "python"]) {
    const r = spawnSync(cmd, ["--version"], { encoding: "utf8", shell: process.platform === "win32" });
    if (r.status === 0 && /^Python 3\./.test((r.stdout || r.stderr || "").trim())) return true;
  }
  return false;
}

function latestWingetPython() {
  const r = spawnSync("winget", ["search", "Python.Python.3", "--source", "winget"], { encoding: "utf8", shell: true });
  const minors = [...(r.stdout || "").matchAll(/Python\.Python\.3\.(\d+)/g)].map((m) => Number(m[1]));
  return `Python.Python.3.${minors.length ? Math.max(...minors) : 13}`;
}

const BREW_PATHS = ["/opt/homebrew/bin/brew", "/usr/local/bin/brew"];
const BREW_INSTALL = 'NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"';

function findBrew() {
  if (has_cmd("brew", ["--version"])) return "brew";
  return BREW_PATHS.find((p) => existsSync(p)) || null;
}

function pythonInstallCommands() {
  const root = typeof process.getuid === "function" && process.getuid() === 0;
  const sudo = (c) => (root ? c : ["sudo", ...c]);
  if (process.platform === "win32") {
    if (!has_cmd("winget", ["--version"])) return null;
    const id = latestWingetPython();
    return [["winget", "install", "-e", "--id", id, "--accept-package-agreements", "--accept-source-agreements"]];
  }
  if (process.platform === "darwin") {
    const brew = findBrew();
    if (brew) return [[brew, "install", "python"]];
    console.log("Homebrew not found, installing it first (official installer from brew.sh).");
    return [["/bin/bash", "-c", BREW_INSTALL], [BREW_PATHS[0], "install", "python"]];
  }
  const managers = [
    ["apt-get", ["apt-get", "install", "-y", "python3"]],
    ["dnf", ["dnf", "install", "-y", "python3"]],
    ["pacman", ["pacman", "-S", "--noconfirm", "python"]],
    ["zypper", ["zypper", "--non-interactive", "install", "python3"]],
    ["apk", ["apk", "add", "python3"]],
  ];
  for (const [probe, cmd] of managers) if (has_cmd(probe, ["--version"])) return [sudo(cmd)];
  return null;
}

function failNoPython(reason) {
  console.error(`\nERROR: Python 3 is required and is not installed. ${reason}
Please install Python 3 first, then run this command again:
  https://www.python.org/downloads/`);
  process.exit(1);
}

function ensurePython(dry) {
  if (has_python3()) return;
  console.log("Python 3 not found. Scico's hooks need it, installing the latest from your system package manager.");
  const cmds = pythonInstallCommands();
  if (!cmds) failNoPython("I could not find a package manager to install it with.");
  let status = 0;
  for (const cmd of cmds) {
    const brewFallback = cmd[0] === BREW_PATHS[0] && !dry && !existsSync(cmd[0]) && existsSync(BREW_PATHS[1]);
    status = run(brewFallback ? BREW_PATHS[1] : cmd[0], cmd.slice(1), dry);
    if (status !== 0) break;
  }
  if (status !== 0) failNoPython("The automatic Python install failed.");
  if (!dry) console.log("Python installed. If `python3 --version` is not found yet, open a new terminal so PATH refreshes.");
}

function staleMarketplaces() {
  const r = spawnSync("claude", ["plugin", "marketplace", "list"], { encoding: "utf8", shell: process.platform === "win32" });
  if (r.status !== 0) return [];
  const stale = [];
  let name = null;
  for (const line of (r.stdout || "").split("\n")) {
    const head = line.match(/^\s*\S\s+(\S+)\s*$/);
    if (head && !/^Source:/.test(line.trim())) name = head[1];
    const src = line.match(/Source:\s*GitHub \(([^)]+)\)/i);
    if (src && name && src[1].toLowerCase() === MARKETPLACE_REPO.toLowerCase() && name !== MARKETPLACE) stale.push(name);
  }
  return stale;
}

function removeStaleMarketplaces(dry) {
  for (const name of staleMarketplaces()) {
    console.log(`Found an old registration of this repo as '${name}' (from before the rename to '${MARKETPLACE}'). Removing it.`);
    run("claude", ["plugin", "marketplace", "remove", name], dry);
  }
}

function findArenaScript() {
  const plugins = join(homedir(), ".claude", "plugins");
  let registry;
  try { registry = JSON.parse(readFileSync(join(plugins, "installed_plugins.json"), "utf8")); } catch { return null; }
  const installs = (registry.plugins || {})[`${PLUGIN}@${MARKETPLACE}`] || [];
  const root = realpathSync(plugins);
  for (const install of installs) {
    try {
      const dir = realpathSync(install.installPath);
      const script = realpathSync(join(dir, "scripts", "scico_arena.py"));
      if (dir.startsWith(root + sep) && script.startsWith(dir + sep)) return script;
    } catch {}
  }
  return null;
}

function seal() {
  const script = findArenaScript();
  if (!script) {
    console.error("Scico is not installed (no scico@scico entry in ~/.claude/plugins/installed_plugins.json). Run: npx @thehasnainizhar/scico-plugin");
    process.exit(1);
  }
  const py = has_cmd("python3", ["--version"]) ? "python3" : "python";
  process.exit(spawnSync(py, [script, "seal"], { stdio: "inherit", shell: process.platform === "win32" }).status ?? 1);
}

function compact() {
  const tokens = Number(args[1] || 300000);
  if (!Number.isInteger(tokens) || tokens < 100000) {
    console.error("compact: give a whole number of tokens, at least 100000 (for example 300000).");
    process.exit(1);
  }
  const file = join(homedir(), ".claude", "settings.json");
  let settings = {};
  if (existsSync(file)) {
    try { settings = JSON.parse(readFileSync(file, "utf8")); } catch {
      console.error(`compact: ${file} is not valid JSON, so I left it alone. Fix it, or add this yourself:\n  "env": { "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "${tokens}" }`);
      process.exit(1);
    }
  }
  const before = (settings.env || {}).CLAUDE_CODE_AUTO_COMPACT_WINDOW;
  settings.env = { ...(settings.env || {}), CLAUDE_CODE_AUTO_COMPACT_WINDOW: String(tokens) };
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, JSON.stringify(settings, null, 2) + "\n");
  console.log(`${file}: env.CLAUDE_CODE_AUTO_COMPACT_WINDOW ${before === undefined ? "added as" : `${before} ->`} ${tokens}. Restart Claude Code to apply it.`);
}

function main() {
  if (has("--help") || has("-h")) return console.log(HELP);
  if (args[0] === "seal") return seal();
  if (args[0] === "compact") return compact();
  const dry = has("--dry-run");

  if (!dry && !has_cmd("claude", ["--version"])) {
    console.error("Claude Code (`claude`) was not found on your PATH. Install it first: https://claude.com/claude-code");
    process.exit(1);
  }
  ensurePython(dry);

  if (has("--uninstall")) {
    run("claude", ["plugin", "uninstall", `${PLUGIN}@${MARKETPLACE}`], dry);
    process.exit(run("claude", ["plugin", "marketplace", "remove", MARKETPLACE], dry));
  }

  removeStaleMarketplaces(dry);
  if (run("claude", ["plugin", "marketplace", "add", MARKETPLACE_REPO], dry) !== 0) process.exit(1);
  if (run("claude", ["plugin", "install", `${PLUGIN}@${MARKETPLACE}`], dry) !== 0) process.exit(1);
  console.log(dry ? "\nDry run: nothing was installed." : "\nScico installed. Start Claude Code and type /scico-mode.");
}

main();
