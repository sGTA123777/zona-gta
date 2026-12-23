# Hace un Short completo en GitHub Actions:  python hacer.py <id>
import sys, os, json, re, subprocess, base64, time, pathlib, requests
vid = sys.argv[1]; os.environ["ZG_JOB"] = vid
AQUI = pathlib.Path(__file__).resolve().parent; os.chdir(AQUI)
job = json.load(open(AQUI.parent / "jobs" / vid / "job.json", encoding="utf-8"))
OUT = AQUI.parent / "out"; OUT.mkdir(exist_ok=True)
def salir(r):   # 23-dic: avisos de calidad (motor/calidad.py) para los motores aparte; nunca bloquean
    if r == 0: subprocess.run([sys.executable, "calidad.py", "../out/short.mp4", "../out/calidad.md"])
    sys.exit(r)
if job.get("motor") == "cine":   # 22-dic: edición de cine (motor/cine.py + jobs/<id>/edicion.py)
    salir(subprocess.run([sys.executable, "cine.py", vid]).returncode)
if job.get("motor") == "caricatura":   # 22-dic: animación propia (motor/caricatura)
    if not job.get("solo_voces"): subprocess.run("python -m playwright install --with-deps chromium", shell=True, check=True)
    salir(subprocess.run([sys.executable, "caricatura/hacer.py", vid]).returncode)
if job.get("motor") == "escena":   # 22-dic: escenas con diálogo, sin narrador (motor/escena.py)
    if job.get("audio") == "doblaje":
        subprocess.run("pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu && pip install -q demucs", shell=True, check=True)
    salir(subprocess.run([sys.executable, "escena.py", vid]).returncode)
import re as _re
def pron(t):  # solo para la voz: se pronuncia en español; subtítulos siguen diciendo "GTA"
    t = _re.sub(r"\bGTA\s*VI\b", "ge te a seis", t)
    t = _re.sub(r"\bGTA\s*(\d+)", lambda m: "ge te a " + {"5":"cinco","6":"seis","4":"cuatro","3":"tres"}.get(m.group(1), m.group(1)), t)
    t = _re.sub(r"\bCJ\b", "Si Yei", t)
    return _re.sub(r"\bGTA\b", "ge te a", t)
def sh(c): print("+", c[:160], flush=True); subprocess.run(c, shell=True, check=True)

# 1) Fuentes: links de vidIQ (storage) o de X/otros con yt-dlp
os.makedirs("src_in", exist_ok=True)
for nombre, url in job["fuentes"].items():
    dst = f"src_in/{nombre}"
    if os.path.exists(dst): continue
    if "storage.googleapis.com" in url or url.endswith(".mp4"):
        sh(f'curl -sSfL -o "{dst}" "{url}"')
    else:
        sh(f'yt-dlp -q -f "bv*[height<=2160]+ba/b" --merge-output-format mp4 -o "{dst}" "{url}"')
    wh = subprocess.run(f'ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "{dst}"', shell=True, capture_output=True, text=True).stdout.strip()
    print("resolucion", nombre, wh, flush=True)
    w, h = (int(x) for x in wh.split(",")[:2])
    if min(w, h) < 1080 and not job.get("permitir_baja_calidad"):
        raise SystemExit(f"CALIDAD BAJA: {nombre} es {w}x{h}. Usa una fuente de 1080p o más (busca otro video).")

# 1b) Sonido del juego SIN voces (10-dic): "quitar_voces": true separa con Demucs las voces/diálogos de cada fuente de
#     "audio_juego" y deja solo golpes, autos, ambiente y gritos sin palabras. Así se oye el juego bajo la narración
#     sin romper la regla de "nada de voces en inglés".
if job.get("quitar_voces") and job.get("audio_juego"):
    sh("pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu && pip install -q demucs")
    for nombre in job["audio_juego"]:
        src = f"src_in/{nombre}"
        if not os.path.exists(src): continue
        base = pathlib.Path(nombre).stem
        sh(f'ffmpeg -v error -y -i "{src}" -vn -ac 2 -ar 44100 /tmp/{base}.wav')
        sh(f"python -m demucs --two-stems=vocals -n htdemucs -o /tmp/sep /tmp/{base}.wav")
        sin = f"/tmp/sep/htdemucs/{base}/no_vocals.wav"
        sh(f'ffmpeg -v error -y -i "{src}" -i {sin} -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest /tmp/{base}_sv.mp4 && mv /tmp/{base}_sv.mp4 "{src}"')
        print("sin voces:", nombre, flush=True)

# 2) Canción (opcional): link de vidIQ de un video de YouTube -> mp3
if job.get("cancion_url"):
    os.makedirs("musica", exist_ok=True)
    sh(f'curl -sSfL -o /tmp/cancion.mp4 "{job["cancion_url"]}" && ffmpeg -v error -y -i /tmp/cancion.mp4 -vn -ac 2 -ar 48000 -b:a 192k musica/{vid}.mp3')
    job["song"] = f"musica/{vid}.mp3"
    p = AQUI.parent / "jobs" / vid / "job.json"; j2 = json.load(open(p, encoding="utf-8")); j2["song"] = job["song"]; json.dump(j2, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 3) Voz: ElevenLabs (voz_url) si viene; si falla, Gemini TTS
