# Mide cuánto se ve un tema en Shorts con la API oficial de YouTube (solo lee). jobs/demanda.txt: una búsqueda por línea "idioma|búsqueda".
import os, json, requests, re
t = requests.post("https://oauth2.googleapis.com/token", data=dict(client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"], refresh_token=os.environ["YT_REFRESH_TOKEN"], grant_type="refresh_token"), timeout=60).json()
H = {"Authorization": "Bearer " + t["access_token"]}; A = "https://www.googleapis.com/youtube/v3/"; os.makedirs("out", exist_ok=True); R = []
def seg(d): m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or ""); return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
for l in open("jobs/demanda.txt", encoding="utf-8").read().strip().split("\n"):
    if "|" not in l: continue
    lang, q = l.split("|", 1); s = requests.get(A + "search", headers=H, params=dict(part="snippet", q=q, type="video", videoDuration="short", order="viewCount", maxResults=25, relevanceLanguage=lang), timeout=60).json()
    if "items" not in s: print(q, str(s)[:300]); continue
    ids = [i["id"]["videoId"] for i in s["items"]]; v = requests.get(A + "videos", headers=H, params=dict(part="snippet,statistics,contentDetails", id=",".join(ids)), timeout=60).json()["items"] if ids else []
    ch = {c["id"]: int(c["statistics"].get("subscriberCount", 0)) for c in (requests.get(A + "channels", headers=H, params=dict(part="statistics", id=",".join({x["snippet"]["channelId"] for x in v})), timeout=60).json()["items"] if v else [])}
    F = sorted([dict(v=int(x["statistics"].get("viewCount", 0)), s=seg(x["contentDetails"]["duration"]), subs=ch.get(x["snippet"]["channelId"], 0), f=x["snippet"]["publishedAt"][:7], t=x["snippet"]["title"][:90], c=x["snippet"]["channelTitle"][:24]) for x in v], key=lambda x: -x["v"]); R.append(dict(lang=lang, q=q, videos=F))
    print(f"\n## {lang} {q}"); [print(f"{x['v']:>12,} {x['s']:>4}s subs {x['subs']:>10,} {x['f']} {x['t']} [{x['c']}]") for x in F[:9]]
json.dump(R, open("out/demanda.json", "w"), ensure_ascii=False, indent=1)
