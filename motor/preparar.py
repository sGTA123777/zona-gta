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
import os, re, json, time, collections, datetime as dt, requests
from concurrent.futures import ThreadPoolExecutor

R = json.load(open("jobs/radar.json", encoding="utf-8"))
KEY = os.environ.get("GEMINI_KEY", "").strip()
ahora = dt.datetime.utcnow() - dt.timedelta(hours=7)
CUANTOS = 12

# 22-dic: 7 de los 8 candidatos eran trucos de magia, baile o manualidades que solo ponen #gta6. Se quitan antes de gastar Gemini:
# por título, y por canal (el que mete 3 o más videos en la lista es una fábrica de spam, no un tema de GTA).
SPAM = re.compile(r"boom clap|gangnam|style trend|kpop|do you know this feeling|doing it wrong|happened to you|"
                  r"lipstick|#art\b|craft|magic|drama lucu|challenge! a or b|love lives in", re.I)
def limpiar(vs, todos):
    veces = collections.Counter(v["canal"] for v in todos); out, canales = [], set()
    for v in vs:
        if SPAM.search(v["titulo"]) or SPAM.search(v["canal"]) or veces[v["canal"]] >= 3 or v["canal"] in canales: continue
        canales.add(v["canal"]); out.append(v)
    return out

vistos, cands = set(), []
_todos = list({v["id"]: v for k in ("hoy", "ayer", "semana", "outliers") for v in R.get(k, [])}.values())
_dia = limpiar(sorted(R.get("hoy", []) + R.get("ayer", []), key=lambda v: -(v["vph"] or 0)), _todos)[:6]
_sem = limpiar(sorted([v for v in R.get("semana", []) + R.get("outliers", []) if (v["vistas"] or 0) >= 1_000_000], key=lambda v: -v["vistas"]), _todos)
for v in _dia + _sem:   # 6 de hoy/ayer + los de 1M+ de la semana (idea ya probada)
    if v["id"] not in vistos:
        vistos.add(v["id"]); cands.append(v)
cands = cands[:CUANTOS]

