#!/usr/bin/env bash
# Baja todas las fuentes en UNA corrida y espera el resultado. UN comando.
#   motor/fuentes.sh <etiqueta> "<nombre> <url> [inicio fin]" ["<nombre> <url>"] ...
# Imprime la tabla (qué bajó, resolución) y las URLs de cada mp4 y su hoja de cuadros.
set -e
tag=$1; shift; R=sGTA123777/zona-gta; cd "$(dirname "$0")/.."
git pull -q --rebase || true
{ echo "$tag"; for l in "$@"; do echo "$l"; done; } > jobs/fuentes.txt
antes=$(gh api "repos/$R/actions/workflows/fuentes.yml/runs?per_page=1" -q '.workflow_runs[0].id' 2>/dev/null || echo 0)
git add jobs/fuentes.txt && git commit -qm "fuentes $tag" && git push -q
sleep 45
for i in $(seq 1 80); do
  r=$(gh api "repos/$R/actions/workflows/fuentes.yml/runs?per_page=1" -q '.workflow_runs[0] | "\(.id) \(.status)"')
  [ "${r% *}" != "$antes" ] && [ "${r#* }" = completed ] && break; sleep 15
done
u=https://github.com/$R/releases/download/fu-$(echo "$tag" | tr -dc 'a-zA-Z0-9_-')
curl -sL "$u/fuentes.md" | grep '^|' | cut -c1-220
echo "mp4:  $u/<nombre>.mp4     hoja: $u/hoja_<nombre>.jpg"
