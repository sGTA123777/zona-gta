#!/usr/bin/env bash
# Baja videos de YouTube GRATIS con la PC de Pulines (clipping/pc: lee jobs/descargas.txt en main cada 10 min
# y sube cada uno al release "descargas" como <id>.mp4). Solo sirve si su PC está prendida.
#   motor/pc_bajar.sh <url_youtube> [url ...]
# Espera hasta 15 min. Imprime "OK <url_mp4>" por cada video que llegó y "NO <url>" por los que no (usa vidiq_video_upload para esos).
R=sGTA123777/zona-gta; cd "$(dirname "$0")/.."
D=https://github.com/$R/releases/download/descargas
id() { echo "$1" | sed -E 's#.*(youtu\.be/|v=|shorts/)([A-Za-z0-9_-]{11}).*#\2#'; }
git pull -q --rebase || true
falta=0
for u in "$@"; do
  curl -sfL -r 0-0 -o /dev/null "$D/$(id "$u").mp4" && continue
  grep -qxF "$u" jobs/descargas.txt 2>/dev/null || { echo "$u" >> jobs/descargas.txt; falta=1; }
done
[ $falta = 1 ] && git add jobs/descargas.txt && git commit -qm "descargas: pedir a la PC" && { git push -q || { git pull -q --rebase && git push -q; }; }
for i in $(seq 1 30); do
  listo=1; for u in "$@"; do curl -sfL -r 0-0 -o /dev/null "$D/$(id "$u").mp4" || listo=0; done
  [ $listo = 1 ] && break; sleep 30
done
for u in "$@"; do f="$D/$(id "$u").mp4"; curl -sfL -r 0-0 -o /dev/null "$f" && echo "OK $f" || echo "NO $u"; done
