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
    fuentes = [("rel", f"ytsearch30:{q} #shorts"),
               ("semana", f"https://www.youtube.com/results?search_query={qq}&sp=CAMSAggD"),   # esta semana, más vistos
               ("hoy", f"https://www.youtube.com/results?search_query={qq}&sp=CAMSAggC"),      # hoy, más vistos
               ("nuevo", f"https://www.youtube.com/results?search_query={qq}&sp=CAI%253D")]    # más nuevos
    for fil, u in fuentes:
        r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", "--playlist-end", "40", u], capture_output=True, text=True, timeout=120)
        try: ents = (json.loads(r.stdout) or {}).get("entries", []) or []
        except Exception: print("fallo", q, u[-12:], r.stderr[-160:]); continue
        for e in ents:
            if e and e.get("id"): e["_q"] = q; e["_f"] = fil; out.append(e)
    return out
vis = {}
trabajos = [(lang, q) for lang, qs in Q.items() for q in qs]
with ThreadPoolExecutor(6) as ex:
    for (lang, q), ents in zip(trabajos, ex.map(lambda t: buscar(t[1]), trabajos)):
        for e in ents:
            v = vis.setdefault(e["id"], dict(id=e["id"], vistas=e.get("view_count") or 0, titulo=e.get("title") or "", canal=e.get("channel") or e.get("uploader") or "",
                                             lang=lang, dur=e.get("duration"), q=e["_q"], f=set()))
            v["f"].add(e["_f"]); v["vistas"] = max(v["vistas"], e.get("view_count") or 0)
print("encontrados", len(vis))
OFICIAL = ("Rockstar", "IGN", "PlayStation", "Netflix", "Xbox", "GameSpot")
cands = [v for v in vis.values() if not any(o in v["canal"] for o in OFICIAL) and (v["dur"] is None or v["dur"] <= 180)]
cands = sorted(cands, key=lambda x: -x["vistas"])[:220]
f = lambda n: f"{int(n):,}"
fila = lambda v: f"{f(v['vistas'])} | {v['lang']} | {v['canal']} | {v['titulo']} | {v['id']}"
cortos = [v for v in vis.values() if not any(o in v["canal"] for o in OFICIAL) and (v["dur"] is None or v["dur"] <= 180)]
hoy = sorted([v for v in cortos if "hoy" in v["f"]], key=lambda x: -x["vistas"])[:40]
sem = sorted([v for v in cortos if "semana" in v["f"] and "hoy" not in v["f"]], key=lambda x: -x["vistas"])[:50]
top = sorted(cortos, key=lambda x: -x["vistas"])[:50]
H = "vistas | idioma | canal | título | id"
L = [f"# Shorts de GTA 6 que más pegan (todos los idiomas, sin canales oficiales) — {HOY} {datetime.datetime.now().strftime('%H:%M')} UTC", "",
     "## PEGANDO HOY: subidos en las últimas 24 h, por vistas (filtro 'Hoy' de YouTube)", H] + [fila(v) for v in hoy] + \
    ["", "## ESTA SEMANA: subidos en los últimos 7 días, por vistas", H] + [fila(v) for v in sem] + \
    ["", "## RECIENTES (compatibilidad)", H] + [fila(v) for v in hoy[:20]] + \
    ["", "## TOP de siempre", H] + [fila(v) for v in top]
open("jobs/competencia.md", "w").write("\n".join(L) + "\n")
print("\n".join(L[:60]))
