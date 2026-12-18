# Estudio de referencias: busca Shorts animados virales (API de YouTube) y Gemini ve cada uno y lo desglosa. Sale out/estudio.md
import os, json, time, requests, re
H = {"Authorization": "Bearer " + requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
     "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]}
K = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True)
MODO = open("jobs/estudio.txt").read().split()[1] if len(open("jobs/estudio.txt").read().split()) > 1 else "general"
Q = ["zackdfilms", "Stupy Doo", "3d animation how it works shorts", "animación 3D cómo funciona", "para qué sirve de verdad animación 3d", "what happens inside 3d animation shorts"]
if MODO == "stupy":
    Q = ["para qué sirve de verdad", "no está de adorno animación", "por qué tiene ese hoyito", "cómo funciona por dentro animación", "objetos cotidianos secretos animación 3d"]
if MODO == "escenario": Q = []
if MODO == "temas":  # solo títulos y vistas para elegir temas (sin Gemini)
    Q = ["why does it have a hole shorts", "what is this for shorts 3d", "you've been using it wrong shorts", "zackdfilms", "why do objects have this shorts", "para qué sirve este agujero", "por qué tiene esto animación 3d"]
ids = []
for q in Q:  # 100 unidades cada búsqueda (cuota compartida con el radar: solo 6)
    r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "id", "q": q, "type": "video", "videoDuration": "short",
                     "order": "viewCount", "maxResults": 15}, timeout=30).json()
    ids += [i["id"]["videoId"] for i in r.get("items", [])]; print("busqueda", q, len(r.get("items", [])), r.get("error", {}).get("message", ""))
if MODO in ("stupy", "escenario", "temas"):  # videos del propio Stupy Doo
    ch = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "snippet", "q": "Stupy Doo", "type": "channel", "maxResults": 1}, timeout=30).json()
    cid = ch["items"][0]["id"]["channelId"]; print("canal stupy", cid, ch["items"][0]["snippet"]["title"])
    r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "id", "channelId": cid, "type": "video", "order": "date" if MODO == "escenario" else "viewCount", "maxResults": 50 if MODO == "temas" else 25}, timeout=30).json()
    stupy = [i["id"]["videoId"] for i in r.get("items", [])]; ids = stupy + ids
ids = list(dict.fromkeys(ids)); vids = []
for k in range(0, len(ids), 50):
    r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, params={"part": "snippet,statistics,contentDetails", "id": ",".join(ids[k:k + 50])}, timeout=30).json()
    for v in r.get("items", []):
        d = v["contentDetails"]["duration"]; m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", d); s = int(m.group(1) or 0) * 60 + int(m.group(2) or 0) if m else 999
        vids.append({"id": v["id"], "t": v["snippet"]["title"], "c": v["snippet"]["channelTitle"], "v": int(v["statistics"].get("viewCount", 0)), "s": s})
vids = [v for v in vids if v["s"] <= 100 and v["v"] >= {"stupy": 300_000, "escenario": 0}.get(MODO, 1_000_000)]
if MODO != "escenario": vids.sort(key=lambda v: -v["v"])
if MODO == "temas":
    open("out/estudio.md", "w").write("\n".join(f'{v["v"]:>11,} | {v["s"]:>3}s | {v["c"]} | {v["t"]}' for v in vids)); __import__("PIL.Image").Image.new("RGB", (8, 8)).save("out/miniaturas.jpg"); raise SystemExit
sel, porcanal = [], {}
for v in vids:
    lim = (10 if MODO == "escenario" else 6) if "stupy" in v["c"].lower() else 2
    if porcanal.get(v["c"], 0) < lim and len(sel) < 16: sel.append(v); porcanal[v["c"]] = porcanal.get(v["c"], 0) + 1
print("seleccion", [(v["c"], v["v"]) for v in sel])
PR2 = ("Eres director de arte 3D. Tu trabajo: describir este Short animado con tanto detalle que un artista de Blender pueda REPLICAR su estilo exacto. Español, concreto, máx 320 palabras: "
      "1) Render: ¿Eevee/Cycles/toon? materiales (brillo, rugosidad), contornos, colores dominantes con HEX aproximados, saturación. "
      "2) Fondo y escenario: ¿color liso, degradado, cuarto modelado? luces y sombras. 3) Personajes: diseño (proporciones, ojos, boca, extremidades, ropa), cómo se mueven y expresan; ¿hay narrador o personaje que habla? "
      "4) Objetos: nivel de detalle, ¿realistas o caricatura? 5) Cámara: número de planos, duración media, tipos (macro, cenital, órbita, corte transversal). "
      "6) Guion segundo a segundo en 5-8 viñetas (qué se ve, qué dice la voz). 7) Voz (tono, velocidad), música, efectos. 8) Texto/subtítulos (fuente, color, posición, animación). "
      "9) Las 3 cosas que más lo hacen verse profesional.")
