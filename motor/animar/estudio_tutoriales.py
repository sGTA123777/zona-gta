# Gemini ve completos tutoriales profesionales (imagen y audio) y saca pasos y medidas concretas. Lista en jobs/tutoriales.json. Sale out/estudio.md
import os, time, json, requests
K = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True); N = []
def gem(parts):
    for m in ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-flash-lite-latest"]:
        for _ in range(2):
            try: r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K}, json={"contents": [{"parts": parts}], "generationConfig": {"mediaResolution": "MEDIA_RESOLUTION_LOW"}}, timeout=900)
            except Exception as e: print(m, e); continue
            if r.ok:
                t = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"].get("parts", []))
                if t.strip(): return m + "\n" + t
            print(m, r.status_code, r.text[:200]); time.sleep(20)
    return "(sin respuesta)"
for i, q in json.load(open("jobs/tutoriales.json")):
    t = gem([{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + i}}, {"text": "Mira este tutorial COMPLETO. " + q + " Solo lo que de verdad se dice o se ve, con minuto; nada inventado ni consejos generales. Valores exactos (números, nombres de nodos, huesos, cuadros). Máximo 350 palabras, en español."}]); print(i, len(t)); N.append(f"### https://www.youtube.com/watch?v={i}\n{t}\n"); time.sleep(8)
open("out/estudio.md", "w").write("\n".join(N))
