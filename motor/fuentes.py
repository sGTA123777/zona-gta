# -*- coding: utf-8 -*-
"""Baja TODAS las fuentes de un Short en UNA corrida (11-dic-2026: antes eran 6-8 corridas una por una).
Por cada video prueba, en orden, hasta que uno sirva:
  1) link directo (mp4 de releases/raw de GitHub, storage de vidIQ, file://) con curl
  2) yt-dlp con varios clientes (YouTube, Twitch, X, TikTok...)
  3) Apify (solo YouTube, si hay APIFY_TOKEN)
Los videos se bajan en paralelo.

Uso:  python motor/fuentes.py jobs/fuentes.txt out
fuentes.txt: 1a línea = etiqueta; luego  <nombre> <url> [inicio fin]   (inicio/fin en segundos o mm:ss)
Salida en out/: <nombre>.mp4, hoja_<nombre>.jpg (1 cuadro por segundo con el segundo marcado) y fuentes.md
También se usa como librería: from fuentes import bajar, hoja
"""
import os, sys, subprocess, json, tempfile
from concurrent.futures import ThreadPoolExecutor

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CLIENTES = ["default", "mweb", "tv", "web_safari", "android_vr"]


def _run(cmd, t=900):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t)


def info(f):
    r = _run(f'ffprobe -v error -select_streams v:0 -show_entries stream=width,height:format=duration -of json "{f}"', 60)
    try:
        j = json.loads(r.stdout); s = j["streams"][0]
        return int(s["width"]), int(s["height"]), float(j["format"]["duration"])
    except Exception:
        return 0, 0, 0.0


def _directo(url):
    return (url.startswith("file://") or os.path.exists(url) or url.endswith(".mp4") or "/releases/download/" in url
            or "/raw/" in url or "storage.googleapis.com" in url or "raw.githubusercontent.com" in url)


def _recortar(src, dst, ini, fin):
    r = _run(f'ffmpeg -v error -y -ss {ini} -to {fin} -i "{src}" -c:v libx264 -crf 16 -preset veryfast -c:a aac -b:a 192k "{dst}"')
    return r.returncode == 0


def bajar(nombre, url, out, ini=None, fin=None):
    """Devuelve dict(nombre, url, ok, metodo, w, h, dur, error)."""
    os.makedirs(out, exist_ok=True)
    dst = f"{out}/{nombre}.mp4"; errores = []
    tmp = tempfile.mkdtemp(prefix=f"fu_{nombre}_"); bruto = f"{tmp}/bruto.mp4"
    res = dict(nombre=nombre, url=url, ok=False, metodo="", w=0, h=0, dur=0.0, error="")

    def listo(metodo, f):
        if ini and fin and metodo != "yt-dlp":
            if not _recortar(f, dst, ini, fin): return False
        else:
            os.replace(f, dst)
        w, h, d = info(dst)
        if not w: return False
        res.update(ok=True, metodo=metodo, w=w, h=h, dur=round(d, 1)); return True

    # 1) link directo
    if _directo(url):
        src = url[7:] if url.startswith("file://") else url
        if os.path.exists(src):
            subprocess.run(["cp", src, bruto])
            if listo("local", bruto): return res
        else:
            r = _run(f'curl -sSfL --retry 3 -o "{bruto}" "{url}"')
            if r.returncode == 0 and listo("directo", bruto): return res
            errores.append("directo: " + r.stderr[-150:])
    # 2) yt-dlp con varios clientes
    sec = f'--download-sections "*{ini}-{fin}" --force-keyframes-at-cuts' if ini and fin else ""
    yt = "youtube.com" in url or "youtu.be" in url
    for cli in (CLIENTES if yt else ["-"]):
        ea = f'--extractor-args "youtube:player_client={cli}"' if yt else ""
        r = _run(f'yt-dlp -q --no-playlist {ea} {sec} -f "bv*[height<=2160]+ba/b" --merge-output-format mp4 -o "{tmp}/y.%(ext)s" "{url}"')
        hechos = [f for f in os.listdir(tmp) if f.startswith("y.")]
        if r.returncode == 0 and hechos:
            if listo("yt-dlp" + (f" ({cli})" if yt else ""), f"{tmp}/{hechos[0]}"): return res
        errores.append(f"yt-dlp {cli}: " + (r.stderr.strip().splitlines() or ["?"])[-1][:150])
        for f in hechos: os.remove(f"{tmp}/{f}")
    # 3) Apify (YouTube)
    if yt and os.environ.get("APIFY_TOKEN"):
        lst = f"{tmp}/yt.txt"; ao = f"{tmp}/apify"
        open(lst, "w").write(f"fu\n{nombre} {url}" + (f" {ini} {fin}" if ini and fin else "") + "\n")
        r = _run(f'python "{os.path.dirname(os.path.abspath(__file__))}/yt_apify.py" "{lst}" "{ao}"', 1200)
        f = f"{ao}/{nombre}.mp4"
        if os.path.exists(f):
            w, h, d = info(f)
            if w:
                os.replace(f, dst); res.update(ok=True, metodo="apify", w=w, h=h, dur=round(d, 1)); return res
        errores.append("apify: " + (r.stdout + r.stderr)[-200:].replace("\n", " "))
    res["error"] = " | ".join(errores)[-600:]
    return res


