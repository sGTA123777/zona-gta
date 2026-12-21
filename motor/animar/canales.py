# 21-dic: referencias reales (Wikimedia Commons) para el video del panadero del Titanic
import os, requests, io, time
from PIL import Image, ImageDraw
os.makedirs("out", exist_ok=True); H = {"User-Agent": "ZonaHistoriaRef/1.0 (https://github.com/sGTA123777/zona-gta)"}
Q = ["Charles Joughin", "RMS Titanic Southampton 1912", "RMS Olympic stern propellers", "Olympic poop deck stern", "Titanic boat deck lifeboats", "Olympic promenade deck deck chairs",
     "Titanic lifejacket cork", "RMS Olympic starboard side", "Edwardian baker chef uniform 1910", "Titanic survivors collapsible lifeboat Carpathia"]
out, th = [], []
for q in Q:
    r = requests.get("https://commons.wikimedia.org/w/api.php", headers=H, params={"action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 6, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 640, "format": "json"}, timeout=60).json()
    out.append("## " + q)
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 9)):
        ii = p["imageinfo"][0]; n = len(th); out.append(f"[{n}] {p['title']} | {ii.get('extmetadata', {}).get('LicenseShortName', {}).get('value')} | {ii['descriptionurl']}")
        try: im = Image.open(io.BytesIO(requests.get(ii["thumburl"], headers=H, timeout=60).content)).convert("RGB"); im.thumbnail((380, 285))
        except Exception as e: im = Image.new("RGB", (380, 285)); out.append(repr(e)[:80])
        c = Image.new("RGB", (380, 285), (30, 30, 30)); c.paste(im, ((380 - im.width) // 2, (285 - im.height) // 2)); d = ImageDraw.Draw(c); d.rectangle((0, 0, 34, 16), fill=(0, 0, 0)); d.text((4, 2), str(n), fill=(255, 255, 0)); th.append(c); time.sleep(.6)
open("out/estudio.md", "w").write("\n".join(out)); R = (len(th) + 5) // 6; S = Image.new("RGB", (6 * 380, R * 285))
for i, t in enumerate(th): S.paste(t, (i % 6 * 380, i // 6 * 285))
S.save("out/miniaturas.jpg", quality=88)
