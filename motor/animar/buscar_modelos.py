# Busca modelos 3D profesionales en Sketchfab (búsqueda pública) y revisa cuáles están en Objaverse
# (se bajan gratis desde Hugging Face con HF_TOKEN). Sale out/candidatos.json + out/hoja_*.jpg con miniaturas.
import os, json, gzip, io, requests
from PIL import Image, ImageDraw
os.makedirs("out", exist_ok=True)
Q = [x.strip() for x in open("jobs/modelos.txt").read().splitlines() if x.strip()]
HF = {"Authorization": "Bearer " + os.environ.get("HF_TOKEN", "").strip()}
r = requests.get("https://huggingface.co/datasets/allenai/objaverse/resolve/main/object-paths.json.gz", headers=HF, timeout=300)
paths = json.loads(gzip.decompress(r.content)) if r.ok else {}; print("objaverse", len(paths), r.status_code)
todo = []
for q in Q:
    seen = set()
    for url in [f"https://api.sketchfab.com/v3/search?type=models&q={q}&downloadable=true&count=24&sort_by=-likeCount",
                f"https://api.sketchfab.com/v3/search?type=models&q={q}&count=24&sort_by=-likeCount"]:
        try: res = requests.get(url, timeout=60).json().get("results", [])
        except Exception as e: print("err", q, e); res = []
        for m in res:
            if m["uid"] in seen: continue
            seen.add(m["uid"]); th = sorted(m.get("thumbnails", {}).get("images", []), key=lambda i: -i.get("width", 0))
            todo.append({"q": q, "uid": m["uid"], "name": m["name"], "lic": (m.get("license") or {}).get("label", ""), "faces": m.get("faceCount"),
                         "likes": m.get("likeCount"), "down": m.get("isDownloadable"), "objaverse": paths.get(m["uid"]),
                         "thumb": next((i["url"] for i in th if i.get("width", 0) <= 640), th[0]["url"] if th else None), "url": m.get("viewerUrl")})
    print(q, len(seen), sum(1 for t in todo if t["q"] == q and t["objaverse"]))
json.dump(todo, open("out/candidatos.json", "w"), indent=1)
for q in Q:
    c = [t for t in todo if t["q"] == q and t["thumb"]][:24]
    hoja = Image.new("RGB", (6 * 320, 4 * 230), "white"); d = ImageDraw.Draw(hoja)
    for k, t in enumerate(c):
        try: im = Image.open(io.BytesIO(requests.get(t["thumb"], timeout=60).content)).convert("RGB"); im.thumbnail((320, 200))
        except Exception: continue
        x, y = (k % 6) * 320, (k // 6) * 230; hoja.paste(im, (x, y))
        d.text((x + 3, y + 202), f"{k} {'OBJ' if t['objaverse'] else '---'} {t['lic'][:12]} {t['faces'] or 0}", fill="black")
        t["k"] = k
    hoja.save(f"out/hoja_{q.replace(' ', '_')}.jpg", quality=80)
json.dump(todo, open("out/candidatos.json", "w"), indent=1)
