# Ver y oír de verdad: Gemini mira tramos cortos a varios cuadros por segundo, en alta resolución y con audio. Sale out/estudio.md
import os, requests, time
os.makedirs("out", exist_ok=True); K = os.environ["GEMINI_KEY"].strip(); L = []
VID = {"M7oUKySe_20": "Zack D. Films, huérfanos del Titanic (17M)", "2Pf87WKUNFs": "onca, borracho del Titanic (27M)", "jj32su5sFaQ": "OneSmartGuy, el más listo en el Titanic (16M)", "xhdUWA01TYw": "FactoHolic, dos bombas (28M)", "Sro2eSNdGEw": "Zack D. Films, el niño que devolvió el golpe (19M)"}
P1 = """Eres director técnico de animación 3D en Blender. Mira este tramo cuadro por cuadro y OYE el audio. Contesta en español, concreto, máximo 420 palabras, con tiempos exactos. Describe la técnica, no copies el guion.
1) MODELOS: proporciones de cabeza, ojos, manos; nivel de detalle en piel, pelo, ropa (arrugas, costuras, grosor, patrones); qué los hace verse caros o baratos.
2) MATERIALES Y LUZ: ¿sombreado plano o suave?, cuántas luces y de qué color, luz de contorno, brillo en ojos y piel, sombras, oclusión, desenfoque de fondo, niebla, granulado, corrección de color.
3) ANIMACIÓN: anticipación, rebote, parpadeos, respiración, boca al hablar, mirada, dedos, ropa y pelo que se mueven; qué se queda quieto.
4) CÁMARA: lista de cada plano con segundo de inicio, tipo (cerrado, medio, abierto), movimiento y por qué corta.
5) ENTORNO: cuántos objetos hay, fondo, cuánto espacio vacío queda.
6) SONIDO: lista de efectos con su segundo, música, volumen contra la voz, tono y velocidad de la voz.
7) TEXTO en pantalla: tamaño, sitio, animación."""
def gem(parts, seg=600):
    for m in ("gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash", "gemini-3.5-flash-lite"):
        for i in range(3):
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K}, json={"contents": [{"parts": parts}], "generationConfig": {"mediaResolution": "MEDIA_RESOLUTION_HIGH"}}, timeout=seg)
            if r.ok:
                t = "".join(p.get("text", "") for p in r.json()["candidates"][0].get("content", {}).get("parts", []))
                if t.strip(): return f"({m})\n{t}"
            print(m, r.status_code, r.text[:200], flush=True)
            if r.status_code in (429, 404, 400): break
            time.sleep(20 * (i + 1))
    return "(sin respuesta)"
tr = lambda v, a, b, f: {"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + v}, "video_metadata": {"start_offset": f"{a}s", "end_offset": f"{b}s", "fps": f}}
N = []
for v, n in VID.items():
    t = gem([tr(v, 0, 22, 6), {"text": P1}]); N.append(f"## {n} https://www.youtube.com/shorts/{v}\n{t}\n"); print(n, len(t), flush=True); time.sleep(8); open("out/estudio.md", "w").write("\n".join(N))
# el nuestro, con la misma lupa
import base64; b = requests.get("https://github.com/sGTA123777/zona-gta/releases/download/zh-joughin1/video.mp4", timeout=120).content; open("/tmp/a.mp4", "wb").write(b); os.system("which ffmpeg || (sudo apt-get update -qq; sudo apt-get install -yqq ffmpeg) >/dev/null 2>&1"); os.system("ffmpeg -v error -y -i /tmp/a.mp4 -t 40 -vf scale=720:-2 -crf 26 -b:a 96k /tmp/b.mp4")
nu = {"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(open("/tmp/b.mp4", "rb").read()).decode()}, "video_metadata": {"fps": 5}}
N.append("## NUESTRO video\n" + gem([nu, {"text": P1 + "\n8) Sé duro: las 12 cosas que lo hacen verse más barato que un canal profesional, ordenadas por impacto, y cómo arreglar cada una en Blender por código. 9) ¿Se oye algún corte en la voz cerca del segundo 3? ¿algún efecto tapa la voz? di el segundo."}]))
N.append("## COMPARACIÓN\n" + gem([{"text": "Estos son análisis técnicos de Shorts 3D con decenas de millones de vistas y del nuestro. Haz un plan en español: tabla de diferencias (modelos, luz, animación, cámara, sonido) y las 15 mejoras con más impacto visual, cada una con la receta concreta para Blender por Python (nodos, valores, modificadores) y su costo de render. No halagues.\n\n" + "\n".join(N)}]))
open("out/estudio.md", "w").write("\n\n".join(N[::-1]))