os.makedirs("voces_ext", exist_ok=True)
ok = False
if job.get("voz_url"):
    try:
        sh(f'curl -sSfL --retry 3 -o /tmp/voz_el.mp3 "{job["voz_url"]}"')
        sh(f"ffmpeg -v error -y -i /tmp/voz_el.mp3 -ac 1 -ar 48000 voces_ext/{vid}.wav")
        ok = True; print("voz: ElevenLabs OK", flush=True)
    except Exception as e: print("voz: ElevenLabs falló, uso Gemini:", e, flush=True)
if not ok:
    os.makedirs("voces_ext", exist_ok=True)
    key = os.environ["GEMINI_KEY"].strip()
    body = {"model": "gemini-3.8-flash-tts",
            "input": [{"type": "user_input", "content": [{"type": "text", "text": pron(job["texto"]), "annotations": [{"type": "speech_metadata",
                       "style": job.get("voz_estilo", "Native Mexican Spanish speaker (Mexico, northern accent ok), a real 20-something gamer telling a friend something wild he just saw in GTA 6. Natural storytelling, NOT an announcer, NOT a commercial: relaxed but excited, genuine surprise on the reveal, small natural pauses before the twist, slightly faster on connectors like 'así que', 'pero', 'y luego', a little laugh in the voice when something is funny, lower and slower on the final question. Casual Mexican intonation, imperfect and human.")}]}]}],
            "response_format": {"type": "audio"},
            "generation_config": {"temperature": float(job.get("voz_temp", 1.75)), "speech_config": [{"voice": job.get("voz_nombre", "Sadaltager")}]}}
    def buscar(o):
        if isinstance(o, dict):
            d = o.get("data")
            if isinstance(d, str) and len(d) > 1000: return d
            o = list(o.values())
        if isinstance(o, list):
            for x in o:
                v = buscar(x)
                if v: return v
    data = None
    for intento in range(4):
        r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", headers={"x-goog-api-key": key, "Content-Type": "application/json"}, data=json.dumps(body), timeout=300)
        if r.status_code == 200:
            data = buscar(r.json())
            if data: break
        print("voz: intento", intento, r.status_code, r.text[:300], flush=True)
        if "temperature" in r.text: body["generation_config"].pop("temperature", None)
        time.sleep(20)
    if not data: raise SystemExit("No se pudo generar la voz")
    raw = base64.b64decode(data); open("/tmp/voz.bin", "wb").write(raw)
    sh(f"ffmpeg -v error -y -i /tmp/voz.bin -ac 1 -ar 24000 voces_ext/{vid}.wav || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/voz.bin voces_ext/{vid}.wav")
if job.get("voz_vel") and float(job["voz_vel"]) != 1.0:   # <1 = más lento sin cambiar el tono
    sh(f"ffmpeg -v error -y -i voces_ext/{vid}.wav -filter:a atempo={float(job['voz_vel'])} /tmp/voz_v.wav && mv /tmp/voz_v.wav voces_ext/{vid}.wav")
if job.get("voz_gapless"):   # recorta pausas largas (>0.25 s) a ~0.12 s, como los editores de Shorts
    sh(f"ffmpeg -v error -y -i voces_ext/{vid}.wav -af silenceremove=stop_periods=-1:stop_duration=0.25:stop_threshold=-38dB:stop_silence=0.12 /tmp/voz_g.wav && mv /tmp/voz_g.wav voces_ext/{vid}.wav")
sh(f"cp voces_ext/{vid}.wav {OUT}/voz.wav")

# 4) Alinear, clips, plan, video
sh(f"python v4/align4.py {vid}")
sh("python v4/mkclips21.py")
sh(f"python v4/plan4.py {vid}")
sh(f"python v4/make4.py {vid}")
final = next(pathlib.Path("out/v4").glob(f"ZONA_GTA_{vid}_*.mp4"))
if job.get("insertos"):   # momentos reales del streamer (su audio) dentro del Short narrado
    sh(f'python v4/insertos.py "{final}" build4/{vid}/words.json ../jobs/{vid}/job.json src_in /tmp/con_insertos.mp4 && cp /tmp/con_insertos.mp4 "{final}"')
sh(f'cp "{final}" {OUT}/short.mp4')
sh(f"cp build4/{vid}/words.json build4/{vid}/timeline.json {OUT}/")
subprocess.run(f"python revisar.py {OUT}/short.mp4 ../jobs/{vid}/job.json {OUT}/revision.md", shell=True)  # Gemini lo revisa como espectador
tl = json.load(open(f"build4/{vid}/timeline.json"))
dur = tl["duration"]; ts = [0.3, 1.2] + [round(s["t0"] + 0.4, 2) for s in tl["shots"]][:10] + [round(dur - 0.5, 2)]
for i, t in enumerate(ts):
    subprocess.run(f"ffmpeg -v error -y -ss {t} -i {OUT}/short.mp4 -frames:v 1 -vf scale=540:-2 -q:v 3 {OUT}/cuadro_{i:02d}_{t:05.2f}.jpg", shell=True)
json.dump({"id": vid, "duracion": dur, "escuchado": json.load(open(f"build4/{vid}/words.json")).get("heard")}, open(OUT / "info.json", "w"), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, "calidad.py", str(OUT / "short.mp4"), str(OUT / "calidad.md")])
print("LISTO", final, round(final.stat().st_size / 1e6, 1), "MB")
