# Funciones compartidas por los scripts (22-dic-2026). Uso: source motor/comun.sh
R=${R:-sGTA123777/zona-gta}
# Solo se baja main: "git pull" normal traía todas las ramas (4 GB) y se quedaba colgado minutos.
sincronizar() { git config remote.origin.fetch "+refs/heads/main:refs/remotes/origin/main"; timeout 90 git pull -q --rebase --autostash origin main || { git rebase --abort 2>/dev/null; echo "AVISO: no se pudo sincronizar con main" >&2; return 1; }; }
# subir "<mensaje>" <archivos...>: commit y push; si alguien subió antes, sincroniza y reintenta. Deja el commit en $SHA.
subir() { local m=$1; shift; git add -- "$@"; git diff --cached --quiet || git commit -qm "$m"
  for i in 1 2 3 4; do git push -q origin HEAD:main 2>/dev/null && { SHA=$(git rev-parse HEAD); return 0; }; sincronizar; sleep $((i*3)); done; echo "ERROR: no se pudo subir" >&2; return 1; }
# esperar_run <workflow.yml> <sha> [minutos]: espera la corrida de ESE commit (antes se tomaba la última y podía ser la de otra tarea). Deja RUN y RES.
esperar_run() { local fin=$((SECONDS + ${3:-35}*60)); RUN=; RES=
  while [ $SECONDS -lt $fin ]; do sleep 12; read -r RUN est RES < <(gh api "repos/$R/actions/workflows/$1/runs?head_sha=$2&per_page=1" -q '.workflow_runs[0]|"\(.id) \(.status) \(.conclusion)"' 2>/dev/null)
    [ "$est" = completed ] && return 0; done; RES="se acabó el tiempo"; return 1; }
errores_run() { gh api "repos/$R/actions/runs/$1/jobs" -q '.jobs[].id' | while read -r j; do gh api "repos/$R/actions/jobs/$j/logs" 2>/dev/null; done | grep -iE "error|falló|BORROSAS|BAJA:|NO SE PUD|No se pudo" | cut -c30-260 | tail -8; }
