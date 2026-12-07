#!/usr/bin/env python3
"""Pre-recorta tomas 9:16 nítidas y las sube a la rama ref-videos. UN comando.

Uso:  python3 motor/tomas.py tomas.json [nombre ...]
tomas.json = {"dir": "p51", "fuentes": {"v1": "/ruta/v1.mp4"},
              "tomas": {"hook": ["v1", 49.6, 1180, 0, 900, 4]}}
  toma = [fuente, segundo, centro_x_px, y0, alto, duracion(opcional=4)]
Salida: /tmp/tomas/<dir>/hoja.jpg (hoja de cuadros) + URLs listas para job.json
"""
import json, os, subprocess, sys

cfg = json.load(open(sys.argv[1])); solo = sys.argv[2:]
d = cfg["dir"]; out = f"/tmp/tomas/{d}"; os.makedirs(out, exist_ok=True)
Q = "hqdn3d=1.5:1.5:4:4,cas=0.65"
for n, v in cfg["tomas"].items():
    if solo and n not in solo: continue
    s, t, cx, y0, h = v[:5]; dur = v[5] if len(v) > 5 else 4
    src = cfg["fuentes"][s]
    W = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                     "stream=width", "-of", "csv=p=0", src]).decode().split()[0])
    w = int(h * 9 / 16) // 2 * 2; h = h // 2 * 2; x = max(0, min(W - w, int(cx - w / 2)))
    vf = f"crop={w}:{h}:{x}:{y0},scale=1080:1920:flags=lanczos,{Q},setsar=1,fps=30,format=yuv420p"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-t", str(dur), "-i", src, "-vf", vf,
                    "-c:a", "aac", "-b:a", "160k", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                    f"{out}/{n}.mp4"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "1", "-i", f"{out}/{n}.mp4", "-frames:v", "1",
                    "-vf", f"scale=160:-1,drawtext=text={n}:fontcolor=yellow:fontsize=16:x=3:y=3",
                    f"{out}/p_{n}.jpg"], check=True)
ps = sorted(f for f in os.listdir(out) if f.startswith("p_"))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-pattern_type", "glob", "-i", f"{out}/p_*.jpg",
                "-vf", f"tile={len(ps)}x1", "-frames:v", "1", f"{out}/hoja.jpg"])
rv = "/tmp/rv"
if not os.path.isdir(rv):
    subprocess.run(["git", "-C", os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "worktree", "add", "-f", rv, "origin/ref-videos"], capture_output=True)
os.makedirs(f"{rv}/{d}", exist_ok=True)
subprocess.run(f"cp {out}/*.mp4 {rv}/{d}/ && cd {rv} && git add {d} && git commit -qm 'tomas {d}' "
               f"&& git push -q origin HEAD:ref-videos", shell=True)
print(f"hoja: {out}/hoja.jpg")
for n in cfg["tomas"]:
    print(f'"https://github.com/sGTA123777/zona-gta/raw/ref-videos/{d}/{n}.mp4"')
