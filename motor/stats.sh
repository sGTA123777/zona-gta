#!/usr/bin/env bash
# Vistas de los últimos Shorts del canal, gratis (yt-dlp en Actions). UN comando.
# Uso: motor/stats.sh [n=15]
n=${1:-15}; R=sGTA123777/zona-gta; tag=st$(date +%m%d%H%M); cd "$(dirname "$0")/.."
git pull -q --rebase || true
printf '%s\nprobar https://www.youtube.com/@ZONA_GTA99/shorts %s\n' "$tag" "$n" > jobs/twitch.txt
git add jobs/twitch.txt && git commit -qm "stats" && git push -q
sleep 60
for i in $(seq 1 20); do
  s=$(gh api "repos/$R/actions/workflows/twitch.yml/runs?per_page=1" -q '.workflow_runs[0].status')
  [ "$s" = completed ] && break; sleep 15
done
curl -sL "https://github.com/$R/releases/download/tw-$tag/twitch_log.md" | head -$((n+5)) | cut -c1-150
