# Investigación 9-dic: qué COMPARACIONES de GTA sacan más vistas en Shorts (datos reales de YouTube vía yt-dlp)
# y si hay clips de cada juego (GTA III, VC, SA, IV, V, 6) para armarlas.
import json, subprocess, re
from concurrent.futures import ThreadPoolExecutor

TEMAS = {
 "evolucion_general": ["evolution of gta", "gta 3 to gta 6", "evolution gta games", "evolucion gta", "gta 1 to gta 6"],
 "choques_fisica_autos": ["car crash evolution gta", "gta car physics evolution", "reverse car crash logic gta", "gta 4 vs gta 6 car crash", "gta 5 vs gta 6 car physics"],
 "policia_estrellas": ["evolution of police in gta", "gta police logic evolution", "gta 5 vs gta 6 police"],
 "npc_reacciones": ["evolution of npc reactions gta", "gta npc logic evolution", "gta 5 vs gta 6 npc"],
 "detalles_realismo": ["evolution of details in gta", "gta details evolution", "gta 5 vs gta 6 details"],
 "agua_caer": ["evolution of water physics gta", "gta water logic evolution", "gta 5 vs gta 6 water"],
 "disparos_heridas": ["evolution of shooting in gta", "gta bullet physics evolution", "gta 5 vs gta 6 shooting"],
 "explosiones": ["evolution of explosions in gta", "gta explosion evolution"],
 "muerte_wasted": ["evolution of wasted in gta", "gta wasted screen evolution", "gta death evolution"],
 "robar_auto": ["evolution of stealing cars in gta", "gta car jacking evolution"],
 "caidas_ragdoll": ["evolution of falling in gta", "gta ragdoll evolution", "euphoria physics gta 4 vs gta 6"],
 "graficos": ["gta 5 vs gta 6 graphics", "gta 6 vs real life"],
 "vice_city_vs_gta6": ["vice city vs gta 6", "gta vice city 2002 vs gta 6 same location"],
 "san_andreas_vs": ["gta san andreas vs gta 6", "gta sa vs gta 6"],
 "personaje_animaciones": ["evolution of animations gta", "gta 5 vs gta 6 animations"],
 "dinero_tiendas": ["evolution of robbing stores gta", "gta store robbery evolution"],
}

def buscar(q):
    r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", f"ytsearch40:{q} #shorts"], capture_output=True, text=True, timeout=180)
    try: return [(q, e) for e in (json.loads(r.stdout) or {}).get("entries", []) or [] if e]
    except Exception: return []

qs = [(t, q) for t, l in TEMAS.items() for q in l]
with ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda tq: (tq[0], buscar(tq[1])), qs))

vistos = {}; por_tema = {}
for tema, lst in res:
    for q, e in lst:
        v = e.get("view_count") or 0; vid = e["id"]
        d = e.get("duration") or 0
        if d and d > 185: continue
        if vid in vistos: continue
        vistos[vid] = 1
        por_tema.setdefault(tema, []).append((v, vid, e.get("title", "")[:90], e.get("channel") or e.get("uploader") or ""))

print("=== RESUMEN POR TEMA (Shorts únicos; suma y mediana del top 10) ===")
fila = []
for t, l in por_tema.items():
    l.sort(reverse=True); top = [x[0] for x in l[:10]]
    med = sorted(top)[len(top)//2] if top else 0
    m6 = sum(1 for x in l[:15] if re.search(r"gta ?(6|vi)\b", x[2], re.I))
    fila.append((med, t, sum(top), len(l), l[0][0] if l else 0, m6))
for med, t, s, n, mx, m6 in sorted(fila, reverse=True):
    print(f"{t:24} mediana_top10={med:>11,}  suma_top10={s:>13,}  max={mx:>11,}  n={n}  con_gta6_en_top15={m6}")
print("\n=== TOP 6 DE CADA TEMA ===")
for med, t, *_ in sorted(fila, reverse=True):
    print(f"\n## {t}")
    for v, vid, ti, ch in sorted(por_tema[t], reverse=True)[:6]:
        print(f"{v:>11,} | https://youtu.be/{vid} | {ch[:22]} | {ti}")

# Clips largos disponibles por juego (videos de 4-60 min con la acción)
JUEGOS = {"GTA III": "gta 3", "Vice City": "gta vice city", "San Andreas": "gta san andreas", "GTA IV": "gta 4", "GTA V": "gta 5", "GTA 6": "gta 6"}
ACC = {"choques": "car crashes compilation", "policia": "police chase gameplay", "agua": "jumping into water", "caidas": "ragdoll falls compilation"}
print("\n=== VIDEOS LARGOS DISPONIBLES POR JUEGO (resultados 4-60 min, vistas del mejor) ===")
def largo(a):
    j, acc = a; q = f"{JUEGOS[j]} {ACC[acc]}"
    r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", f"ytsearch15:{q}"], capture_output=True, text=True, timeout=180)
    try: es = [e for e in (json.loads(r.stdout) or {}).get("entries", []) if e and 240 <= (e.get("duration") or 0) <= 3600]
    except Exception: es = []
    best = max(es, key=lambda e: e.get("view_count") or 0) if es else None
    return j, acc, len(es), (f"https://youtu.be/{best['id']} {best.get('title','')[:60]}" if best else "-")
with ThreadPoolExecutor(8) as ex:
    for j, acc, n, b in ex.map(largo, [(j, a) for a in ACC for j in JUEGOS]):
        print(f"{acc:8} {j:12} n={n:2}  {b}")