PROMPT = """Eres editor de un canal de YouTube Shorts de GTA 6 en español (México). Mira Y escucha este Short de otro canal.
Responde SOLO un objeto JSON:
{"es_gta6": true|false, "que_pasa": "1-2 frases concretas de lo que se ve", "dice": "qué se dice o se oye, 1 frase (idioma)",
 "momento_fuerte": "m:ss-m:ss", "emocion": "morbo|curiosidad|ternura|risa|nostalgia|polemica|asombro|reto",
 "fuerza_1a5": n, "calidad": "nítido 1080p / borroso / grabado de pantalla", "marca_agua": "sí/no y dónde",
 "idea_es": "cómo lo haríamos en español en 15-18 s, con un gancho que AFIRMA algo fuerte (nunca pregunta)",
 "motor": "chiste|sorpresa|emoción|comparación|historia|dato", "situacion": "la situación en máx 8 palabras, como la contaría un amigo",
 "se_entiende_sin_sonido": true|false, "oscuro": true|false,
 "escena_para_doblar": "m:ss-m:ss y quién habla, si hay 2 personajes con cara visible y gestos claros a los que se les pueda inventar un diálogo; si no, vacío",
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
        time.sleep(20)
    return {}


with ThreadPoolExecutor(2) as ex:
    A = list(zip(cands, ex.map(gemini, cands)))
print("analizados", sum(1 for _, g in A if g), "de", len(A), flush=True)


def puntos(a):
    v, g = a
    try: f = int(g.get("fuerza_1a5") or 0)
    except Exception: f = 0
    return (g.get("es_gta6") is True, g.get("motor") != "dato", not g.get("oscuro"), f, v.get("vph") or 0)


A.sort(key=puntos, reverse=True)


# ---- 18-dic (ahorro de uso de Claude): Gemini hace también la investigación web y el primer juicio ----
n = lambda x: f"{int(float(x or 0)):,}"
def llamar(parts, modelos, buscar=False, js=True, espera=8):
    if not KEY: return ""
    cfg = {"temperature": 0.5, **({"responseMimeType": "application/json"} if js else {})}
    body = {"contents": [{"parts": parts}], "generationConfig": cfg, **({"tools": [{"google_search": {}}]} if buscar else {})}
    for m in modelos:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                              headers={"x-goog-api-key": KEY}, json=body, timeout=300)
            if r.ok:
                c = r.json()["candidates"][0]
                if buscar and not (c.get("groundingMetadata") or {}).get("groundingChunks"):
                    print(m, "respondió sin buscar en Google: se descarta para no inventar", flush=True); time.sleep(8); continue
                return "".join(p.get("text", "") for p in c["content"]["parts"])
            print(m, r.status_code, r.text[:200], flush=True)
        except Exception as e:
            print(m, "error", e, flush=True)
        time.sleep(espera)
    return ""


WEB = llamar([{"text": f"Hoy es {ahora:%d-%m-%Y %H:%M} (hora de México). Busca en Google qué momentos, clips, memes o polémicas de GTA 6 REAL "
                       "(tráiler, gameplay oficial o filtrado reconocido; no mods ni GTA V) están explotando en las últimas 24-48 horas en TikTok, X, "
                       "Reddit, Instagram y YouTube. Dame los 5 más fuertes, en español, uno por línea: qué es, dónde, link si hay, y la prueba "
                       "(vistas, likes o cuántas horas tiene). Si no encuentras prueba concreta, dilo. Sin introducción."}],
             ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"], buscar=True, js=False).strip()
try:
    H = json.load(open("jobs/historial.json", encoding="utf-8"))
    H = H if isinstance(H, list) else H.get("shorts", []) + H.get("publicados", [])   # 22-dic: decía "videos" y salía vacío: Gemini nunca supo qué ya se hizo
    hechos = "; ".join(str(h.get("tema") or h.get("titulo") or "") for h in H if isinstance(h, dict) and h.get("yt"))
except Exception:
    hechos = ""
fichas = "\n".join(f"[{i}] {v['titulo']} | {n(v['vistas'])} vistas, {n(v['vph'])}/h, hace {float(v['horas'] or 0):.0f} h | "
                   f"https://youtube.com/shorts/{v['id']} | {json.dumps(g, ensure_ascii=False)}" for i, (v, g) in enumerate(A, 1))
REGLAS = """Canal ZONA GTA: Shorts de GTA 6 en español para México. Estudio propio (57 virales de 1M+ contra 43 nuestros):
los virales son una SITUACIÓN con diálogo o reacción que se entiende sin sonido y con buena luz; solo 11 % lleva narrador y ninguno es "un dato".
Los nuestros que son "un dato" sacan 1,387 vistas de mediana; los demás, 6,571. Los oscuros 1,547; los claros 6,309.
Formatos, del que más queremos al que menos:
1) doblaje: escena de GTA 6 con 2 personajes y un diálogo mexicano inventado sobre algo que le pasa a todos (pareja, mamá, jefe, compa que no paga).
   2-5 líneas cortas, el remate es la ÚLTIMA y la más corta. 2) escena real con su audio y subtítulo en español, sin narrador.
0) "elige el correcto" con dibujo propio, 6 s, sin dar la respuesta (38 % de los de canales chicos llega a 1M).
3) comparación visual sin voz (lo mismo en cada GTA / vida real). 4) emoción o nostalgia narrada (Trevor: 84 mil vistas), máximo una por semana.
No: datos, easter eggs explicados, noticias, precio, fecha, listas, escenas oscuras, mods o GTA V vendidos como GTA 6. Rechazados: tigre de Santa Julia,
Lucia en el motel. Sin "chavas/morras", "brutal", moralejas, voces de personas reales. Dura 8-18 s.
Prueba final: ¿alguien etiquetaría a una persona concreta ("este eres tú")? Si no, no sirve."""
JUR = llamar([{"text": REGLAS + f"""

Ya hicimos estos temas (no repetir): {hechos}

CANDIDATOS DEL RADAR (Gemini ya vio cada video):
{fichas}

LO QUE EXPLOTA EN LA WEB (búsqueda de hoy):
{WEB or '(sin datos)'}

