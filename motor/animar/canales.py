# 21-dic: buscar modelos CC0 descargables de buena calidad en Sketchfab para el Titanic (y personajes) + hoja de miniaturas
import os, requests, io
from PIL import Image, ImageDraw
os.makedirs("out", exist_ok=True)
Q = ["titanic", "rms titanic", "ocean liner", "iceberg", "ship wheel", "ship bridge interior", "sailor character", "captain character", "low poly character rigged", "cartoon man rigged"]
out, thumbs = [], []
for q in Q:
    r = requests.get("https://api.sketchfab.com/v3/search", params={"type": "models", "q": q, "license": "cc0", "downloadable": "true", "count": 8, "sort_by": "-likeCount"}, timeout=60).json()
    out.append(f"## {q}")
    for m in r.get("results", [])[:6]:
        n = len(thumbs); tb = sorted(m.get("thumbnails", {}).get("images", []), key=lambda x: abs(x.get("width", 0) - 256))
        out.append(f"[{n}] {m['name'][:60]} | uid {m['uid']} | caras {m.get('faceCount')} | likes {m.get('likeCount')} | anim {m.get('animationCount')} | {m.get('viewerUrl')}")
        try:
            im = Image.open(io.BytesIO(requests.get(tb[0]["url"], timeout=60).content)).convert("RGB").resize((256, 144)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 60, 22), fill=(0, 0, 0)); d.text((4, 4), f"{n} {q[:6]}", fill=(255, 255, 0)); thumbs.append(im)
        except Exception: thumbs.append(Image.new("RGB", (256, 144)))
open("out/estudio.md", "w").write("\n".join(out))
cols = 8; rows = (len(thumbs) + cols - 1) // cols; S = Image.new("RGB", (cols * 256, rows * 144))
for i, t in enumerate(thumbs): S.paste(t, ((i % cols) * 256, (i // cols) * 144))
S.save("out/miniaturas.jpg", quality=85)
