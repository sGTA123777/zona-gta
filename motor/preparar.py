# -*- coding: utf-8 -*-
"""Deja los temas LISTOS antes de que empiece la tarea del Short (11-dic-2026).
Corre en el workflow competencia justo después del radar (motor/radar.py tendencias -> jobs/radar.json):
  1) toma los Shorts de GTA 6 con más vistas por hora (24 h; si faltan, 48 h)
  2) Gemini ve y escucha cada uno DIRECTO de su link de YouTube: ¿es de GTA 6?, qué pasa, momento más fuerte,
     emoción, fuerza 1-5 e idea para nuestro Short
  3) escribe jobs/preparado.md, corto, para que Claude escoja tema sin investigar ni ver videos.
Bajar el video: YouTube bloquea las descargas desde GitHub ("confirma que no eres un bot") y Apify ya no tiene saldo
gratis, así que Claude baja SOLO el escogido con vidIQ (vidiq_video_upload) y pasa el link en "brutas" del job.
Uso: python motor/preparar.py
"""
import os, json, time, datetime as dt, requests
from concurrent.futures import ThreadPoolExecutor

R = json.load(open("jobs/radar.json", encoding="utf-8"))
KEY = os.environ.get("GEMINI_KEY", "").strip()
ahora = dt.datetime.utcnow() - dt.timedelta(hours=7)
CUANTOS = 6

vistos, cands = set(), []
for v in R.get("hoy", []) + R.get("ayer", []):
    if v["id"] not in vistos:
        vistos.add(v["id"]); cands.append(v)
cands = cands[:CUANTOS]

PROMPT = """Eres editor de un canal de YouTube Shorts de GTA 6 en español (México). Mira Y escucha este Short de otro canal.
Responde SOLO un objeto JSON:
{"es_gta6": true|false, "que_pasa": "1-2 frases concretas de lo que se ve", "dice": "qué se dice o se oye, 1 frase (idioma)",
 "momento_fuerte": "m:ss-m:ss", "emocion": "morbo|curiosidad|ternura|risa|nostalgia|polemica|asombro|reto",
 "fuerza_1a5": n, "calidad": "nítido 1080p / borroso / grabado de pantalla", "marca_agua": "sí/no y dónde",
 "idea_es": "cómo lo haríamos en español en 15-18 s, con un gancho que AFIRMA algo fuerte (nunca pregunta)",
 "problema": "lo que lo haría mal tema (no es GTA 6, aburrido, noticia fría, lista, borroso...) o vacío"}"""


def gemini(v):
    if not KEY: return {}
    body = {"contents": [{"parts": [{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={v['id']}"}}, {"text": PROMPT}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}}
    # flash-lite primero: así no se gasta la cuota de gemini-3.8-flash que usan la voz, el juez y la revisión del Short
    for m in ["gemini-3.5-flash-lite", "gemini-flash-latest", "gemini-3.8-flash"]:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                              headers={"x-goog-api-key": KEY}, json=body, timeout=300)
            if r.ok:
                g = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                return g[0] if isinstance(g, list) and g else g
            print(m, r.status_code, r.text[:200], flush=True)
        except Exception as e:
            print(m, "error", e, flush=True)
        time.sleep(8)
    return {}


with ThreadPoolExecutor(4) as ex:
    A = list(zip(cands, ex.map(gemini, cands)))
print("analizados", sum(1 for _, g in A if g), "de", len(A), flush=True)


def puntos(a):
    v, g = a
    try: f = int(g.get("fuerza_1a5") or 0)
    except Exception: f = 0
    return (g.get("es_gta6") is True, f, v.get("vph") or 0)


A.sort(key=puntos, reverse=True)
n = lambda x: f"{int(float(x or 0)):,}"
DESC = "https://github.com/sGTA123777/zona-gta/releases/download/descargas"
md = [f"# Temas preparados — {ahora:%Y-%m-%d %H:%M} (Hermosillo)", "",
      f"Radar de las {R.get('hora')}. Gemini vio y escuchó los {len(A)} Shorts de GTA 6 con más vistas por hora (24-48 h).",
      "Orden: primero los que SÍ son de GTA 6, luego fuerza (1-5) y vistas por hora. Si te sirve uno, NO investigues más:",
      "usa el link \"Video ya bajado\" en \"brutas\" del job (revisa con curl -sfL -r 0-0 que exista); si no está, bájalo con vidiq_video_upload. Si ninguno sirve, usa jobs/competencia.md.", ""]
for i, (v, g) in enumerate(A, 1):
    md += [f"## {i}. {v['titulo']}",
           f"- {n(v['vistas'])} vistas, {n(v['vph'])}/h, hace {float(v['horas'] or 0):.0f} h, {v['lang']}, {v['canal']} — https://youtube.com/shorts/{v['id']}",
           f"- GTA 6: {g.get('es_gta6', '?')} · fuerza {g.get('fuerza_1a5', '?')}/5 · {g.get('emocion', '?')} · momento fuerte {g.get('momento_fuerte', '?')} · {g.get('calidad', '?')}",
           f"- Qué pasa: {g.get('que_pasa', '(Gemini no lo analizó)')}",
           f"- Se oye: {g.get('dice', '?')} · marca de agua: {g.get('marca_agua', '?')}",
           f"- Idea: {g.get('idea_es', '?')}",
           f"- Problema: {g.get('problema') or '-'}",
           f"- Video ya bajado por la PC de Pulines (si está prendida, ~10 min después del radar): {DESC}/{v['id']}.mp4", ""]
if not A:
    md.append("El radar no trajo candidatos: usa jobs/competencia.md.")
open("jobs/preparado.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
# 12-dic: la PC de Pulines (clipping/pc) lee jobs/descargas.txt cada 10 min y sube cada video al release "descargas"
# como <id>.mp4. Agregamos los candidatos para que, al empezar la tarea, ya estén bajados gratis y en 1080p.
try:
    viejas = [l.strip() for l in open("jobs/descargas.txt", encoding="utf-8")] if os.path.exists("jobs/descargas.txt") else []
except Exception:
    viejas = []
nuevas = [f"https://www.youtube.com/shorts/{v['id']}" for v, _ in A]
todas = [l for l in viejas if l] + [u for u in nuevas if u not in viejas]
cab = [l for l in todas if l.startswith("#")] or ["# Una URL de YouTube por línea. La PC de Pulines las baja cada 10 min al release 'descargas' (<id>.mp4)."]
open("jobs/descargas.txt", "w", encoding="utf-8").write("\n".join(cab + [l for l in todas if not l.startswith("#")][-80:]) + "\n")
print("\n".join(md))
