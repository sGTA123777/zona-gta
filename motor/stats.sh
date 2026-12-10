#!/usr/bin/env bash
# Vistas REALES de los últimos Shorts del canal (API oficial vía el workflow "canal"), gratis. UN comando.
# Uso: motor/stats.sh [n=15]
# Antes usaba yt-dlp (twitch.yml "probar"), pero YouTube dejó de darle las vistas: salían "NA".
n=${1:-15}; R=sGTA123777/zona-gta; cd "$(dirname "$0")/.."
git pull -q --rebase || true
antes=$(gh api "repos/$R/actions/workflows/canal.yml/runs?per_page=1" -q '.workflow_runs[0].id' 2>/dev/null)
date '+%Y-%m-%d %H:%M' > jobs/canal.txt
git add jobs/canal.txt && git commit -qm "stats" && git push -q
sleep 30
for i in $(seq 1 20); do
  r=$(gh api "repos/$R/actions/workflows/canal.yml/runs?per_page=1" -q '.workflow_runs[0] | "\(.id) \(.status)"')
  [ "${r% *}" != "$antes" ] && [ "${r#* }" = completed ] && break; sleep 10
done
git pull -q --rebase || true
head -$((n+3)) jobs/canal_stats.md | cut -c1-170
