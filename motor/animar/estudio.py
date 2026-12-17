# Estudio de referencias: busca Shorts animados virales (API de YouTube) y Gemini ve cada uno y lo desglosa. Sale out/estudio.md
import os, json, time, requests, re
H = {"Authorization": "Bearer " + requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
     "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]}
K = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True)
Q = ["zackdfilms", "Stupy Doo", "3d animation how it works shorts", "animación 3D cómo funciona", "para qué sirve de verdad animación 3d", "what happens inside 3d animation shorts"]
ids = []
for q in Q:  # 100 unidades cada búsqueda (cuota compartida con el radar: solo 6)
    r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "id", "q": q, "type": "video", "videoDuration": "short",
                     "order": "viewCount", "maxResults": 15}, timeout=30).json()
    ids += [i["id"]["videoId"] for i in r.get("items", [])]; print("busqueda", q, len(r.get("items", [])), r.get("error", {}).get("message", ""))
ids = list(dict.fromkeys(ids)); vids = []
for k in range(0, len(ids), 50):
    r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, params={"part": "snippet,statistics,contentDetails", "id": ",".join(ids[k:k + 50])}, timeout=30).json()
    for v in r.get("items", []):
        d = v["contentDetails"]["duration"]; m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", d); s = int(m.group(1) or 0) * 60 + int(m.group(2) or 0) if m else 999
        vids.append({"id": v["id"], "t": v["snippet"]["title"], "c": v["snippet"]["channelTitle"], "v": int(v["statistics"].get("viewCount", 0)), "s": s})
vids = [v for v in vids if v["s"] <= 75 and v["v"] >= 1_000_000]; vids.sort(key=lambda v: -v["v"])
sel, porcanal = [], {}
for v in vids:
    if porcanal.get(v["c"], 0) < 3 and len(sel) < 14: sel.append(v); porcanal[v["c"]] = porcanal.get(v["c"], 0) + 1
print("seleccion", [(v["c"], v["v"]) for v in sel])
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
notas = []
for v in sel:
    t = gem([{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + v["id"]}}, {"text": PR}])
    notas.append(f"### {v['c']} — {v['t']} ({v['v']:,} vistas, {v['s']} s)\nhttps://youtube.com/shorts/{v['id']}\n\n{t}\n")
    print("visto", v["c"], v["v"], flush=True); time.sleep(8)
sint = gem([{"text": "Estos son análisis de Shorts animados virales (millones de vistas). Sintetiza en español: "
             "A) las 12 reglas comunes más importantes para que un Short animado 3D se vea profesional y se vuelva viral; "
             "B) qué estilo visual concreto conviene copiar si el video se hace con Blender por código, sin animador humano (personajes simples o sin personajes); "
             "C) los 10 errores que lo hacen verse barato o 'hecho con IA'; D) 10 ideas de temas que funcionaron. Sé concreto.\n\n" + "\n".join(notas)}])
open("out/estudio.md", "w").write("# Estudio de Shorts animados virales\n\n## Síntesis\n\n" + sint + "\n\n## Cada video\n\n" + "\n".join(notas))
print(sint[:3000])
