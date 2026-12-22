#!/usr/bin/env bash
# Prueba de GANCHOS antes de hacer el Short (10-dic-2026). Analytics mostró que solo el 45-56 % de la gente se queda
# en el primer segundo: el gancho es lo que más vistas cuesta. UN comando:
#   motor/gancho.sh <dir> <toma1> <toma2> [toma3]      (tomas ya cortadas con tomas.py en /tmp/tomas/<dir>/)
# Hace un clip de 2 s de cada toma, los sube y el juez (Gemini, 3 rondas con orden revuelto) dice cuál detiene más el dedo.
# Usa la ganadora como primera toma del montage y como "hook" del job.
set -e
d=$1; shift; R=sGTA123777/zona-gta; cd "$(dirname "$0")/.."
src=/tmp/tomas/$d; [ -d "$src" ] || { echo "no existe $src (corre antes motor/tomas.py)"; exit 1; }
for t in "$@"; do ffmpeg -loglevel error -y -t 2 -i "$src/$t.mp4" -an -c:v libx264 -crf 20 -preset veryfast "$src/g_$t.mp4"; done
# subir: rama ref-videos (como tomas.py); si no se puede, rama propia ganchos-<dir>
B=ref-videos; W=/tmp/rv
if [ ! -d $W/.git ] && [ ! -f $W/.git ]; then git worktree add -f $W origin/ref-videos >/dev/null 2>&1 || true; fi
if [ -e $W/.git ]; then
  mkdir -p $W/$d && cp $src/g_*.mp4 $W/$d/ && (cd $W && git add $d && git commit -qm "ganchos $d" && git pull -q --rebase origin ref-videos && git push -q origin HEAD:ref-videos) && SHA=$(git -C $W rev-parse HEAD) || W=""
else W=""; fi
if [ -z "$W" ]; then
  B=ganchos-$d; T=/tmp/gb_$d; rm -rf $T && mkdir -p $T/$d && cp $src/g_*.mp4 $T/$d/ && cd $T && git init -q && git checkout -q -b $B && git add . \
    && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "ganchos $d" && git push -q -f https://github.com/$R $B && SHA=$(git rev-parse HEAD); cd - >/dev/null
fi
tag=gancho$d$(date +%H%M)
{ echo "$tag"
  echo "Primeros 2 segundos (sin voz) de un Short de GTA en español. El espectador va deslizando el feed de Shorts: ¿cuál opción hace que MÁS gente deje de deslizar y se quede? Califica solo el poder de detener el dedo: movimiento, cara con emoción, conflicto, algo raro o impactante, nitidez. Lo lento, oscuro, lejano o de contexto pierde."
  for t in "$@"; do echo "https://github.com/$R/raw/$SHA/$d/g_$t.mp4"; done; } > jobs/juez.txt
source motor/comun.sh; sincronizar
antes=$(gh api "repos/$R/actions/workflows/juez.yml/runs?per_page=1" -q '.workflow_runs[0].id' 2>/dev/null)
git add jobs/juez.txt && git commit -qm "juez: $tag" && git push -q
sleep 40
for i in $(seq 1 30); do
  r=$(gh api "repos/$R/actions/workflows/juez.yml/runs?per_page=1" -q '.workflow_runs[0] | "\(.id) \(.status)"')
  [ "${r% *}" != "$antes" ] && [ "${r#* }" = completed ] && break; sleep 10
done
curl -sL "https://github.com/$R/releases/download/juez-$tag/juez.md" | head -12 | cut -c1-220
