# Demanda real: Shorts con más vistas por tema (API oficial de YouTube), en español e inglés, últimos 120 días. Sale out/estudio.md
import os, requests, re, datetime as dt, collections
os.makedirs("out", exist_ok=True); E = lambda k: os.environ[k].strip()
t = requests.post("https://oauth2.googleapis.com/token", data=dict(client_id=E("YT_CLIENT_ID"), client_secret=E("YT_CLIENT_SECRET"), refresh_token=E("YT_REFRESH_TOKEN"), grant_type="refresh_token")).json()["access_token"]; H = {"Authorization": "Bearer " + t}; B = "https://www.googleapis.com/youtube/v3/"
DESDE = (dt.datetime.utcnow() - dt.timedelta(days=120)).strftime("%Y-%m-%dT00:00:00Z")
Q = [("es", q) for q in ("historia real animada", "sobrevivió increíble historia", "el hombre que", "la mujer que sobrevivió", "castigo antiguo historia", "tortura medieval animación", "antiguo egipto animación", "roma antigua gladiador animación", "titanic animación", "qué pasaría si", "historia futbol animada", "historia real boxeo", "preso escapó prisión historia real", "accidente avión sobreviviente", "atrapado cueva historia real", "robo más grande historia", "inventor murió invento", "guerra soldado historia real animada", "mexico historia real animada", "perdido en el mar sobrevivió")]
Q += [("en", q) for q in ("animated true story survived", "the man who history animated", "ancient punishment animated", "prison escape animated true story", "trapped cave animated", "inventor killed by own invention", "sports history animated story", "weird history animated")]
V = {}; err = []
for l, q in Q:
    r = requests.get(B + "search", headers=H, params=dict(part="snippet", type="video", videoDuration="short", order="viewCount", publishedAfter=DESDE, relevanceLanguage=l, regionCode="MX" if l == "es" else "US", maxResults=50, q=q))
    if not r.ok: err.append(f"{q}: {r.status_code} {r.text[:160]}"); continue
    for i in r.json()["items"]: V.setdefault(i["id"]["videoId"], set()).add(f"{l}:{q}")
ids = list(V); D = []; C = {}
for k in range(0, len(ids), 50):
    for i in requests.get(B + "videos", headers=H, params=dict(part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50]))).json().get("items", []): D.append(i)
ch = list({i["snippet"]["channelId"] for i in D})
for k in range(0, len(ch), 50):
    for c in requests.get(B + "channels", headers=H, params=dict(part="statistics", id=",".join(ch[k:k + 50]))).json().get("items", []): C[c["id"]] = int(c["statistics"].get("subscriberCount", 0))
def seg(d): m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?$", d); return int(m[1] or 0) * 60 + int(m[2] or 0) if m else 999
R = []
for i in D:
    s = i["snippet"]; g = seg(i["contentDetails"]["duration"]); v = int(i["statistics"].get("viewCount", 0)); dias = max(1, (dt.datetime.utcnow() - dt.datetime.fromisoformat(s["publishedAt"][:19])).days)
    if g <= 185: R.append((v, g, dias, s["title"][:95], s["channelTitle"][:28], C.get(s["channelId"], 0), (s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "?")[:2], i["id"], V[i["id"]], int(i["statistics"].get("likeCount", 0))))
R.sort(key=lambda r: -r[0]); L = [f"Desde {DESDE}. Videos {len(R)}. Errores: {err}"]
L.append("## Por búsqueda (suma de los 5 mejores)")
for l, q in Q:
    T = [r for r in R if f"{l}:{q}" in r[8]][:6]; L.append(f"\n### [{l}] {q}: {sum(r[0] for r in T[:5]) / 1e6:.1f} M"); L += [f"- {r[0] / 1e6:.2f}M | {r[1]}s | {r[2]}d | subs {r[5] / 1e3:.0f}k | {r[6]} | {r[3]} | {r[4]} | {r[7]}" for r in T]
L.append("\n## Canales chicos (menos de 100k) con más de 500k vistas"); L += [f"- {r[0] / 1e6:.2f}M | {r[1]}s | {r[2]}d | subs {r[5] / 1e3:.1f}k | {r[6]} | {r[3]} | {r[4]} | {r[7]}" for r in R if r[5] < 1e5 and r[0] > 5e5][:70]
open("out/estudio.md", "w").write("\n".join(L))
