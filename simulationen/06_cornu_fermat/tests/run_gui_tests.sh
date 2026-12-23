#!/bin/bash
set -e
cd "$(dirname "$0")/../../.."
mkdir -p /tmp/if06-x /tmp/if06-cache /tmp/if06-mpl /tmp/if06-fontcache
export XDG_CACHE_HOME=/tmp/if06-cache MPLCONFIGDIR=/tmp/if06-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/if06-x/Xauthority DISPLAY=127.0.0.1:246 FONTCONFIG_FILE="$PWD/kapitel-interferenz/06/tests/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :246 -screen 0 1920x1080x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-interferenz/06/tests/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-interferenz/06/tests/test_gui.py > kapitel-interferenz/06/tests/gui-tests.log 2>&1
