# Juez: Gemini escucha/ve varias opciones (voces, Shorts, ganchos...) y elige cuál dará más retención y vistas.
# jobs/juez.txt: 1a línea etiqueta; 2a línea contexto (qué es y para qué); luego una URL por opción (mp3/wav/mp4).
# Para no depender de una sola opinión: 3 rondas con orden revuelto y nombres distintos; se suman los puntos (Borda).
import os, sys, json, random, base64, subprocess, requests, re, time
L = [l.strip() for l in open(sys.argv[1] if len(sys.argv) > 1 else "jobs/juez.txt") if l.strip()]   # 11-dic: ruta opcional (preparar_job.py)
tag, ctx, urls = L[0], L[1], L[2:]
KEY = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True)
ops = []
for i, u in enumerate(urls):
    n = os.path.basename(u.split("?")[0]); f = f"/tmp/o{i}_{n}"; n = u.split("/download/")[-1].replace("/", "_") if "/download/" in u else n
    subprocess.run(["curl", "-sSfL", "-o", f, u], check=True)
    if n.endswith(".mp4"):
        g = f"/tmp/o{i}.mp4"; subprocess.run(f'ffmpeg -v error -y -i "{f}" -vf "scale=-2:480,fps=2" -c:v libx264 -crf 30 -preset veryfast -c:a aac -b:a 96k "{g}"', shell=True, check=True); mime = "video/mp4"
    else:
        g = f"/tmp/o{i}.mp3"; subprocess.run(f'ffmpeg -v error -y -i "{f}" -b:a 96k "{g}"', shell=True, check=True); mime = "audio/mpeg"
    ops.append((n, mime, base64.b64encode(open(g, "rb").read()).decode()))
PROMPT = """Eres un editor y estratega de YouTube Shorts en español (México/Latam) con canales de millones de vistas, muy crítico y honesto.
Contexto: {ctx}
Te doy {k} opciones etiquetadas {labs}. Evalúa CADA una pensando en el espectador real que va pasando Shorts:
- ¿Lo detiene en el primer segundo? ¿Se queda hasta el final (retención)? ¿Suena humano o a IA? ¿El tono va con el tema? ¿Dan ganas de comentar/suscribirse?
Sé duro: si todas son malas, dilo. Responde SOLO JSON:
{{"ranking": ["etiqueta mejor", ..., "peor"], "notas": {{"etiqueta": {{"retencion_1a10": n, "suena_humano_1a10": n, "porque": "1-2 frases", "mejora": "1 frase"}}}}, "ganadora_porque": "2-3 frases", "todas_malas": true|false}}"""
pts = {o[0]: 0 for o in ops}; rondas = []
for r in range(3):
    orden = ops[:]; random.Random(r * 7 + 1).shuffle(orden)
    labs = [chr(65 + i + r * 6 % 20) for i in range(len(orden))]
    parts = []
    for lab, o in zip(labs, orden): parts += [{"text": f"Opción {lab}:"}, {"inline_data": {"mime_type": o[1], "data": o[2]}}]
    parts.append({"text": PROMPT.format(ctx=ctx, k=len(orden), labs=", ".join(labs))})
    js = None
    for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.8-flash", "gemini-3.5-flash-lite"]:
        rq = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY},
                           json={"contents": [{"parts": parts}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.7}}, timeout=600)
        if rq.ok:
            try: js = json.loads(rq.json()["candidates"][0]["content"]["parts"][0]["text"]); break
            except Exception as e: print(m, "json", e, flush=True)
        else: print(m, rq.status_code, rq.text[:200], flush=True)
        time.sleep(15)
    if not js: continue
    mapa = {lab: o[0] for lab, o in zip(labs, orden)}
    rk = [mapa.get(x.replace("Opción ", "").strip()) for x in js.get("ranking", [])]
    for p, n in enumerate([x for x in rk if x]): pts[n] += len(ops) - p
    rondas.append((mapa, js))
fin = sorted(pts, key=lambda n: -pts[n])
md = [f"# Juez: {tag}\n", f"Contexto: {ctx}\n", "## Ranking final (3 rondas, orden revuelto)"]
md += [f"{i+1}. **{n}** — {pts[n]} pts" for i, n in enumerate(fin)]
for k, (mapa, js) in enumerate(rondas, 1):
    md.append(f"\n## Ronda {k}\nGanadora: {mapa.get(js.get('ranking',['?'])[0].replace('Opción ','').strip())} — {js.get('ganadora_porque','')}\nTodas malas: {js.get('todas_malas')}")
    for lab, nt in js.get("notas", {}).items():
        lab2 = lab.replace("Opción ", "").strip()
        md.append(f"- {mapa.get(lab2, lab)}: retención {nt.get('retencion_1a10')}, humano {nt.get('suena_humano_1a10')} — {nt.get('porque')} Mejora: {nt.get('mejora')}")
open("out/juez.md", "w").write("\n".join(md)); print("\n".join(md))
