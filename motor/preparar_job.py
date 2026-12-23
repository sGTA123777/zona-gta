# -*- coding: utf-8 -*-
"""Paso previo del workflow short (11-dic-2026): hace en la nube lo que antes eran 4-6 corridas aparte.
python motor/preparar_job.py <id>     (antes de motor/hacer.py; si el job no trae nada nuevo, no hace nada)

Campos nuevos del job.json (todos opcionales; los jobs viejos siguen igual):
  "brutas": {"v1": "url", "v2": ["url", "0:12", "0:40"]}     videos completos o un pedazo (YouTube, Twitch, X, releases...)
  "tomas":  {"hook": ["v1", seg, centro_x, y0, alto, dur, "seguir"|"", "full"|"panel"], ...}   mismo formato que motor/tomas.py
  "gancho": ["hook", "hook_b", "hook_c"]   el 1o es el nombre que usan los shots; el juez (Gemini) escoge cuál va de verdad
  "voz": "orus"                            voz oficial (Gemini Orus estilo gamer + resemble-enhance, 48 kHz) si no hay voz_url
  "voz_extra": "..."                       indicación extra de tono para esa voz
Si faltan "clips" o "montage", se arman solos a partir de "tomas" y "shots".
Deja out/preparacion.md (qué bajó, tomas borrosas, gancho ganador, voz) y out/tomas_hoja.jpg.
"""
import os, sys, json, re, base64, subprocess, shutil, time, pathlib, requests
AQUI = pathlib.Path(__file__).resolve().parent; RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))
vid = sys.argv[1]; PJ = RAIZ / "jobs" / vid / "job.json"
job = json.load(open(PJ, encoding="utf-8"))
OUT = RAIZ / "out"; OUT.mkdir(exist_ok=True); SRC = AQUI / "src_in"; SRC.mkdir(exist_ok=True)
md = [f"# Preparación {vid}", ""]
def sh(c, **k): print("+", c[:160], flush=True); return subprocess.run(c, shell=True, **k)
def fin(msg=None):
    open(OUT / "preparacion.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if msg: raise SystemExit(msg)

if job.get("motor") in ("escena", "caricatura", "cine") or not any(k in job for k in ("brutas", "tomas", "gancho", "voz")):
    print("job sin campos nuevos: nada que preparar"); sys.exit(0)

# 1) Fuentes brutas, todas en paralelo y con varios métodos
locales = {}
if job.get("brutas"):
    from fuentes import bajar, fila_md
    from concurrent.futures import ThreadPoolExecutor
    def uno(kv):
        n, u = kv
        u, a, b = (u, None, None) if isinstance(u, str) else (u[0], u[1] if len(u) > 2 else None, u[2] if len(u) > 2 else None)
        return bajar(n, u, "/tmp/brutas", a, b)
    with ThreadPoolExecutor(4) as ex:
        R = list(ex.map(uno, job["brutas"].items()))
    md += ["## Fuentes", "| nombre | estado | cómo | resolución | duración | nota |", "|---|---|---|---|---|---|"] + [fila_md(r) for r in R] + [""]
    malas = [r["nombre"] for r in R if not r["ok"]]
    locales = {r["nombre"]: f"/tmp/brutas/{r['nombre']}.mp4" for r in R if r["ok"]}
    if malas: fin("NO SE PUDIERON BAJAR: " + ", ".join(malas) + " (cambia esas fuentes)")

# 2) Tomas 9:16 nítidas (motor/tomas.py, sin subir nada)
if job.get("tomas"):
    cfg = {"dir": vid, "fuentes": {**locales, **{k: str(SRC / k) for k in job.get("fuentes_locales", [])}}, "tomas": job["tomas"], "luz": job.get("luz", 88)}
    falta = sorted({t[0] for t in job["tomas"].values()} - set(cfg["fuentes"]))
    if falta: fin("Las tomas usan fuentes que no están en 'brutas': " + ", ".join(falta))
    json.dump(cfg, open(f"/tmp/tomas_{vid}.json", "w"))
    r = sh(f"python {AQUI}/tomas.py /tmp/tomas_{vid}.json", capture_output=True, text=True, env={**os.environ, "TOMAS_LOCAL": "1"})
    print(r.stdout[-3000:], r.stderr[-1500:], flush=True)
    lineas = [l for l in r.stdout.splitlines() if l.startswith(("ok ", "BORROSO", "luz "))]
    md += ["## Tomas"] + [f"- {l}" for l in lineas] + [""]
    if r.returncode: fin("tomas.py falló: " + r.stderr[-300:])
    for n in job["tomas"]:
        shutil.copy(f"/tmp/tomas/{vid}/{n}.mp4", SRC / f"{n}.mp4")
    if os.path.exists(f"/tmp/tomas/{vid}/hoja.jpg"): shutil.copy(f"/tmp/tomas/{vid}/hoja.jpg", OUT / "tomas_hoja.jpg")
    borr = [l.split()[1].rstrip(":") for l in lineas if l.startswith("BORROSO")]
    if borr and not job.get("permitir_borroso"): fin("TOMAS BORROSAS: " + ", ".join(borr) + " (reemplázalas o recorta menos)")
    clips = job.setdefault("clips", {})
    for n in job["tomas"]:
        clips.setdefault(n, [f"{n}.mp4", 0.0, 0.5, 1.0, "recorte", 0])

# 3) Gancho: el juez escoge cuál de las tomas candidatas detiene más el dedo
g = job.get("gancho") or []
if len(g) > 1:
    os.makedirs("/tmp/g", exist_ok=True)
    for n in g:
        sh(f'ffmpeg -loglevel error -y -t 2 -i "{SRC}/{n}.mp4" -an -c:v libx264 -crf 20 -preset veryfast /tmp/g/g_{n}.mp4')
    open("/tmp/juez_g.txt", "w").write(f"gancho{vid}\nPrimeros 2 segundos (sin voz) de un Short de GTA en español. El espectador va deslizando el feed de Shorts: "
        "¿cuál opción hace que MÁS gente deje de deslizar y se quede? Califica solo el poder de detener el dedo: movimiento, cara con emoción, conflicto, "
        "algo raro o impactante, nitidez. Lo lento, oscuro, lejano o de contexto pierde.\n" + "\n".join(f"file:///tmp/g/g_{n}.mp4" for n in g) + "\n")
    r = sh(f"cd {RAIZ} && python motor/juez.py /tmp/juez_g.txt", capture_output=True, text=True)
    m = re.search(r"^1\. \*\*g_(.+?)\.mp4\*\*", open(OUT / "juez.md").read() if (OUT / "juez.md").exists() else "", re.M)
    gana = m.group(1) if m else g[0]
    if gana != g[0]:
        shutil.copy(SRC / f"{g[0]}.mp4", SRC / f"{g[0]}_original.mp4"); shutil.copy(SRC / f"{gana}.mp4", SRC / f"{g[0]}.mp4")
    md += ["## Gancho", f"- Ganó **{gana}** (de {', '.join(g)})" + ("" if m else " — el juez no respondió, se queda la primera"), ""]
    if (OUT / "juez.md").exists(): shutil.move(OUT / "juez.md", OUT / "juez_gancho.md")

# 4) Voz oficial: Orus estilo gamer + resemble-enhance
if job.get("voz") == "orus" and not job.get("voz_url"):
    def pron(t):
        t = re.sub(r"\bGTA\s*VI\b", "ge te a seis", t)
        t = re.sub(r"\bGTA\s*(\d+)", lambda m: "ge te a " + {"5": "cinco", "6": "seis", "4": "cuatro", "3": "tres"}.get(m.group(1), m.group(1)), t)
        t = re.sub(r"\bCJ\b", "Si Yei", t); t = re.sub(r"\bNPCs?\b", "ene pe ces", t)
        return re.sub(r"\bGTA\b", "ge te a", t)
    estilo = ("A 24-year-old Mexican gamer YouTuber with a slightly raspy, mid-low voice, telling his viewers something wild he just found in GTA 6. "
              "Energetic but relaxed, fast natural pace, real excitement in the voice, small laugh-like breath on the surprising part, short suspense pause "
              "before the reveal. Real person talking into his mic, not an announcer, not a narrator, not reading. " + job.get("voz_extra", "")).strip()
    body = {"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": pron(job["texto"]),
            "annotations": [{"type": "speech_metadata", "style": estilo}]}]}], "response_format": {"type": "audio"},
            "generation_config": {"temperature": 1.5, "speech_config": [{"voice": "Orus"}]}}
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
    for i in range(4):
        rr = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", timeout=300, data=json.dumps(body),
                           headers={"x-goog-api-key": os.environ["GEMINI_KEY"].strip(), "Content-Type": "application/json"})
        if rr.ok and (data := buscar(rr.json())): break
        print("voz intento", i, rr.status_code, rr.text[:200], flush=True); time.sleep(15)
    if not data: fin("No se pudo generar la voz Orus")
    open("/tmp/orus.bin", "wb").write(base64.b64decode(data)); os.makedirs("/tmp/orus_raw", exist_ok=True)
    sh("ffmpeg -v error -y -i /tmp/orus.bin -ac 1 -ar 24000 /tmp/orus_raw/voz.wav || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/orus.bin /tmp/orus_raw/voz.wav", check=True)
    mejor = "normal"
    # resemble-enhance no instala en Python 3.12: va en un entorno aparte con 3.11 (como el workflow voces)
    sh("(python3.11 -m venv /tmp/re && /tmp/re/bin/pip install -q resemble-enhance) > /tmp/re_pip.log 2>&1 || tail -5 /tmp/re_pip.log; "
       "mkdir -p /tmp/orus_enh && timeout 900 /tmp/re/bin/resemble-enhance /tmp/orus_raw /tmp/orus_enh --device cpu --nfe 64 --lambd 0.1 2>&1 | tail -3")
    src = "/tmp/orus_enh/voz.wav" if os.path.exists("/tmp/orus_enh/voz.wav") else "/tmp/orus_raw/voz.wav"
    if src.startswith("/tmp/orus_enh"): mejor = "mejorada (resemble-enhance)"
    sh(f"ffmpeg -v error -y -i {src} -ar 48000 -ac 1 -b:a 192k /tmp/voz_orus.mp3", check=True)
    shutil.copy("/tmp/voz_orus.mp3", OUT / "voz.mp3")
    job["voz_url"] = "file:///tmp/voz_orus.mp3"
    md += ["## Voz", f"- Orus gamer, {mejor}", ""]

# 5) Clips/montage automáticos y job listo para hacer.py
job.setdefault("fuentes", {})
if job.get("shots") and not job.get("montage"):
    job["montage"] = [s[1] for s in job["shots"]] + ([job["shots"][0][1]] if job.get("loop") else [])
json.dump(job, open(PJ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
md.append("Preparación OK")
fin()