Califica los candidatos del radar y de la web del 1 al 5 en: reciente, ya_exploto, entretiene, se_puede (hay clip nítido de GTA 6 real).
Responde SOLO JSON:
{{"ranking": [{{"cand": "[n] o web: <qué>", "reciente": n, "ya_exploto": n, "entretiene": n, "se_puede": n, "total": n, "por_que": "1 frase"}}] (los 5 mejores, de mayor a menor),
 "propuestas": [{{"cand": "...", "formato": "doblaje / escena real / comparación / nostalgia", "titulo": "chiste u opinión, 3-6 palabras + 1 emoji",
   "guion": "el diálogo, LUCIA: ... / JASON: ..., o vacío si va sin voz", "texto_pantalla": "si va sin voz", "tomas": ["m:ss-m:ss qué se ve y para qué (gancho/remate)"],
   "original": "link del viral en que se basa"}}] (para los 2 primeros),
 "aviso": "si el mejor saca menos de 14/20, dilo claro; si no, vacío"}}"""}],
             ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-flash-latest", "gemini-3.5-flash-lite", "gemini-3.5-flash-lite"], espera=45)
try:
    J = json.loads(JUR); J = J[0] if isinstance(J, list) else J
except Exception:
    J = {}
n = lambda x: f"{int(float(x or 0)):,}"
DESC = "https://github.com/sGTA123777/zona-gta/releases/download/descargas"
md = [f"# Temas preparados — {ahora:%Y-%m-%d %H:%M} (Hermosillo)", "",
      f"Radar de las {R.get('hora')}. Gemini vio y escuchó los {len(A)} Shorts de GTA 6 con más vistas por hora (24-48 h).",
      "Orden: primero los que SÍ son de GTA 6, luego fuerza (1-5) y vistas por hora. Si te sirve uno, NO investigues más:",
      "usa el link \"Video ya bajado\" en \"brutas\" del job (revisa con curl -sfL -r 0-0 que exista); si no está, bájalo con vidiq_video_upload. Si ninguno sirve, usa jobs/competencia.md.", ""]
if J:
    md += ["## Veredicto de Gemini (ya buscó en la web y calificó con la regla de Pulines: tú decides)"]
    if J.get("aviso"): md.append(f"AVISO: {J['aviso']}")
    md.append("| candidato | rec | exp | ent | hacer | total | por qué |")
    md.append("|---|---|---|---|---|---|---|")
    for r in J.get("ranking", [])[:5]:
        md.append(f"| {r.get('cand')} | {r.get('reciente')} | {r.get('ya_exploto')} | {r.get('entretiene')} | {r.get('se_puede')} | {r.get('total')} | {r.get('por_que')} |")
    for i, pr in enumerate(J.get("propuestas", [])[:2], 1):
        md += ["", f"### Borrador {i}: {pr.get('cand')} — {pr.get('formato')}", f"- Título: {pr.get('titulo')}",
               f"- Guion: {pr.get('guion') or '(sin voz) ' + str(pr.get('texto_pantalla') or '')}",
               f"- Tomas: {' · '.join(pr.get('tomas') or [])}", f"- Original: {pr.get('original')}"]
    md.append("")
else:
    md += ["AVISO: Gemini no dio veredicto en esta corrida (cuota o error). Escoge tú con las fichas de abajo.", ""]
if WEB:
    md += ["## Lo que explota en la web (Gemini con Google, hoy)", WEB[:1800], ""]
for i, (v, g) in enumerate(A, 1):
    md += [f"## {i}. {v['titulo']}",
           f"- {n(v['vistas'])} vistas, {n(v['vph'])}/h, hace {float(v['horas'] or 0):.0f} h, {v['lang']}, {v['canal']} — https://youtube.com/shorts/{v['id']}",
           f"- GTA 6: {g.get('es_gta6', '?')} · fuerza {g.get('fuerza_1a5', '?')}/5 · {g.get('emocion', '?')} · momento fuerte {g.get('momento_fuerte', '?')} · {g.get('calidad', '?')}",
           f"- Qué pasa: {g.get('que_pasa', '(Gemini no lo analizó)')}",
           f"- Se oye: {g.get('dice', '?')} · marca de agua: {g.get('marca_agua', '?')}",
           f"- Motor: {g.get('motor', '?')} · situación: {g.get('situacion', '?')} · sin sonido: {g.get('se_entiende_sin_sonido', '?')} · oscuro: {g.get('oscuro', '?')}",
           f"- Escena para doblar: {g.get('escena_para_doblar') or '-'}",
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
