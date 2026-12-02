# -*- coding: utf-8 -*-
"""Baja videos de YouTube en alta calidad desde la nube con Apify (sin la PC del usuario).
python motor/yt_apify.py jobs/yt.txt out
yt.txt: 1a línea = etiqueta; luego: <nombre> <url_youtube> [inicio fin] [calidad]
  inicio/fin en segundos o mm:ss -> recorta solo ese pedazo (Apify cobra el video completo por minuto)."""
import sys, os, json, subprocess, requests
TOKEN = os.environ["APIFY_TOKEN"]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
lines = [l.split() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
log = [f"# yt {lines[0][0]}\n"]
for p in lines[1:]:
    nombre, url = p[0], p[1]; ini = p[2] if len(p) > 3 else None; fin = p[3] if len(p) > 3 else None
    cal = p[4] if len(p) > 4 else "1080"
    r = requests.post("https://api.apify.com/v2/acts/solidcode~youtube-video-downloader/run-sync-get-dataset-items",
                      params={"token": TOKEN, "timeout": 1500}, json={"urls": [url], "quality": cal, "format": "video"}, timeout=1600)
    if not r.ok:
        log.append(f"## {nombre}: ERROR Apify {r.status_code} {r.text[:300]}"); continue
    it = (r.json() or [{}])[0]
    if it.get("status") not in (None, "success", "SUCCEEDED") or not it.get("downloadUrl"):
        log.append(f"## {nombre}: FALLÓ {json.dumps({k: it.get(k) for k in ('status','failureReason','failureDetail')}, ensure_ascii=False)}"); continue
    full = f"/tmp/{nombre}_full.mp4"
    subprocess.run(["curl", "-sSfL", "-o", full, it["downloadUrl"]], check=True)
    dst = f"{OUT}/{nombre}.mp4"
    if ini:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", ini, "-to", fin, "-i", full, "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", dst], check=True)
    else:
        os.replace(full, dst)
    wh = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration", "-of", "csv=p=0", dst], text=True).split()
    log.append(f"## {nombre}: OK {it.get('title')} | {it.get('quality')} | {' '.join(wh)} | {it.get('fileSizeBytes')} bytes | MB proxy {it.get('paidMegabytes')}")
open(f"{OUT}/yt_log.md", "w").write("\n".join(log)); print("\n".join(log))
