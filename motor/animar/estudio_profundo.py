# Estudio profundo: Gemini ve completos (con audio) videos de Stupy Doo y parecidos, sin usar la API de YouTube. Sale out/estudio.md
import os, time, requests
K = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True)
IDS = ["KjXBE42ov3c", "-LqXFSu9J4c", "OKagG7UJ2Wk", "Q1GSgOg6SOM", "FtOoO80hJkY", "HKP5v9FKP8Y", "8TmFrQ1jLAk", "Q6tid3R4Fug",
       "RkNtkQhWQp4", "tvz8M9tajLs", "wjdvpNX7ZzY", "XfoO8ZJLQB4", "H4JwKRNYV08", "7wohwxlpx48"]
PR = ("Mira este Short COMPLETO, imagen y audio. Responde en español, concreto, máx 380 palabras. "
      "0) Canal y título aproximado. 1) PREMISA: ¿de qué trata y cuál es la idea/gancho? ¿es explicación, construcción pieza por pieza, historia, comparación, prueba? "
      "2) GUION: transcribe o resume la narración frase por frase con su segundo (qué dice la voz y qué se ve en ese momento). "
      "3) ¿Hay historia o personaje? ¿quién habla (narrador, personaje, primera persona 'tú')? tono y humor. "
      "4) Qué tan ELABORADO es: cuántos objetos/modelos distintos, animaciones (piezas que se arman, mecanismos, órganos, fluidos, física), número de planos, transiciones. "
      "5) Sonido: música, efectos por acción, ritmo. 6) Texto en pantalla. 7) Final: ¿cómo cierra, hay loop o llamado? "
      "8) Las 3 cosas que lo hacen mucho más elaborado que un video simple de 'flecha señalando un hoyo'.")
def gem(parts):
    for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]:
        for _ in range(2):
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K},
                              json={"contents": [{"parts": parts}]}, timeout=600)
            if r.ok:
                t = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"].get("parts", []))
                if t.strip(): return t
            print(m, r.status_code, r.text[:150]); time.sleep(15)
    return "(sin respuesta)"
notas = []
for i in IDS:
    t = gem([{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + i}}, {"text": PR}]); print(i, len(t))
    notas.append(f"### https://www.youtube.com/shorts/{i}\n{t}\n"); time.sleep(5)
SI = ("Eres productor de un canal nuevo de Shorts animados en 3D (Blender por código, voz IA, inglés y español). Abajo están análisis de videos de Stupy Doo y parecidos. "
      "En español, concreto: A) ¿Qué es REALMENTE el contenido de Stupy Doo? (formatos que repite, con ejemplos). B) Estructura típica segundo a segundo. "
      "C) Por qué es más elaborado que 'una flecha señalando un hoyo' (lista concreta). D) Cómo escribe la narración (persona, tono, humor, frases tipo). "
      "E) Propón 3 conceptos de canal propio inspirados (no copia), cada uno con 8 temas de ejemplo de objetos/animales/cosas generales de EE. UU. y México, y di cuál es el más factible por código y por qué. "
      "F) Qué partes se pueden hacer por código y cuáles no.\n\n" + "\n".join(notas))
sint = gem([{"text": SI}])
open("out/estudio.md", "w").write("# Estudio profundo de Stupy Doo y parecidos\n\n## Síntesis\n\n" + sint + "\n\n## Cada video\n\n" + "\n".join(notas))
__import__("PIL.Image").Image.new("RGB", (8, 8)).save("out/miniaturas.jpg")
