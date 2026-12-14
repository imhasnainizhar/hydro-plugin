# @thehasnainizhar/scico-plugin

```bash
npx @thehasnainizhar/scico-plugin
```

Runs the two commands that install the Scico plugin for Claude Code, after checking that `claude` exists. If Python 3 is missing it installs the latest one first (winget on Windows, Homebrew on macOS, set up first if missing, apt/dnf/pacman/zypper/apk on Linux; `sudo` may ask for your password). If Python can't be installed, it stops with an error telling you to install Python first. No dependencies.

| Option | Does |
|---|---|
| `seal` | after you edit Co-Chief's tests yourself, accept them (finds the plugin's `scico_arena.py` and runs `seal`; works only in your own terminal) |
| `--dry-run` | print the commands without running them |
| `--uninstall` | remove the plugin and its marketplace |
| `--help` | usage |

Published on npm as `@thehasnainizhar/scico-plugin`. Source: `setup/` in [imhasnainizhar/hydro-plugin](https://github.com/imhasnainizhar/hydro-plugin).
