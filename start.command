#!/bin/bash
set -e
cd "$(dirname "$0")"
# Prefer an existing Node installation. VS Code's runtime also works without Python.
if command -v node >/dev/null 2>&1; then exec node ./start.js "$@"; fi
for app in '/Applications/Visual Studio Code.app' "$HOME/Applications/Visual Studio Code.app"; do
  for binary in Code Electron; do
    runtime="$app/Contents/MacOS/$binary"
    if [ -x "$runtime" ]; then export ELECTRON_RUN_AS_NODE=1; exec "$runtime" ./start.js "$@"; fi
  done
done
if [ -x '/Applications/ChatGPT.app/Contents/Resources/node' ]; then exec '/Applications/ChatGPT.app/Contents/Resources/node' ./start.js "$@"; fi
if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; assert sys.version_info >= (3, 9)' >/dev/null 2>&1; then exec python3 ./start.py "$@"; fi
printf '\nNo compatible runtime found. Install VS Code in Applications, or Node.js, then retry.\n'
read -r -p 'Press Enter to close.'
