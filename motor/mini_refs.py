#!/usr/bin/env python3
"""Referencias de miniaturas: los Shorts de GTA MÁS VISTOS de YouTube en general (no lo que le sale a Pulines),
de siempre y del último mes, en varios idiomas. Baja sus miniaturas y arma hojas para estudiarlas.
Uso (en Actions, con el token de YouTube):  python3 motor/mini_refs.py  -> out/refs_*.jpg + out/refs.md
"""
import os, io, sys, datetime as dt, requests
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from radar import token, get, videos

AHORA = dt.datetime.now(dt.timezone.utc)
Q = [("gta 6", None, None), ("gta 5", None, None), ("gta", None, None), ("gta san andreas", None, None),
     ("gta 6", "es", "MX"), ("gta 5", "es", "MX"), ("gta", "es", "ES"), ("gta 6", "pt", "BR"), ("gta 6", "en", "US"),
     ("gta 6", "hi", "IN"), ("gta shorts", None, None), ("gta 6 detalles", "es", "MX"), ("gta 6 details", "en", "US")]
os.makedirs("out", exist_ok=True)
H = token(); vis = {}
for q, lang, reg in Q:
    for ventana in (None, 30):          # de siempre y último mes
        p = dict(part="snippet", type="video", q=q, videoDuration="short", order="viewCount", maxResults=50)
        if lang: p["relevanceLanguage"] = lang
        if reg: p["regionCode"] = reg
        if ventana: p["publishedAfter"] = (AHORA - dt.timedelta(days=ventana)).strftime("%Y-%m-%dT%H:%M:%SZ")
        for it in get(H, "search", **p).get("items", []):
            vis.setdefault(it["id"]["videoId"], "mes" if ventana else "siempre")
if not vis:   # sin cuota de search.list: el buscador de YouTube vía yt-dlp (trae vistas en los resultados)
    import subprocess, json
    for q, _, _ in Q:
        for u in (f"ytsearch60:{q} #shorts", f"https://www.youtube.com/results?search_query={q.replace(' ', '+')}+%23shorts&sp=CAM%253D"):
            r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", "--playlist-end", "60", u], capture_output=True, text=True, timeout=180)
            try:
                for e in (json.loads(r.stdout) or {}).get("entries", []) or []:
                    if e and e.get("id"): vis.setdefault(e["id"], "ytdlp")
            except Exception as ex: print("yt-dlp", q, ex)
    print("sin API: candidatos por yt-dlp", len(vis))
V = [v for v in videos(H, list(vis)).values() if (v["dur"] or 0) <= 180 and "gta" in (v["titulo"] + v["canal"]).lower()]
V.sort(key=lambda v: -v["vistas"])
top = V[:72]
fnt = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Anton-Regular.ttf"), 26)
md = ["# Shorts de GTA más vistos (YouTube en general) — " + AHORA.strftime("%Y-%m-%d"), "",
      "n | vistas | canal | título | link"]
tiles = []
for n, v in enumerate(top):
    img = None
    for k in ("oardefault", "oar2", "maxresdefault", "hqdefault"):
        r = requests.get(f"https://i.ytimg.com/vi/{v['id']}/{k}.jpg", timeout=20)
        if r.ok and len(r.content) > 3000:
            img = Image.open(io.BytesIO(r.content)).convert("RGB"); break
    if img is None: continue
    # todas a 270x480 (vertical), las horizontales se centran
    t = Image.new("RGB", (270, 480), (20, 20, 20)); img.thumbnail((270, 480)); t.paste(img, ((270 - img.width) // 2, (480 - img.height) // 2))
    d = ImageDraw.Draw(t); lab = f"{n} · {v['vistas'] / 1e6:.1f}M"
    d.rectangle([0, 0, 270, 34], fill=(0, 0, 0)); d.text((6, 2), lab, font=fnt, fill=(255, 230, 0))
    tiles.append(t)
    md.append(f"{n} | {v['vistas']:,} | {v['canal']} | {v['titulo']} | https://youtube.com/shorts/{v['id']}")
for h in range(0, len(tiles), 24):
    hoja = Image.new("RGB", (270 * 8, 480 * 3))
    for i, t in enumerate(tiles[h:h + 24]): hoja.paste(t, ((i % 8) * 270, (i // 8) * 480))
    hoja.save(f"out/refs_{h // 24}.jpg", quality=85)
open("out/refs.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md[:40]))
