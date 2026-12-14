---
description: Install Scico with two commands and check that its hooks are running.
---

# Install

{% code title="terminal" %}
```bash
npx @thehasnainizhar/scico-plugin
```
{% endcode %}

Or run the two commands yourself:

{% code title="terminal" %}
```bash
claude plugin marketplace add imhasnainizhar/hydro-plugin && claude plugin install scico@scico
```
{% endcode %}

Scico's hooks need **Python 3**. The `npx` installer installs the latest one for you if it's missing (on macOS it installs Homebrew first if needed). If that is not possible it stops with an error telling you to install Python first. To do it by hand, check with `python3 --version` (Windows: `python --version`).

{% tabs %}
{% tab title="macOS" %}
```bash
xcode-select --install
```
{% endtab %}
{% tab title="Windows" %}
```bash
winget install -e --id Python.Python.3.13
```
{% endtab %}
{% tab title="Ubuntu / Debian" %}
```bash
sudo apt install -y python3
```
{% endtab %}
{% tab title="Fedora" %}
```bash
sudo dnf install -y python3
```
{% endtab %}
{% endtabs %}

## Check that the hooks run

Start a session and type `/scico-mode`. The hook answers `Scico mode is ON for this session`. 
{% hint style="warning" %}
If that message never appears, the hooks are not running. Scico still works, but the mode and your rules will **not** survive compaction.
{% endhint %}

## Optional

- **Remote Control** makes Scico's notifications reach your phone.
- **Claude Design** is the default canvas for the design skills; Figma is used only if you ask. Authorize Figma with `/mcp` first.
