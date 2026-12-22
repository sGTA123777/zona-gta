# Demanda real: Shorts con más vistas por tema (API oficial de YouTube), en español e inglés, últimos 120 días. Sale out/estudio.md
import os, requests, re, datetime as dt, collections
os.makedirs("out", exist_ok=True); E = lambda k: os.environ[k].strip()
t = requests.post("https://oauth2.googleapis.com/token", data=dict(client_id=E("YT_CLIENT_ID"), client_secret=E("YT_CLIENT_SECRET"), refresh_token=E("YT_REFRESH_TOKEN"), grant_type="refresh_token")).json()["access_token"]; H = {"Authorization": "Bearer " + t}; B = "https://www.googleapis.com/youtube/v3/"
DESDE = (dt.datetime.utcnow() - dt.timedelta(days=120)).strftime("%Y-%m-%dT00:00:00Z")
Q = [("es", q) for q in ("el hombre más inteligente del mundo sobreviviría titanic", "sobrevivirías al titanic", "qué pasaría si viajaras al pasado", "sobrevivirías a pompeya", "soldado japonés 29 años selva guerra", "sobrevivió dos bombas atómicas", "maratón 1904 olimpiadas historia", "partido de futbol guerra historia real", "qué pasaría si aztecas")]
Q += [("en", q) for q in ("smartest man alive survive", "can you survive the titanic", "could you survive pompeii animated", "1904 olympic marathon animated", "survived two atomic bombs animated", "sent back in time to survive history animated")]
CAN = {"jj32su5sFaQ": "OneSmartGuy", "W6LzboEHUp4": "Pajolc", "N6e4E_kJ54M": "Ojo al Mapa", "tF1qllEoh2E": "How It Felt", "b2WsteyKl9o": "onca", "RaQblW2VtC8": "Duda Infinita"}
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
def g(u, **k): return requests.get(B + u, headers=H, params=k).json().get("items", [])
for v, n in CAN.items():   # últimos 50 videos de cada canal: cuántos pegan de verdad
    try:
        c = g("videos", part="snippet", id=v)[0]["snippet"]["channelId"]; ids = [x["contentDetails"]["videoId"] for x in g("playlistItems", part="contentDetails", playlistId="UU" + c[2:], maxResults=50)]; X = g("videos", part="snippet,statistics,contentDetails", id=",".join(ids)); X = sorted(((int(x["statistics"].get("viewCount", 0)), seg(x["contentDetails"]["duration"]), x["snippet"]["publishedAt"][:10], x["snippet"]["title"][:90], x["id"]) for x in X), reverse=True); vs = [x[0] for x in X]
        L.append(f"\n## Canal {n}: {len(X)} videos, mediana {vs[len(vs) // 2] / 1e3:.0f}k, suma {sum(vs) / 1e6:.1f}M, desde {min(x[2] for x in X)}"); L += [f"- {x[0] / 1e6:.2f}M | {x[1]}s | {x[2]} | {x[3]} | {x[4]}" for x in X[:12]]
    except Exception as e: L.append(f"{n}: {e!r}")
K = E("GEMINI_KEY"); PR = "Mira este Short completo y contesta en español, concreto, máximo 260 palabras: 1) qué dice la voz en los primeros 5 segundos y qué se ve; 2) la premisa y las reglas del formato; 3) cada giro con su segundo; 4) cómo termina y si hace loop; 5) estilo visual y ritmo de cortes; 6) por qué engancha y qué comentaría la gente. No copies el guion, resume."
for v in ("jj32su5sFaQ", "W6LzboEHUp4", "p9Uu1fI3PuQ"):
    for m in ("gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K}, json={"contents": [{"parts": [{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + v}}, {"text": PR}]}]}, timeout=400)
        if r.ok: L.append(f"\n## Gemini {v} ({m})\n" + "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"].get("parts", []))); break
        else: L.append(f"{v} {m} {r.status_code}")
open("out/estudio.md", "w").write("\n".join(L))
