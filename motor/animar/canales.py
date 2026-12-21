# 20-dic: qué temas de Shorts 3D "cómo funciona / qué pasa si" SÍ tienen vistas (últimos 90 días)
import os, requests, datetime, re
from PIL import Image
H = {"Authorization": "Bearer " + requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
     "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]}
os.makedirs("out", exist_ok=True)
desde = (datetime.datetime.utcnow() - datetime.timedelta(days=90)).strftime("%Y-%m-%dT00:00:00Z")
Q = ["what happens if 3d animation", "how it works 3d animation", "what if 3d animation shorts", "inside 3d animation", "zack d films",
     "how does it work animation", "3d animation explained", "what happens inside", "what would happen if", "stupy doo",
     "satisfying 3d animation how", "engineering animation shorts", "qué pasaría si animación 3d", "cómo funciona animación", "body 3d animation what happens",
     "airplane what happens if", "car crash 3d animation", "elevator 3d animation", "toilet how it works animation", "submarine 3d animation"]
ids = {}
for q in Q:
    r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "snippet", "q": q, "type": "video", "videoDuration": "short",
        "maxResults": 25, "order": "viewCount", "publishedAfter": desde}, timeout=30).json()
    for it in r.get("items", []): ids[it["id"]["videoId"]] = q
L = list(ids); vids = []
for k in range(0, len(L), 50):
    r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, params={"part": "snippet,statistics,contentDetails", "id": ",".join(L[k:k + 50])}, timeout=30).json()
    vids += r.get("items", [])
ch = list({v["snippet"]["channelId"] for v in vids}); subs = {}
for k in range(0, len(ch), 50):
    r = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=H, params={"part": "statistics", "id": ",".join(ch[k:k + 50])}, timeout=30).json()
    for c in r.get("items", []): subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
fil = []
for v in vids:
    vw = int(v["statistics"].get("viewCount", 0)); s = subs.get(v["snippet"]["channelId"], 0)
    fil.append((vw, round(vw / max(s, 1000), 1), s, v["snippet"]["channelTitle"], v["snippet"]["title"][:90], v["id"], v["snippet"]["publishedAt"][:10], ids[v["id"]]))
fil.sort(reverse=True)
out = ["vistas | vistas/subs | subs | canal | título | link | fecha | búsqueda"]
out += [f"{a:,} | x{b} | {c:,} | {d} | {e} | https://youtube.com/shorts/{f} | {g} | {h}" for a, b, c, d, e, f, g, h in fil[:150]]
open("out/estudio.md", "w").write("\n".join(out))
Image.new("RGB", (10, 10)).save("out/miniaturas.jpg")
