# Gemini ve completos los Shorts virales de historia y los compara con nuestro video (release zh-<etiqueta>). Sale out/estudio.md
import os, time, requests, base64, glob
K = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True)
IDS = ["b2WsteyKl9o", "4OPdrOaaXsQ", "v2N-L9knqCU", "XS9a0okBvKg", "W1DUp8Pt7yM", "iekzCvTqxn8", "tPO4i9-5ySo", "fqZ06nXeqtY"]
NUESTRO = "https://github.com/sGTA123777/zona-gta/releases/download/zh-joughin1/video.mp4"
PR = ("Mira este Short COMPLETO, imagen y audio, y contesta en español, concreto, máx 330 palabras, midiendo de verdad (con segundos). "
      "1) Los primeros 3 segundos: qué se ve cuadro por cuadro, qué dice la voz exactamente y qué texto hay. "
      "2) Ritmo: cuántos planos tiene en total, duración promedio de cada plano, y cuántas palabras por minuto dice la voz. "
      "3) Movimiento: qué se mueve en cada plano (cámara, personaje, efectos). ¿Hay algún plano quieto? "
      "4) Estructura: cada cuándo mete una sorpresa o pregunta nueva; cómo mantiene la curiosidad. "
      "5) Sonido: música, efectos, silencios. 6) Subtítulos: tamaño, posición, palabras por vez, colores. "
      "7) Final: última frase, ¿hace loop? 8) Las 3 cosas concretas que más ayudan a que la gente no se vaya.")
def gem(parts):
    for m in ["gemini-3.5-flash-lite", "gemini-flash-lite-latest", "gemini-3.8-flash"]:
        for _ in range(2):
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K}, json={"contents": [{"parts": parts}]}, timeout=600)
            if r.ok:
                t = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"].get("parts", []))
                if t.strip(): return t
            print(m, r.status_code, r.text[:150]); time.sleep(15)
    return "(sin respuesta)"
notas = []
for i in IDS:
    t = gem([{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + i}}, {"text": PR}]); print(i, len(t)); notas.append(f"### https://www.youtube.com/shorts/{i}\n{t}\n"); time.sleep(5)
v = requests.get(NUESTRO, timeout=120).content; print(len(v)); os.makedirs("/tmp/v", exist_ok=True); open("/tmp/v/a.mp4", "wb").write(v)
os.system("which ffmpeg || (sudo apt-get update -qq; sudo apt-get install -yqq ffmpeg) >/dev/null 2>&1"); os.system("ffmpeg -v error -y -i /tmp/v/a.mp4 -vf scale=432:-2 -crf 30 -b:a 64k /tmp/v/b.mp4"); b = base64.b64encode(open("/tmp/v/b.mp4", "rb").read()).decode()
open("out/estudio.md", "w").write("\n".join(notas)); sint = gem([{"inline_data": {"mime_type": "video/mp4", "data": b}}, {"text": "Este es NUESTRO Short (animado por código en Blender; no podemos usar video generado). Abajo están los análisis de Shorts de historia con millones de vistas. Compara con honestidad, sin halagos, en español y concreto: "
      "A) Tabla: nuestro video contra ellos en duración, planos, segundos por plano, palabras por minuto, gancho. B) ¿En qué segundo exacto del nuestro se iría la gente y por qué? (lista de los 5 peores momentos). "
      "C) ¿Qué frases del guion quitarías o acortarías para que dure cerca de 60 segundos sin perder la historia? Escribe el guion corregido línea por línea. D) Los 8 cambios que más subirían la retención, ordenados por impacto, cada uno factible por código. E) Errores visuales que notes, con segundo.\n\n" + "\n".join(notas)}])
open("out/estudio.md", "w").write("# Virales de historia contra el nuestro\n\n## Comparación\n\n" + sint + "\n\n## Cada video\n\n" + "\n".join(notas))
__import__("PIL.Image").Image.new("RGB", (8, 8)).save("out/miniaturas.jpg")
