# 21-dic: demanda real por tema (Shorts de los últimos 2 años): vistas del top 5 y cuántos pasan de 1M
import os, requests, datetime
from PIL import Image
H = {"Authorization": "Bearer " + requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
     "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]}
os.makedirs("out", exist_ok=True); desde = (datetime.datetime.utcnow() - datetime.timedelta(days=730)).strftime("%Y-%m-%dT00:00:00Z")
T = ["why train wheels are cone shaped", "why bridges have gaps expansion joints", "why airplane windows are round", "why manhole covers are round",
     "skyscraper tuned mass damper", "why power lines sag", "why pipelines have loops", "why railroad tracks have gaps", "why soda cans have concave bottom",
     "why roads have grooves", "why planes don't fly over the pacific", "why ships have bulbous bow", "why tires are black", "why the titanic sank animation",
     "why concrete has rebar", "why dams are curved", "why chimneys are tall", "why cars crumple crash zone", "why train tracks have rocks ballast",
     "why skyscrapers don't fall", "why elevators have counterweight", "why planes dump fuel", "why oil rigs float", "why tunnels are round",
     "what if you fell into a black hole", "what if a plane door opened mid flight", "what if you swallowed gum", "what happens to your body in space",
     "what if you fell into lava", "what if the moon disappeared", "what happens inside a nuclear reactor", "how a submarine dives", "how bulletproof glass works",
     "how a parachute works", "how a toilet works animation", "how a lock works animation", "how a zipper works", "how a seatbelt works",
     "why he built a road that hums", "engineer genius solution animation", "why he dug a hole animation story", "why this bridge collapsed animation"]
rows = []
for q in T:
    r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "snippet", "q": q, "type": "video", "videoDuration": "short",
        "maxResults": 15, "order": "viewCount", "publishedAfter": desde}, timeout=30).json()
    ids = [i["id"]["videoId"] for i in r.get("items", [])]
    if not ids: rows.append((0, 0, 0, q, "")); continue
    v = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, params={"part": "snippet,statistics", "id": ",".join(ids)}, timeout=30).json().get("items", [])
    vs = sorted([(int(x["statistics"].get("viewCount", 0)), x["snippet"]["channelTitle"], x["snippet"]["title"][:70], x["id"]) for x in v], reverse=True)
    top5 = sum(a for a, *_ in vs[:5]); m1 = sum(1 for a, *_ in vs if a >= 1_000_000)
    best = " ; ".join(f"{a:,} {c}: {t} (youtube.com/shorts/{i})" for a, c, t, i in vs[:3])
    rows.append((top5, m1, vs[0][0] if vs else 0, q, best))
rows.sort(reverse=True)
out = ["vistas top5 | videos 1M+ (de 15) | mejor | tema | los 3 mejores"] + [f"{a:,} | {b} | {c:,} | {q} | {s}" for a, b, c, q, s in rows]
open("out/estudio.md", "w").write("\n".join(out)); Image.new("RGB", (10, 10)).save("out/miniaturas.jpg")
