# Gemini ve el video completo (con audio) y lista los errores con su segundo. Uso: python revisar_video.py video.mp4 salida.md
import os, sys, time, requests
K = os.environ["GEMINI_KEY"].strip(); V = sys.argv[1]; OUT = sys.argv[2]
B = "https://generativelanguage.googleapis.com"
n = os.path.getsize(V)
r = requests.post(f"{B}/upload/v1beta/files", headers={"x-goog-api-key": K, "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
    "X-Goog-Upload-Header-Content-Length": str(n), "X-Goog-Upload-Header-Content-Type": "video/mp4", "Content-Type": "application/json"},
    json={"file": {"display_name": os.path.basename(V)}}, timeout=60)
up = r.headers["X-Goog-Upload-URL"]
f = requests.post(up, headers={"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"}, data=open(V, "rb"), timeout=600).json()["file"]
while f.get("state") == "PROCESSING":
    time.sleep(10); f = requests.get(f"{B}/v1beta/{f['name']}", headers={"x-goog-api-key": K}, timeout=60).json()
P = """Eres un revisor de calidad MUY estricto de un YouTube Short animado en 3D. Tema: """ + os.environ.get("TEMA", "cómo funciona un elevador") + """.
Míralo y escúchalo completo. Lista TODOS los errores con su segundo exacto (mm:ss), en español, en viñetas, de más grave a menos grave:
1) Audio: palabras cortadas, voz que se interrumpe en las transiciones, golpes de volumen, música que tapa la voz.
2) Física y lógica: objetos que se atraviesan, que flotan, que se mueven como no lo harían en la vida real, flechas que atraviesan modelos o que no señalan nada claro.
3) Imagen: ruido, parpadeo, cortes bruscos, texto que se sale o tapa lo importante, subtítulos desfasados de la voz.
4) Datos: cualquier afirmación que sea falsa o exagerada.
5) Gancho y retención: ¿los primeros 2 segundos atrapan? ¿hay algún tramo aburrido donde la gente deslizaría?
Al final da una calificación de 0 a 100 y di si está listo para publicar (SÍ/NO). Si no encuentras errores de un tipo, dilo."""
for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]:
    try:
        r = requests.post(f"{B}/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K}, timeout=600,
            json={"contents": [{"parts": [{"file_data": {"mime_type": "video/mp4", "file_uri": f["uri"]}}, {"text": P}]}]}).json()
        txt = r["candidates"][0]["content"]["parts"][0]["text"]; open(OUT, "w").write(f"# Revisión ({m})\n\n" + txt); print(txt[:3000]); break
    except Exception as e:
        print("falló", m, str(r)[:300] if 'r' in dir() else e)
