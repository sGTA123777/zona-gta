#!/usr/bin/env bash
# Vistas REALES de los últimos Shorts del canal (API oficial vía el workflow "canal"), gratis. UN comando.
# Uso: motor/stats.sh [n=15]
# Antes usaba yt-dlp (twitch.yml "probar"), pero YouTube dejó de darle las vistas: salían "NA".
n=${1:-15}; R=sGTA123777/zona-gta; cd "$(dirname "$0")/.."
source motor/comun.sh; sincronizar
date '+%Y-%m-%d %H:%M' > jobs/canal.txt
subir "stats" jobs/canal.txt && esperar_run canal.yml "$SHA" 8; sincronizar
head -$((n+3)) jobs/canal_stats.md | cut -c1-170
