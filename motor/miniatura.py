#!/usr/bin/env python3
"""Escoge el mejor cuadro de un Short y lo pone de miniatura (API oficial thumbnails.set).
jobs/miniatura.txt: líneas "videoId|release_id_o_url[|segundo[|TITULAR[|opciones]]]".
  - segundo opcional = forzar ese cuadro.
  - TITULAR opcional (10-dic): miniatura DISEÑADA con motor/mini_diseno.py (texto grande, *palabra* en amarillo).
    Para el titular usa un video LIMPIO (la toma original de ref-videos/tomas-*, sin los subtítulos del Short).
  - opciones: las de mini_diseno.py (pos=abajo, luz=1.25, zoom=1.15, flecha=x:y, circulo=x:y:r).
Puntaje: nitidez real x brillo medio x color (evita cuadros oscuros, borrosos o grises)."""
import os, subprocess, sys, requests
import numpy as np

def frame(mp4, t, w=540, h=960):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1",
                        "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(h, w, 3).astype(float) if len(r) == w * h * 3 else None

def puntaje(a):
    g = a.mean(2)
    u = np.repeat(np.repeat(g.reshape(240, 4, 135, 4).mean(axis=(1, 3)), 4, 0), 4, 1)
    nit = np.abs(g - u).mean() / (g.std() + 1e-6)
    luz = 1 - abs(g.mean() - 125) / 125
    sat = (a.max(2) - a.min(2)).mean() / 255
    return nit * max(luz, 0.05) * (0.5 + sat)

tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]
for l in open("jobs/miniatura.txt"):
    p = [x.strip() for x in l.split("|")]
    if len(p) < 2: continue
    vid, rel = p[0], p[1]
    mp4 = f"/tmp/{rel}.mp4"
    url = rel if rel.startswith("http") else f"https://github.com/sGTA123777/zona-gta/releases/download/short-{rel}/short.mp4"
    mp4 = f"/tmp/{vid}.mp4"
    subprocess.run(["curl", "-sL", "-o", mp4, url])
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4]))
    if len(p) > 2 and p[2]:
        t = float(p[2])
    else:  # buscar en el primer 70 % (el gancho), cada 0.25 s
        c = [(puntaje(f), t) for t in np.arange(0.3, dur * 0.7, 0.25) if (f := frame(mp4, t)) is not None]
        t = max(c)[1]
    out = f"/tmp/mini_{vid}.jpg"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1",
                    "-vf", "scale=1080:1920", "-q:v", "2", out], check=True)
    if len(p) > 3 and p[3]:   # miniatura diseñada (titular + contraste + flecha/círculo)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from mini_diseno import disenar
        disenar(out, out, p[3], p[4] if len(p) > 4 else "")
    r = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                      headers={"Authorization": "Bearer " + tok, "Content-Type": "image/jpeg"},
                      data=open(out, "rb").read(), timeout=60)
    print(("OK" if r.status_code == 200 else f"ERROR {r.status_code} {r.text[:200]}"), vid, f"t={t:.2f}s")
    try:   # casillas de Studio (IA sí, promoción pagada no, para niños no): motor/ajustes.py
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from ajustes import ajustar
        ajustar(vid, tok)
    except Exception as e:
        print("ajustes: falló", vid, e)
    os.makedirs("out", exist_ok=True); subprocess.run(["cp", out, "out/"])
