# -*- coding: utf-8 -*-
"""Deja los temas LISTOS antes de que empiece la tarea del Short (11-dic-2026).
Corre en el workflow competencia justo después del radar (motor/radar.py tendencias -> jobs/radar.json):
  1) toma los Shorts de GTA 6 que más vistas por hora llevan (24 h; si faltan, 48 h)
  2) los baja en paralelo (motor/fuentes.py) y saca su hoja de cuadros
  3) Gemini ve y escucha cada uno: ¿es de GTA 6?, qué pasa, momento más fuerte, emoción, idea para nuestro Short
  4) publica los videos en el release prep-<fecha>-<am|pm> y escribe jobs/preparado.md (corto, para que Claude lo lea en vez de investigar)
Uso: python motor/preparar.py
"""
import os, sys, json, base64, subprocess, time, datetime as dt, requests
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuentes import bajar, hoja

R = json.load(open("jobs/radar.json", encoding="utf-8"))
KEY = os.environ.get("GEMINI_KEY", "").strip(); OUT = "prep"; os.makedirs(OUT, exist_ok=True)
ahora = dt.datetime.utcnow() - dt.timedelta(hours=7)
TAG = f"prep-{ahora:%Y%m%d}-{'am' if ahora.hour < 13 else 'pm'}"
QUIERO, INTENTOS = 6, 10

vistos, cands = set(), []
for v in R.get("hoy", []) + R.get("ayer", []):
    if v["id"] in vistos: continue
    vistos.add(v["id"]); cands.append(v)
cands = cands[:INTENTOS]

def uno(iv):
    i, v = iv
    return v, bajar(f"c{i}", f"https://www.youtube.com/shorts/{v['id']}", OUT)
with ThreadPoolExecutor(4) as ex:
    hechos = list(ex.map(uno, enumerate(cands, 1)))
bajados = [(v, r) for v, r in hechos if r["ok"]][:QUIERO]
print("bajados", len(bajados), "de", len(cands), flush=True)

PROMPT = """Eres editor de un canal de YouTube Shorts de GTA 6 en español (México). Mira Y escucha este Short de otro canal.
Responde SOLO JSON:
{"es_gta6": true|false, "que_pasa": "1-2 frases concretas de lo que se ve", "dice": "qué se dice o se oye, 1 frase (idioma)",
 "momento_fuerte": "m:ss-m:ss", "emocion": "morbo|curiosidad|ternura|risa|nostalgia|polemica|asombro|reto",
 "fuerza_1a5": n, "marca_agua": "sí/no y dónde", "idea_es": "cómo lo haríamos en español en 15-18 s, con gancho que AFIRMA algo fuerte (no pregunta)",
 "problema": "lo que lo haría mal tema (repetido, aburrido, no es GTA 6, borroso...) o vacío"}"""

def gemini(video):
    if not KEY: return {}
    chico = video.replace(".mp4", "_chico.mp4")
    subprocess.run(f'ffmpeg -v error -y -i "{video}" -t 180 -vf "scale=-2:360,fps=1" -c:v libx264 -crf 32 -preset veryfast -c:a aac -b:a 64k -ac 1 "{chico}"', shell=True)
    if not os.path.exists(chico): return {}
    b64 = base64.b64encode(open(chico, "rb").read()).decode(); os.remove(chico)
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "video/mp4", "data": b64}}, {"text": PROMPT}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}}
    for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY}, json=body, timeout=300)
            if r.ok: return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
            print(m, r.status_code, r.text[:200], flush=True)
        except Exception as e:
            print(m, "error", e, flush=True)
        time.sleep(10)
    return {}

def analizar(par):
    v, r = par; f = f"{OUT}/{r['nombre']}.mp4"
    hoja(f, f"{OUT}/hoja_{r['nombre']}.jpg")
    return v, r, gemini(f)
with ThreadPoolExecutor(3) as ex:
    A = list(ex.map(analizar, bajados))

def puntos(a):
    v, r, g = a
    return ((g.get("es_gta6") is not False), int(g.get("fuerza_1a5") or 0), min(r["w"], r["h"]) >= 1080, v.get("vph") or 0)
A.sort(key=puntos, reverse=True)
U = f"https://github.com/sGTA123777/zona-gta/releases/download/{TAG}"
n = lambda x: f"{int(x or 0):,}"
md = [f"# Temas preparados — {ahora:%Y-%m-%d %H:%M} (Hermosillo)", "",
      f"Radar de las {R.get('hora')}. Bajados {len(bajados)} de {len(cands)} candidatos (los demás fallaron al bajar).",
      "Ordenados: primero los que SÍ son de GTA 6, luego fuerza (Gemini 1-5), nitidez y vistas por hora.",
      "Los videos y sus hojas ya están en el release: úsalos directo en \"brutas\" del job (no hace falta bajarlos otra vez).", ""]
for i, (v, r, g) in enumerate(A, 1):
    nit = "1080p+" if min(r["w"], r["h"]) >= 1080 else f"BAJA {r['w']}x{r['h']} (buscar otra fuente nítida)"
    md += [f"## {i}. {v['titulo']}",
           f"- {n(v['vistas'])} vistas, {n(v['vph'])}/h, hace {float(v['horas'] or 0):.0f} h, {v['lang']}, {v['canal']} — https://youtube.com/shorts/{v['id']}",
           f"- Es GTA 6: {g.get('es_gta6', '?')} · fuerza {g.get('fuerza_1a5', '?')}/5 · emoción {g.get('emocion', '?')} · momento fuerte {g.get('momento_fuerte', '?')}",
           f"- Qué pasa: {g.get('que_pasa', '(sin análisis)')}",
           f"- Se oye: {g.get('dice', '?')} · marca de agua: {g.get('marca_agua', '?')}",
           f"- Idea: {g.get('idea_es', '?')}",
           f"- Problema: {g.get('problema') or '-'}",
           f"- Video ({nit}, {r['dur']} s): {U}/{r['nombre']}.mp4 · hoja: {U}/hoja_{r['nombre']}.jpg", ""]
if not A:
    md.append("No se pudo bajar ningún candidato: investiga como antes (jobs/competencia.md).")
open("jobs/preparado.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
open(f"{OUT}/tag.txt", "w").write(TAG)
for f in os.listdir(OUT):
    if f.endswith(".mp4") and not any(f == f"{r['nombre']}.mp4" for _, r, _ in A): os.remove(f"{OUT}/{f}")
print("\n".join(md))
