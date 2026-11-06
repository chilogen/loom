#!/bin/sh
# Install the loom command: link this repository's loom.py into a bin directory (default ~/.local/bin).
set -e
bin="${1:-$HOME/.local/bin}"
here="$(cd "$(dirname "$0")" && pwd -P)"
mkdir -p "$bin"
chmod +x "$here/loom.py"
ln -sf "$here/loom.py" "$bin/loom"
echo "Installed $bin/loom → $here/loom.py"
case ":$PATH:" in *":$bin:"*) ;; *) echo "Note: $bin is not in PATH" ;; esac
