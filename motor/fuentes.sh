#!/usr/bin/env bash
# Baja todas las fuentes en UNA corrida y espera el resultado. UN comando.
#   motor/fuentes.sh <etiqueta> "<nombre> <url> [inicio fin]" ["<nombre> <url>"] ...
# Imprime la tabla (qué bajó, resolución) y las URLs de cada mp4 y su hoja de cuadros.
tag=$1; shift; R=sGTA123777/zona-gta; cd "$(dirname "$0")/.."
source motor/comun.sh; sincronizar
{ echo "$tag"; for l in "$@"; do echo "$l"; done; } > jobs/fuentes.txt
subir "fuentes $tag" jobs/fuentes.txt && esperar_run fuentes.yml "$SHA" 25; [ "$RES" = success ] || { echo "FALLÓ: $RES"; errores_run "$RUN"; }
u=https://github.com/$R/releases/download/fu-$(echo "$tag" | tr -dc 'a-zA-Z0-9_-')
curl -sL "$u/fuentes.md" | grep '^|' | cut -c1-220
echo "mp4:  $u/<nombre>.mp4     hoja: $u/hoja_<nombre>.jpg"
