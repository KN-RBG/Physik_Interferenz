#!/bin/bash
set -e
cd "$(dirname "$0")/../../.."
mkdir -p /tmp/if10-entry-x /tmp/if10-cache /tmp/if10-mpl /tmp/if10-fontcache
export XDG_CACHE_HOME=/tmp/if10-cache MPLCONFIGDIR=/tmp/if10-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/if10-entry-x/Xauthority DISPLAY=127.0.0.1:286 FONTCONFIG_FILE="$PWD/kapitel-interferenz/10/tests/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY";cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :286 -screen 0 1366x768x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > /tmp/if10-entry-x/xvfb.log 2>&1 & xp=$!
trap 'kill "$app" "$xp" 2>/dev/null || true' EXIT
sleep 2
python kapitel-interferenz/10/dispersion.py >/tmp/if10-entry-x/app.log 2>&1 & app=$!
for i in {1..15};do
 if xwininfo -root -tree 2>/dev/null | grep -q 'Dispersion am Prisma'; then
   xwininfo -root -tree | grep 'Dispersion am Prisma'; kill -0 "$app"; echo 'PASS: standalone .py entry point opens its actual Tk window.'; exit 0
 fi
 sleep 1
done
cat /tmp/if10-entry-x/app.log
exit 1
