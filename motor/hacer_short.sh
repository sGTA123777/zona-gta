#!/usr/bin/env bash
# Hace un Short completo y lo deja revisado. UN comando.
# Uso: motor/hacer_short.sh <id>    (jobs/<id>/job.json ya escrito)
# Salida: /tmp/short_<id>.mp4, /tmp/hoja_<id>.jpg y el resumen de revision.md
set -e
id=$1; R=sGTA123777/zona-gta; cd "$(dirname "$0")/.."
git pull -q --rebase || true
echo "$id $(date +%s)" > jobs/actual.txt
git add "jobs/$id" jobs/actual.txt && git commit -qm "short $id" && git push -q
sleep 60
for i in $(seq 1 40); do
  s=$(gh api "repos/$R/actions/workflows/short.yml/runs?per_page=1" -q '.workflow_runs[0].status+" "+.workflow_runs[0].conclusion')
  case "$s" in completed*) break;; esac; sleep 20
done
echo "run: $s"
[ "$s" = "completed success" ] || { gh run view "$(gh api "repos/$R/actions/workflows/short.yml/runs?per_page=1" -q '.workflow_runs[0].id')" -R $R --log-failed | tail -15 | cut -c60-260; exit 1; }
u=https://github.com/$R/releases/download/short-$id
curl -sL -o "/tmp/short_$id.mp4" "$u/short.mp4"
ffmpeg -loglevel error -y -i "/tmp/short_$id.mp4" -vf "fps=1,scale=110:-1,tile=20x1" -frames:v 1 "/tmp/hoja_$id.jpg"
echo "dur: $(ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/short_$id.mp4)s"
curl -sL "$u/revision.md" | grep -iE "gancho|hook|retenc|coheren|calidad|IA|100k|problema" | head -12 | cut -c1-180
echo "video: /tmp/short_$id.mp4   hoja: /tmp/hoja_$id.jpg"