PR = ("Eres director de animación 3D. Mira este Short viral completo y responde en español, breve y concreto (máx 220 palabras): "
      "1) Estilo visual exacto (tipo de render, materiales, colores, fondo, iluminación). 2) Personajes: ¿hay? ¿cómo son y cómo se animan? "
      "3) Número de planos y duración promedio por plano; movimientos de cámara. 4) Qué pasa en los primeros 2 segundos (gancho). "
      "5) Sonido: voz (¿hay narrador?), música, efectos. 6) Texto en pantalla. 7) Qué lo hace verse profesional y NO barato ni hecho con IA. "
      "8) ¿Qué partes se podrían hacer con Blender por código (objetos, mecanismos, cámara) y cuáles requieren un animador humano?")
def gem(parts, tries=3):
    for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]:
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K},
                          json={"contents": [{"parts": parts}]}, timeout=600)
        if r.ok:
            t = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"].get("parts", []))
            if t.strip(): return t
        print(m, r.status_code, r.text[:150]); time.sleep(10)
    return "(sin respuesta)"
PR3 = ("Eres director de arte 3D. Este es un Short reciente de Stupy Doo. Describe SOLO lo necesario para replicar en Blender su ESCENARIO y presentación del objeto, en español, concreto, máx 250 palabras: "
       "1) Dónde está el objeto: ¿fondo liso/degradado (color HEX), estudio infinito, cuarto, exterior? ¿qué piso/superficie? ¿qué hay alrededor? "
       "2) Luz: dirección, dureza de sombras, color, ¿hora del día? 3) ¿Realista o caricatura? materiales del objeto y del fondo. "
       "4) Cámara: ángulos y movimientos típicos (órbita, acercamiento, vista cenital, corte), cuántos planos. "
       "5) Cómo aparece y se explica el objeto (flechas, texto, piezas que se separan, mano o personaje). 6) Texto en pantalla (fuente, color, posición).")
notas = []
for v in sel:
    t = gem([{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + v["id"]}}, {"text": {"stupy": PR2, "escenario": PR3}.get(MODO, PR)}])
    notas.append(f"### {v['c']} — {v['t']} ({v['v']:,} vistas, {v['s']} s)\nhttps://youtube.com/shorts/{v['id']}\n\n{t}\n")
    print("visto", v["c"], v["v"], flush=True); time.sleep(8)
if MODO == "escenario":
    sint = gem([{"text": "Estos son análisis de los Shorts más recientes de Stupy Doo. En español: A) ¿hay un ESCENARIO que repite casi siempre? descríbelo con precisión para construirlo en Blender (fondo, piso, colores HEX, luz, realismo, cámara). B) variantes que usa según el tema y con qué frecuencia. C) cómo presenta el objeto paso a paso. D) lista de cada video: título y escenario en una línea.\n\n" + "\n".join(notas)}])
elif MODO == "stupy":
    sint = gem([{"text": "Estos son análisis detallados de Shorts de Stupy Doo y canales parecidos. Escribe en español una GUÍA DE ESTILO para replicarlo en Blender: "
                 "A) estilo visual exacto (render, materiales, paleta con HEX, fondos, luz); B) diseño de personaje si hay (proporciones, ojos, cómo se anima); "
                 "C) cámara y montaje (planos por video, duración, tipos); D) estructura de guion segundo a segundo típica; E) sonido; F) texto en pantalla; "
                 "G) qué los diferencia de un video barato; H) 15 temas de su tipo que funcionaron. Sé muy concreto.\n\n" + "\n".join(notas)}])
else: sint = gem([{"text": "Estos son análisis de Shorts animados virales (millones de vistas). Sintetiza en español: "
             "A) las 12 reglas comunes más importantes para que un Short animado 3D se vea profesional y se vuelva viral; "
             "B) qué estilo visual concreto conviene copiar si el video se hace con Blender por código, sin animador humano (personajes simples o sin personajes); "
             "C) los 10 errores que lo hacen verse barato o 'hecho con IA'; D) 10 ideas de temas que funcionaron. Sé concreto.\n\n" + "\n".join(notas)}])
try:
    from PIL import Image
    import io
    ims = []
    for v in sel:
        b = requests.get(f"https://i.ytimg.com/vi/{v['id']}/hq720.jpg", timeout=30)
        if not b.ok: b = requests.get(f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg", timeout=30)
        ims.append(Image.open(io.BytesIO(b.content)).convert("RGB").resize((480, 270)))
    hoja = Image.new("RGB", (480 * 4, 270 * ((len(ims) + 3) // 4)))
    for k, im in enumerate(ims): hoja.paste(im, (480 * (k % 4), 270 * (k // 4)))
    hoja.save("out/miniaturas.jpg", quality=85)
except Exception as e: print("miniaturas falla", e)
open("out/estudio.md", "w").write("# Estudio de Shorts animados virales\n\n## Síntesis\n\n" + sint + "\n\n## Cada video\n\n" + "\n".join(notas))
print(sint[:3000])
