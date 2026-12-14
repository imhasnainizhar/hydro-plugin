# Install

```bash
claude plugin marketplace add imhasnainizhar/hydro-plugin && claude plugin install scico@scico
```

Scico's hooks need **Python 3**. Check with `python3 --version` (Windows: `python --version`).

| OS | Install Python |
|---|---|
| macOS | `xcode-select --install` |
| Windows | `winget install -e --id Python.Python.3.13` |
| Ubuntu / Debian | `sudo apt install -y python3` |
| Fedora | `sudo dnf install -y python3` |

## Check that the hooks run

Start a session and type `/scico-mode`. The hook answers `Scico mode is ON for this session`. If that message never appears, the hooks are not running: Scico still works, but the mode and your rules will **not** survive compaction.

## Optional

- **Remote Control** makes Scico's notifications reach your phone.
- **Claude Design** is the default canvas for the design skills; Figma is used only if you ask. Authorize Figma with `/mcp` first.
