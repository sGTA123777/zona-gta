#!/usr/bin/env bash
# Hace un Short completo y lo deja revisado. UN comando.
# Uso: motor/hacer_short.sh <id>    (jobs/<id>/job.json ya escrito; con "brutas"/"tomas"/"gancho"/"voz" hace TODO en una corrida)
# Salida: /tmp/short_<id>.mp4, /tmp/hoja_<id>.jpg y el resumen de revision.md
set -e
id=$1; R=sGTA123777/zona-gta; cd "$(dirname "$0")/.."
git pull -q --rebase || true
echo "$id $(date +%s)" > jobs/actual.txt
antes=$(gh api "repos/$R/actions/workflows/short.yml/runs?per_page=1" -q '.workflow_runs[0].id' 2>/dev/null || echo 0)
git add "jobs/$id" jobs/actual.txt && git commit -qm "short $id" && git push -q
sleep 60
for i in $(seq 1 90); do   # hasta ~30 min (con fuentes, voz y Demucs la corrida completa tarda ~12-20)
  r=$(gh api "repos/$R/actions/workflows/short.yml/runs?per_page=1" -q '.workflow_runs[0] | "\(.id) \(.status) \(.conclusion)"')
  set -- $r; s="$2 $3"
  [ "$1" != "$antes" ] && [ "$2" = completed ] && break; sleep 20
done
echo "run: $s"
u=https://github.com/$R/releases/download/short-$id
curl -sfL "$u/preparacion.md" | grep -vE '^\|---|^$' | cut -c1-200 || true   # fuentes, tomas borrosas, gancho ganador, voz
[ "$s" = "completed success" ] || { gh run view "$(gh api "repos/$R/actions/workflows/short.yml/runs?per_page=1" -q '.workflow_runs[0].id')" -R $R --log-failed | tail -15 | cut -c60-260; exit 1; }
curl -sL -o "/tmp/short_$id.mp4" "$u/short.mp4"
ffmpeg -loglevel error -y -i "/tmp/short_$id.mp4" -vf "fps=1,scale=110:-1,tile=20x1" -frames:v 1 "/tmp/hoja_$id.jpg"
echo "dur: $(ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/short_$id.mp4)s"
curl -sL "$u/revision.md" | grep -iE "gancho|hook|retenc|coheren|calidad|IA|100k|problema|veredicto|puntaje|falta" | head -16 | cut -c1-180
echo "video: /tmp/short_$id.mp4   hoja: /tmp/hoja_$id.jpg"
