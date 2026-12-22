#!/usr/bin/env bash
# Hace un Short completo en la nube y lo deja revisado. UN comando.
# Uso: motor/hacer_short.sh <id>    (jobs/<id>/job.json ya escrito)
# Salida: /tmp/short_<id>.mp4, /tmp/hoja_<id>.jpg y el resumen de la revisión. Si falla, imprime el error real.
id=$1; cd "$(dirname "$0")/.." || exit 1; source motor/comun.sh
[ -f "jobs/$id/job.json" ] || { echo "No existe jobs/$id/job.json"; exit 1; }
python3 motor/validar_job.py "$id" || exit 1
sincronizar; echo "$id $(date +%s)" > jobs/actual.txt
subir "short $id" "jobs/$id" jobs/actual.txt || exit 1
esperar_run short.yml "$SHA" 35
u=https://github.com/$R/releases/download/short-$id
if [ "$RES" != success ]; then echo "FALLÓ (run $RUN: $RES)"; errores_run "$RUN"; curl -sfL "$u/preparacion.md" | head -20 | cut -c1-220; exit 1; fi
echo "run: $RUN $RES"; curl -sfL "$u/preparacion.md" | grep -vE '^\|---|^$' | cut -c1-200
curl -sfL -o "/tmp/short_$id.mp4" "$u/short.mp4" || { echo "No se pudo bajar el video"; exit 1; }
ffmpeg -loglevel error -y -i "/tmp/short_$id.mp4" -vf "fps=1,scale=110:-1,tile=20x1" -frames:v 1 "/tmp/hoja_$id.jpg"
echo "dur: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "/tmp/short_$id.mp4")s"
curl -sfL "$u/revision.md" | grep -v "^$" | head -24 | cut -c1-260
echo "video: /tmp/short_$id.mp4   hoja: /tmp/hoja_$id.jpg"
