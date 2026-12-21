# 21-dic: demanda de "historias reales animadas" (formato tipo Visión Sports) en español e inglés
import os, requests, datetime
from PIL import Image
H = {"Authorization": "Bearer " + requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
     "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]}
os.makedirs("out", exist_ok=True); desde = (datetime.datetime.utcnow() - datetime.timedelta(days=365)).strftime("%Y-%m-%dT00:00:00Z")
T = ["sobrevivió titanic historia animada", "mujer cayó de un avión y sobrevivió", "sobrevivió a dos bombas atómicas", "mineros atrapados historia animada",
     "historia real animada 3d", "la historia de canelo animada", "historia de messi animada 3d", "historia de un boxeador animada",
     "survived titanic story animation", "survived plane crash story animation", "true story animation shorts", "heist story animation",
     "vision sports", "historia del futbol animada", "el robo más grande de la historia animado", "náufrago sobrevivió historia",
     "apollo 13 animation", "chernobyl animation story", "la historia de pablo escobar animada", "historia de un piloto animada"]
rows = []
for q in T:
    r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "snippet", "q": q, "type": "video", "videoDuration": "short",
        "maxResults": 15, "order": "viewCount", "publishedAfter": desde}, timeout=30).json()
    ids = [i["id"]["videoId"] for i in r.get("items", [])]
    if not ids: rows.append((0, 0, q, "")); continue
    v = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, params={"part": "snippet,statistics", "id": ",".join(ids)}, timeout=30).json().get("items", [])
    vs = sorted([(int(x["statistics"].get("viewCount", 0)), x["snippet"]["channelTitle"], x["snippet"]["title"][:65], x["id"]) for x in v], reverse=True)
    rows.append((sum(a for a, *_ in vs[:5]), sum(1 for a, *_ in vs if a >= 1e6), q, " ; ".join(f"{a:,} {c}: {t}" for a, c, t, i in vs[:3])))
rows.sort(reverse=True)
open("out/estudio.md", "w").write("\n".join(f"{a:,} | {b} | {q} | {s}" for a, b, q, s in rows)); Image.new("RGB", (10, 10)).save("out/miniaturas.jpg")
