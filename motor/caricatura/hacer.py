# -*- coding: utf-8 -*-
"""Motor CARICATURA (22-dic-2026): animación 2D propia, sin clips de nadie. "motor": "caricatura".
job.json: "episodio": "ep1.js" (en motor/caricatura), "duracion": s, "lineas": [{"q","t","texto","tono"|"wav"}], "golpes": [[sfx, t, vol]], "musica", "vol_musica"
Los labios siguen el volumen real de cada voz. "solo_voces": true genera nada más las voces (out/lineaN.wav).
Uso: python motor/caricatura/hacer.py <id>            Cuadros sueltos: ... <id> --cuadros 0.5,2.8 salida.png"""
import sys, os, json, subprocess, pathlib, wave
import numpy as np
AQUI = pathlib.Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]; sys.path.insert(0, str(AQUI.parent))
import escena as E
E.VOCES.update({"beto": ("Puck", "#FFE14D", "Beto, a sweet, unlucky, exhausted Mexican office worker in his 30s, in a cartoon comedy. Expressive cartoon acting, natural Mexican Spanish, never an announcer. "),
                "jefe": ("Algenib", "#FF9A8A", "A grumpy, loud Mexican office boss in his 50s, in a cartoon comedy. Expressive cartoon acting, natural Mexican Spanish. "),
                "poli": ("Alnilam", "#8FC7FF", "A bored, deadpan Mexican street cop near retirement, in a cartoon comedy. Low, slow, dry, zero emotion, natural Mexican Spanish. ")})
vid = sys.argv[1]; job = json.load(open(RAIZ / "jobs" / vid / "job.json", encoding="utf-8")); FPS = 30
OUT = RAIZ / "out"; OUT.mkdir(exist_ok=True); T = pathlib.Path(f"/tmp/cari_{vid}"); T.mkdir(exist_ok=True); D = job["duracion"]
boca = np.zeros((2, int(D * FPS) + 2)); subs = []
for i, l in enumerate(job["lineas"]):
    f = T / f"l{i}.wav"
    if l.get("wav"):
        if not f.exists(): E.sh(f'curl -sSfL -o {T}/x{i} "{l["wav"]}" && ffmpeg -v error -y -i {T}/x{i} -ac 1 -ar 48000 {f}')
    else: E.tts(l, f)
    E.sh(f"ffmpeg -v error -y -i {f} -af silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse {T}/r{i}.wav && cp {T}/r{i}.wav {OUT}/linea{i}.wav")
    v = l.get("vel", 1.0); E.sh(f"ffmpeg -v error -y -i {T}/r{i}.wav -af atempo={v},loudnorm=I=-15:TP=-2,aresample=48000 -c:a pcm_s16le {T}/k{i}.wav")
    w = wave.open(str(T / f"k{i}.wav")); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); n = 48000 // FPS
    r = np.array([np.sqrt((a[k:k + n] ** 2).mean()) for k in range(0, len(a) - n, n)]); r = np.clip(r / (np.percentile(r, 92) + 1), 0, 1)
    k0 = int(l["t"] * FPS); fila = 0 if l["q"] == "beto" else 1
    for k, x in enumerate(r):
        if k0 + k < boca.shape[1]: boca[fila, k0 + k] = x if x > 0.13 else 0
    d = len(a) / 48000; subs.append(dict(q=l["q"], a=l["t"], b=l["t"] + max(d, 0.7) + 0.1, txt=l.get("sub", l["texto"]), color=E.VOCES[l["q"]][1])); print(f"- línea {i} {l['q']}: {l['t']:.2f} a {l['t']+d:.2f} s", flush=True)
if job.get("solo_voces"):
    open(OUT / "preparacion.md", "w").write("voces listas\n"); sys.exit()
from playwright.sync_api import sync_playwright
html = (AQUI / "base.html").read_text(encoding="utf-8").replace("/*DATOS*/", f"const BOCA={json.dumps(boca.round(2).tolist())},SUBS={json.dumps(subs, ensure_ascii=False)},D={D},JOBT={json.dumps(job.get("tiempos", {}))};")
html = html.replace("/*RIG*/", (AQUI / "rig.js").read_text(encoding="utf-8")).replace("/*EPISODIO*/", (AQUI / job["episodio"]).read_text(encoding="utf-8"))
html = html.replace("FUENTE_B64", __import__("base64").b64encode((AQUI.parent / "fonts/Poppins-Bold.ttf").read_bytes()).decode()); (T / "p.html").write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport=dict(width=1080, height=1920)); g.on("pageerror", lambda e: print("ERROR JS", e, flush=True))
    g.goto(f"file://{T}/p.html"); g.evaluate("document.fonts.load('80px Pop')")
    foto = lambda t: g.evaluate("t=>{cuadro(t);return document.querySelector('canvas').toDataURL('image/jpeg',.94).slice(23)}", t)
    import base64
    if "--cuadros" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--cuadros") + 1].split(",")]
        for i, t in enumerate(ts): (T / f"c{i:02d}.jpg").write_bytes(base64.b64decode(foto(t)))
        col = min(len(ts), 6); E.sh(f"ffmpeg -v error -y -framerate 1 -i {T}/c%02d.jpg -frames:v 1 -vf trim=end_frame={len(ts)},scale=330:-1,tile={col}x{-(-len(ts)//col)} {sys.argv[-1]}"); sys.exit()
    ff = subprocess.Popen(f"ffmpeg -v error -y -f image2pipe -framerate {FPS} -c:v mjpeg -i - -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p {T}/v.mp4", shell=True, stdin=subprocess.PIPE)
    for k in range(int(D * FPS)): ff.stdin.write(base64.b64decode(foto(k / FPS)))
    ff.stdin.close(); assert ff.wait() == 0
pistas = [(T / f"k{i}.wav", l["t"], l.get("vol", 1.0)) for i, l in enumerate(job["lineas"])] + [(AQUI.parent / f"sfx/{s}.mp3", t, v) for s, t, v in job.get("golpes", [])]
ent = f'-i {T}/v.mp4 -stream_loop -1 -i {AQUI.parent}/musica_lib/{job.get("musica", "funny")}.mp3'; mz = f"[1:a]volume={job.get('vol_musica', 0.12)}[m0];"
for i, (f, t, v) in enumerate(pistas):
    ent += f" -i {f}"; mz += f"[{i+2}:a]aformat=channel_layouts=stereo:sample_rates=48000,volume={v},adelay={int(t*1000)}:all=1[m{i+1}];"
mz += "".join(f"[m{i}]" for i in range(len(pistas) + 1)) + f"amix=inputs={len(pistas)+1}:normalize=0:duration=first,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
E.sh(f'ffmpeg -v error -y {ent} -filter_complex "{mz}" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t {D} -movflags +faststart {OUT}/short.mp4')
open(OUT / "preparacion.md", "w", encoding="utf-8").write(f"# Caricatura {vid}: {D} s\n")
if os.environ.get("GEMINI_KEY"): subprocess.run([sys.executable, str(AQUI.parent / "revisar.py"), str(OUT / "short.mp4"), str(RAIZ / "jobs" / vid / "job.json"), str(OUT / "revision.md")])
print("LISTO")
