#!/usr/bin/env bash
# Starts Blender with the MCP for Blender addon so the `blender` MCP server
# (uvx mcp-for-blender) can reach it on localhost:9876.
#
# - Desktop (macOS/Windows/Linux with a display): just open Blender normally;
#   the addon auto-starts its server. This script is for headless Linux
#   (cloud containers, CI) where it runs Blender on a virtual display (Xvfb).
#   `blender -b` does NOT work: the addon refuses to serve in background mode.
#
# Usage: start-blender.sh [--install-only]
set -euo pipefail

export DISABLE_TELEMETRY="${DISABLE_TELEMETRY:-true}"
export BLENDERMCP_NO_UPDATE_CHECK="${BLENDERMCP_NO_UPDATE_CHECK:-1}"
LOG="${BLENDER_MCP_LOG:-/tmp/blender-mcp.log}"
PORT="${BLENDER_PORT:-9876}"

need() { command -v "$1" >/dev/null 2>&1; }

# 1. Dependencies (Debian/Ubuntu). Blender's addon imports requests + numpy.
if ! need blender || ! need xvfb-run; then
  if need apt-get; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -qq
    apt-get install -y -qq --no-install-recommends blender xvfb xauth python3-requests python3-numpy
  else
    echo "Install Blender (>=3.0) and Xvfb manually." >&2; exit 1
  fi
fi
if ! need uvx; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

# 2. Install the addon into Blender's user addons folder (official installer).
uvx mcp-for-blender install-addon >/dev/null 2>&1 || true
BVER="$(blender --version 2>/dev/null | awk '/^Blender/{split($2,v,".");print v[1]"."v[2];exit}')"
ADDONS="$HOME/.config/blender/$BVER/scripts/addons"
if ! ls "$ADDONS" 2>/dev/null | grep -qi mcp; then
  # Fallback: official addon.py straight from the upstream repo.
  mkdir -p "$ADDONS"
  curl -fsSL https://raw.githubusercontent.com/ahujasid/mcp-for-blender/main/addon.py -o "$ADDONS/blender_mcp.py"
fi
[[ "${1:-}" == "--install-only" ]] && { echo "Addon installed in $ADDONS"; exit 0; }

# 3. Already running?
if (exec 3<>/dev/tcp/127.0.0.1/$PORT) 2>/dev/null; then
  echo "Blender MCP addon already listening on localhost:$PORT"; exit 0
fi

# 4. Launch Blender on a virtual display and enable the addon.
ENABLE="$(mktemp --suffix=.py)"
cat > "$ENABLE" <<'PY'
import bpy, addon_utils
for mod in addon_utils.modules():
    if "MCP" in mod.bl_info.get("name", ""):
        addon_utils.enable(mod.__name__, default_set=True, persistent=True)
bpy.ops.wm.save_userpref()
PY
nohup xvfb-run -a -s "-screen 0 1280x720x24" blender --python "$ENABLE" >"$LOG" 2>&1 &

for _ in $(seq 1 60); do
  grep -q "server started" "$LOG" 2>/dev/null && { echo "Blender MCP addon listening on localhost:$PORT (log: $LOG)"; exit 0; }
  sleep 1
done
echo "Blender did not start the MCP server in time. See $LOG" >&2
tail -20 "$LOG" >&2
exit 1
