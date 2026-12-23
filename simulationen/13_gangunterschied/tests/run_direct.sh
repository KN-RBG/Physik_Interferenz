#!/bin/bash
set -e
export MPLCONFIGDIR=/tmp/phys-mpl-if13direct2 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p /tmp/if13direct2-cache /tmp/if13direct2-fontcache
export XDG_CACHE_HOME=/tmp/if13direct2-cache
cat >/tmp/if13direct2-fonts.conf <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/share/fonts/truetype/dejavu</dir>
<dir>/usr/share/fonts/truetype/liberation2</dir>
<cachedir>/tmp/if13direct2-fontcache</cachedir>
<alias><family>sans-serif</family><prefer><family>DejaVu Sans</family></prefer></alias>
</fontconfig>
XML
export FONTCONFIG_FILE=/tmp/if13direct2-fonts.conf
export XAUTHORITY=/tmp/if13direct2-xauth DISPLAY=127.0.0.1:226
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :226 -screen 0 1650x950x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-interferenz/13/tests/direct-xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-interferenz/13/gangunterschied.py > kapitel-interferenz/13/tests/direct-app.log 2>&1 & app=$!
trap 'kill "$app" "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  kill -0 "$app" 2>/dev/null || { cat kapitel-interferenz/13/tests/direct-app.log; exit 1; }
  if xwininfo -root -tree | grep -q 'Gangunterschied zweier Punktquellen'; then
    sleep 2
    python -c 'from PIL import ImageGrab;ImageGrab.grab(bbox=(0,0,1280,800)).save("kapitel-interferenz/13/tests/IF13_Direktstart.png")'
    echo "PASS: Python-Einstiegspunkt gestartet, reales Tk-Fenster vorhanden, Screenshot erfasst." > kapitel-interferenz/13/tests/direct-start.log
    test ! -s kapitel-interferenz/13/tests/direct-app.log
    exit 0
  fi
  sleep 1
done
exit 1