def hoja(video, salida, maximo=40):
    """Hoja de cuadros: 1 por segundo (o menos si es largo), con el segundo marcado en amarillo."""
    w, h, d = info(video)
    paso = max(1, int(d // maximo) + (1 if d % maximo else 0)) if d > maximo else 1
    txt = f"drawtext=fontfile={FONT}:text=%{{eif\\:t\\:d}}:x=4:y=4:fontsize=20:fontcolor=yellow:box=1:boxcolor=black"
    base = f"fps=1/{paso},scale=200:-2"
    cols = 8
    n = max(1, int(d // paso)); filas = max(1, -(-n // cols))
    r = _run(f'ffmpeg -v error -y -i "{video}" -vf "{base},{txt},tile={cols}x{filas}" -frames:v 1 "{salida}"', 300)
    if r.returncode:
        _run(f'ffmpeg -v error -y -i "{video}" -vf "{base},tile={cols}x{filas}" -frames:v 1 "{salida}"', 300)
    return paso


def fila_md(r):
    if r["ok"]:
        nit = "OK 1080p+" if min(r["w"], r["h"]) >= 1080 else "BAJA (<1080p)"
        return f"| {r['nombre']} | OK | {r['metodo']} | {r['w']}x{r['h']} | {r['dur']} s | {nit} |"
    return f"| {r['nombre']} | FALLÓ | - | - | - | {r["error"][-350:]} |"


if __name__ == "__main__":
    L = [l.split() for l in open(sys.argv[1], encoding="utf-8") if l.strip() and not l.startswith("#")]
    out = sys.argv[2]; tag = L[0][0]
    pedidos = [(p[0], p[1], p[2] if len(p) > 3 else None, p[3] if len(p) > 3 else None) for p in L[1:]]
    with ThreadPoolExecutor(4) as ex:
        R = list(ex.map(lambda a: bajar(a[0], a[1], out, a[2], a[3]), pedidos))
    for r in R:
        if r["ok"]: r["paso"] = hoja(f"{out}/{r['nombre']}.mp4", f"{out}/hoja_{r['nombre']}.jpg")
    md = [f"# Fuentes {tag}", "", "| nombre | estado | cómo | resolución | duración | nota |", "|---|---|---|---|---|---|"] + [fila_md(r) for r in R]
    md += ["", "Hojas: hoja_<nombre>.jpg (el número amarillo es el segundo del video)."]
    open(f"{out}/fuentes.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))
