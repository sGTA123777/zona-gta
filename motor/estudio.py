# -*- coding: utf-8 -*-
"""Estudio: Gemini ve con las MISMAS preguntas los Shorts virales (1M+ de jobs/competencia.md) y los nuestros.
Sirve para ver qué hacen distinto los de millones. Salida: jobs/estudio_virales.json
Uso: python motor/estudio.py   (workflow estudio; se dispara al cambiar jobs/estudio.txt). Reanuda: no repite los ya vistos."""
import os, re, json, time, requests
from concurrent.futures import ThreadPoolExecutor
KEY = os.environ["GEMINI_KEY"].strip(); SAL = "jobs/estudio_virales.json"
P = """Mira Y escucha este YouTube Short completo. Describe solo lo que de verdad se ve y se oye. Responde SOLO un objeto JSON:
{"tipo": "gameplay GTA 6|gameplay otro GTA|edit con música|sketch vida real|manualidad o dibujo|magia o baile|entrevista o podcast|streamer|otro",
 "resumen": "qué pasa, 1-2 frases", "primer_cuadro": "qué se ve en el segundo 0, 1 frase",
 "cara_visible_seg0": true|false, "imagen_clara": "clara|oscura", "personaje": "quién es el protagonista",
 "voz": "ninguna|diálogo original de la escena|narrador humano|narrador sintético (IA)", "idioma": "xx",
 "texto_fijo": "título fijo en pantalla o vacío", "subtitulos": true|false,
 "se_entiende_sin_sonido": true|false, "premisa": "la idea en máximo 10 palabras",
 "gancho": "por qué te detienes en el segundo 1", "remate": "cuál es la recompensa final o vacío", "seg_remate": n,
 "motor": "chiste|sorpresa|emoción|comparación|elige una opción|historia|satisfactorio|dato|belleza o edit",
 "a_quien_se_lo_mandas": "a quién y por qué lo compartirías, o 'a nadie'",
 "compartir_1a10": n, "volver_a_verlo_1a10": n, "generico_1a10": n (10 = igual a mil videos)}"""
txt = open("jobs/competencia.md", encoding="utf-8").read(); cola = {}
for l in txt.splitlines():
    m = re.match(r"([\d,]+) \| ([\d,]+)/h \| hace (\d+) h \| (\S+) \| (.*) \| https://youtube.com/shorts/(\S{11})$", l)
    if m and int(m[1].replace(",", "")) >= 1_000_000:
        cola[m[6]] = dict(id=m[6], grupo="viral", vistas=int(m[1].replace(",", "")), titulo=m[5])
for l in open("jobs/canal_videos.tsv", encoding="utf-8"):
    i, v, t = [x.strip() for x in l.split("|", 2)]
    if int(v.split()[0]) > 0: cola[i] = dict(id=i, grupo="nuestro", vistas=int(v.split()[0]), titulo=t)
try: hecho = {x["id"]: x for x in json.load(open(SAL, encoding="utf-8")) if x.get("a")}
except Exception: hecho = {}
def ver(x):
    if x["id"] in hecho: return {**x, "a": hecho[x["id"]]["a"]}
    b = {"contents": [{"parts": [{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + x["id"]}}, {"text": P}]}],
         "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
    for m in ["gemini-3.5-flash-lite", "gemini-flash-latest", "gemini-3.5-flash-lite"]:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY}, json=b, timeout=240)
            if r.ok:
                a = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"]); return {**x, "a": a[0] if isinstance(a, list) else a}
            print(x["id"], m, r.status_code, r.text[:120].replace("\n", " "), flush=True)
        except Exception as e: print(x["id"], m, type(e).__name__, flush=True)
        time.sleep(20)
    return x
with ThreadPoolExecutor(3) as ex: R = list(ex.map(ver, cola.values()))
json.dump(R, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("vistos", sum("a" in x for x in R), "de", len(R))
