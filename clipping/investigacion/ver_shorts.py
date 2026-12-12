# Analiza Shorts por link con Gemini (gratis) y deja el resultado en clipping/investigacion/resultado_<lista>.md
import os, sys, time, requests
KEY = os.environ["GEMINI_KEY"]
lista = sys.argv[1]
prompt = open(sys.argv[2]).read()
out = []
for linea in open(lista):
    linea = linea.strip()
    if not linea or linea.startswith("#"):
        continue
    vid, nota = (linea.split(" ", 1) + [""])[:2]
    body = {"contents": [{"parts": [{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={vid}"}}, {"text": prompt}]}]}
    txt = "SIN RESPUESTA"
    for intento in range(4):
        m = ["gemini-3.8-flash", "gemini-flash-latest"][intento % 2]
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                          headers={"x-goog-api-key": KEY}, json=body, timeout=600)
        if r.ok:
            try:
                txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]; break
            except Exception as e:
                txt = f"ilegible {e}"
        else:
            txt = f"{m} {r.status_code} {r.text[:200]}"; time.sleep(20)
    out.append(f"## {vid} — {nota}\nhttps://youtube.com/shorts/{vid}\n\n{txt}\n")
    print(vid, len(txt))
open(lista.replace(".txt", "_resultado.md"), "w").write("\n".join(out))
