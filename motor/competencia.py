# Shorts de GTA 6 que más pegan AHORA en cualquier idioma -> jobs/competencia.md
# 1) Busca por fecha (lo más nuevo) y por relevancia en muchos idiomas/países.
# 2) A los candidatos les saca fecha exacta, vistas, likes, comentarios y suscriptores del canal.
# 3) Ordena por VISTAS POR HORA (lo que está explotando ahora) y por vistas/suscriptores (outliers: el tema pegó, no el canal).
import json, subprocess, datetime, re, time
from concurrent.futures import ThreadPoolExecutor
AHORA = time.time(); HOY = datetime.date.today()
Q = {
 "en": ["gta 6", "gta 6 lucia", "gta 6 jason", "what happens if gta 6", "gta 6 funny", "gta 6 realistic", "gta 6 details",
        "gta 6 npc", "gta 6 physics", "gta 6 crazy", "gta 6 police", "gta 6 secret", "gta 6 easter egg", "gta 6 glitch",
        "gta 6 money", "gta 6 car", "gta 6 vs gta 5", "gta 6 moments", "gta 6 mandy", "gta 6 fat", "gta 6 girlfriend"],
 "es": ["gta 6", "gta 6 lucia", "gta 6 que pasa si", "gta 6 detalles", "gta 6 secretos", "gta 6 gracioso", "gta 6 español", "gta 6 latino"],
 "pt": ["gta 6", "gta 6 o que acontece se", "gta 6 lucia", "gta 6 detalhes"],
 "fr": ["gta 6", "gta 6 astuce"], "de": ["gta 6", "gta 6 geheimnis"], "it": ["gta 6 segreti"], "ru": ["гта 6"],
 "ar": ["قراند 6"], "hi": ["gta 6 hindi"], "tr": ["gta 6 türkçe"], "id": ["gta 6 indonesia"], "pl": ["gta 6 polska"],
 "ja": ["gta6 小ネタ"], "ko": ["gta6"], "vi": ["gta 6 việt"], "th": ["gta 6 ไทย"]}
import urllib.parse
def buscar(q):
    out = []; qq = urllib.parse.quote_plus(q + " #shorts")
    fuentes = [f"ytsearch30:{q} #shorts",
               f"https://www.youtube.com/results?search_query={qq}&sp=CAMSAggD",   # esta semana, más vistos
               f"https://www.youtube.com/results?search_query={qq}&sp=CAMSAggC",   # hoy, más vistos
               f"https://www.youtube.com/results?search_query={qq}&sp=CAI%253D"]   # más nuevos
    for u in fuentes:
        r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", "--playlist-end", "40", u], capture_output=True, text=True, timeout=120)
        try: ents = (json.loads(r.stdout) or {}).get("entries", []) or []
        except Exception: print("fallo", q, u[-12:], r.stderr[-160:]); continue
        for e in ents:
            if e and e.get("id"): e["_q"] = q; out.append(e)
    return out
vis = {}
trabajos = [(lang, q) for lang, qs in Q.items() for q in qs]
with ThreadPoolExecutor(6) as ex:
    for (lang, q), ents in zip(trabajos, ex.map(lambda t: buscar(t[1]), trabajos)):
        for e in ents:
            v = vis.setdefault(e["id"], dict(id=e["id"], vistas=e.get("view_count") or 0, titulo=e.get("title") or "", canal=e.get("channel") or e.get("uploader") or "",
                                             lang=lang, dur=e.get("duration"), q=e["_q"]))
print("encontrados", len(vis))
OFICIAL = ("Rockstar", "IGN", "PlayStation", "Netflix", "Xbox", "GameSpot")
cands = [v for v in vis.values() if not any(o in v["canal"] for o in OFICIAL) and (v["dur"] is None or v["dur"] <= 180)]
cands = sorted(cands, key=lambda x: -x["vistas"])[:220]
def detalle(v):
    r = subprocess.run(["yt-dlp", "-J", "--skip-download", "--no-warnings", f"https://www.youtube.com/shorts/{v['id']}"], capture_output=True, text=True, timeout=90)
    try: d = json.loads(r.stdout)
    except Exception: return v
    if not isinstance(d, dict): return v
    ts = d.get("timestamp") or (time.mktime(datetime.datetime.strptime(d["upload_date"], "%Y%m%d").timetuple()) + 43200 if d.get("upload_date") else None)
    v.update(vistas=d.get("view_count") or v["vistas"], likes=d.get("like_count") or 0, coment=d.get("comment_count") or 0,
             subs=d.get("channel_follower_count") or 0, dur=d.get("duration"), titulo=d.get("title") or v["titulo"], canal=d.get("channel") or v["canal"])
    if ts: v["horas"] = max(1.0, (AHORA - ts) / 3600); v["vph"] = v["vistas"] / v["horas"]
    return v
with ThreadPoolExecutor(10) as ex: cands = list(ex.map(detalle, cands))
ok = [v for v in cands if v.get("horas")]
print("con fecha", len(ok))
f = lambda n: f"{int(n):,}"
def fila(v):
    out = f"{f(v.get('vph', 0))}/h | {f(v['vistas'])} | {v.get('horas', 0):.0f} h | {f(v.get('subs', 0))} subs | {v['lang']} | {v['canal']} | {v['titulo']} | {v['id']}"
    return out
nuevos = sorted([v for v in ok if v["horas"] <= 72], key=lambda x: -x["vph"])[:45]
outl = sorted([v for v in ok if v["horas"] <= 240 and v["vistas"] >= 20000], key=lambda x: -(x["vistas"] / max(x.get("subs") or 1, 500)))[:25]
top = sorted([v for v in cands], key=lambda x: -x["vistas"])[:50]
L = [f"# Shorts de GTA 6 que más pegan (todos los idiomas, sin canales oficiales) — {HOY} {datetime.datetime.now().strftime('%H:%M')} UTC", "",
     "## PEGANDO AHORA: subidos en las últimas 72 h, ordenados por VISTAS POR HORA",
     "vistas/hora | vistas | edad | subs del canal | idioma | canal | título | id"] + [fila(v) for v in nuevos] + \
    ["", "## OUTLIERS (últimos 10 días): muchas vistas para un canal chico = el TEMA pegó, no el canal",
     "vistas/hora | vistas | edad | subs del canal | idioma | canal | título | id"] + [fila(v) for v in outl] + \
    ["", "## RECIENTES (compatibilidad)", "vistas | idioma | canal | título | id"] + [f"{f(v['vistas'])} | {v['lang']} | {v['canal']} | {v['titulo']} | {v['id']}" for v in nuevos[:20]] + \
    ["", "## TOP de siempre", "vistas | idioma | canal | título | id"] + [f"{f(v['vistas'])} | {v['lang']} | {v['canal']} | {v['titulo']} | {v['id']}" for v in top]
open("jobs/competencia.md", "w").write("\n".join(L) + "\n")
print("\n".join(L[:60]))
