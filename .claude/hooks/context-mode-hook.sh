#!/usr/bin/env bash
# Runs the context-mode hook (mksglu/context-mode) for Claude Code.
# context-mode needs Node >= 24.15, so it gets its own Node 24 runtime in a cache folder.
# --install (used by SessionStart) installs that runtime once if it is missing.
# The hook fails open: if the runtime is not there, it exits 0 and changes nothing.
VER=2.2.6
DIR="${CONTEXT_MODE_RUNTIME:-${XDG_CACHE_HOME:-$HOME/.cache}/context-mode-runtime-$VER}"
NODE="$DIR/node_modules/node/bin/node"
HOOK="$DIR/node_modules/context-mode/hook.mjs"

if [ "$1" = "--install" ] && { [ ! -x "$NODE" ] || [ ! -f "$HOOK" ]; }; then
  npm install --prefix "$DIR" --no-audit --no-fund --silent "node@24" "context-mode@$VER" </dev/null >/dev/null 2>&1
fi

if [ -x "$NODE" ] && [ -f "$HOOK" ]; then
  exec "$NODE" "$HOOK" --agent claude-code
fi
cat >/dev/null
exit 0
