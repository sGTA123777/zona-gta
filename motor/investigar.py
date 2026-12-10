# Investigación con Gemini + Google Search. jobs/investigar.txt: 1a línea etiqueta, resto = pregunta.
import os, json, time, requests
L = open("jobs/investigar.txt", encoding="utf-8").read().strip().split("\n", 1)
tag, q = L[0].strip(), L[1].strip()
KEY = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True)
P = ("Investiga en internet con Google, con información actual (fecha de hoy: " + time.strftime("%Y-%m-%d") + "). Responde en español de México, "
     "claro y práctico: primero la respuesta directa, luego los detalles con datos concretos, y di qué es seguro y qué es rumor o no confirmado. "
     "Pregunta:\n" + q)
# La búsqueda de Google de Gemini casi nunca tiene cuota (llave gratis) y entonces responde SIN internet.
# Si la pregunta es de tendencias, le pasamos los datos REALES del radar (API de YouTube) para que no invente vistas ni fechas.
import re as _re
if _re.search(r"viral|tendencia|tema|vistas|pegando|trend|explot", q, _re.I) and os.path.exists("jobs/competencia.md"):
    datos = open("jobs/competencia.md", encoding="utf-8").read().splitlines()[:90]
    P += ("\n\nDATOS REALES de la API oficial de YouTube (radar del canal; la primera línea dice cuándo se sacaron). Úsalos como fuente principal: "
          "no inventes vistas, fechas ni links que no estén aquí; si algo no está en los datos, dilo.\n" + "\n".join(datos))
out = "(Gemini no respondió)"; fuentes = []
import re
yt = re.search(r"https?://(?:www\.)?(?:youtube\.com/watch\?v=|youtu\.be/)[\w-]+", q)
PARTS = ([{"file_data": {"file_uri": yt.group(0)}}] if yt else []) + [{"text": P}]
for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]:
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY},
                      json={"contents": [{"parts": PARTS}], **({} if yt else {"tools": [{"google_search": {}}]})}, timeout=600)
    print(m, r.status_code, flush=True)
    if r.ok:
        c = r.json().get("candidates", [{}])[0]
        t = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []))
        for ch in c.get("groundingMetadata", {}).get("groundingChunks", []):
            w = ch.get("web", {}); fuentes.append(f"- [{w.get('title','')}]({w.get('uri','')})")
        if t.strip(): out = t; break
    else: print(r.text[:300], flush=True)
    time.sleep(15)
if out.startswith("(Gemini"):
    r = requests.post("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent", headers={"x-goog-api-key": KEY},
                      json={"contents": [{"parts": [{"text": P}]}]}, timeout=600)
    print("sin google", r.status_code, r.text[:200], flush=True)
    if r.ok: out = "(Búsqueda en Google sin cuota hoy; respuesta SIN internet, puede estar desactualizada)\n\n" + "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
open("out/investigacion.md", "w").write(f"# {tag}\n\n**Pregunta:** {q}\n\n{out}\n\n## Fuentes (Google)\n" + "\n".join(dict.fromkeys(fuentes)))
print(out[:3000])
