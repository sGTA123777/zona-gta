# -*- coding: utf-8 -*-
"""Motor ESCENA (22-dic-2026): el Short es una escena con diálogos, sin narrador ni karaoke. Se activa con "motor": "escena".
Sale del estudio jobs/estudio.md: 11 % de los virales de 1M+ lleva narrador; los nuestros, 93 %.
job.json:
  "brutas":  {"v1": "url mp4"}
  "recorte": {"v1": [x, y, ancho, alto]}        solo la imagen del juego (sin títulos de otros)
  "cortes":  [["v1", ini, fin], ...]            en orden; segundos de la fuente
  "titulo":  "una línea corta"                  la situación, arriba
  "audio":   "doblaje" | "original"             doblaje = quita las voces y pone las nuestras; original = se oye la escena
  "lineas":  [{"q": "lucia", "t": 0.2, "max": 3.3, "texto": "...", "sub": "(opcional)", "tono": "..."}]   t = segundo del Short terminado
  "subs":    [[t0, t1, "texto"], ...]           subtítulos propios (si no, salen de cada línea)
  "musica":  "triste", "vol_musica": 0.5        de motor/musica_lib (opcional);  "solo_voces": true = nada más las voces
  "golpes":  [["boom", 12.3, 0.6]]              sonidos de motor/sfx (opcional)
Uso: python motor/escena.py <id> [--voz-falsa]   (la voz falsa es para probar el montaje sin gastar cuota)"""
import os, sys, json, re, base64, subprocess, time, pathlib, requests
from PIL import Image, ImageDraw, ImageFont
AQUI = pathlib.Path(__file__).resolve().parent; RAIZ = AQUI.parent; W, H, FPS = 1080, 1920, 30
VOCES = {"narrador": ("Orus", "#FFFFFF", "A 24-year-old Mexican man quietly telling a friend something that hurt him. Warm, slightly raspy, intimate, close to the mic, restrained sadness, natural pauses. Not an announcer, not dramatic. "),
         "lucia": ("Kore", "#FF8AD0", "A Mexican woman in her late 20s, sharp, theatrical, funny when angry. Real couple argument, natural Mexican Spanish, not an announcer. "),
         "jason": ("Puck", "#8FD3FF", "A laid-back Mexican man in his late 20s, dry deadpan, caught red-handed by his girlfriend. Natural Mexican Spanish, not an announcer. "),
         "leyenda": ("Orus", "#FFFFFF", "A young Mexican guy telling his friends a creepy urban legend at night: low, tense, unhurried but never slow, then relieved and amused at the end. Not an announcer. "),
         "chisme": ("Algenib", "#FFFFFF", "A Mexican guy in his twenties telling his best friend a juicy, unbelievable story about a guy who tried to cheat on his girlfriend. Close to the mic, playful, mocking, amused, natural Mexican Spanish, quick but relaxed, with real little pauses before each punchline and a slightly lower, serious tone when things get creepy. Never an announcer, never shouting. "),
         "chavo": ("Puck", "#FFFFFF", "A 17-year-old Mexican boy telling his friends at school the most embarrassing and hilarious thing his mom ever did to him. Fast, expressive, theatrical, incredulous, laughs at himself, real pauses before the punchlines. Not an announcer. "),
         "mama": ("Gacrux", "#FF8AD0", "A 45-year-old Mexican mom, warm but terrifying, totally calm, the kind of calm that scares her kids. Real everyday mom, not an announcer, not an actress. Clear pause of two seconds between each sentence. "),
         "cuentista": ("Orus", "#FFFFFF", "A 24-year-old Mexican guy telling his friends a hilarious true story, amused, energetic, quick, trying not to laugh. Not an announcer. "),
         "otro": ("Fenrir", "#FFFFFF", "A Mexican man, natural comedic acting, not an announcer. ")}


def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"FALLÓ: {c[:200]}\n{r.stderr[-600:]}")
    return r.stdout


def dur(f): return float(sh(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{f}"'))


def dato_audio(o):
    if isinstance(o, dict):
        if isinstance(o.get("data"), str) and len(o["data"]) > 1000: return o["data"]
        o = list(o.values())
    for x in o if isinstance(o, list) else []:
        if v := dato_audio(x): return v


def tts(l, f):
    voz, _, estilo = VOCES[l["q"]]
    b = {"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": re.sub(r"\bGTA\b", "ge te a", l["texto"]),
         "annotations": [{"type": "speech_metadata", "style": estilo + l.get("tono", "")}]}]}], "response_format": {"type": "audio"},
         "generation_config": {"speech_config": [{"voice": l.get("voz", voz)}]}}
    def guarda(d):
        open("/tmp/l.bin", "wb").write(base64.b64decode(d))
        try: sh(f"ffmpeg -v error -y -i /tmp/l.bin -ac 1 -ar 48000 {f}")
        except SystemExit: sh(f"ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/l.bin -ar 48000 {f}")
    H = {"x-goog-api-key": os.environ["GEMINI_KEY"].strip()}; G = "https://generativelanguage.googleapis.com/v1beta/"
    for i in range(3):
        r = requests.post(G + "interactions", json=b, headers=H, timeout=300)
        if r.ok and (d := dato_audio(r.json())): return guarda(d)
        print("voz", i, r.status_code, r.text[:120], flush=True)
        if "per day" in r.text: break   # cuota del día: esperar no sirve, se cambia de modelo
        time.sleep(25)
    # 22-dic: la voz gratis da 10 peticiones al día por modelo; los demás modelos de voz tienen su propia cuota y la misma voz
    ms = [m["name"].split("/")[1] for m in requests.get(G + "models?pageSize=1000", headers=H, timeout=60).json().get("models", []) if "tts" in m["name"] and "3.8-flash-tts" not in m["name"]]
    print("otros modelos de voz:", ms, flush=True)
    for m in sorted(ms, reverse=True):
        r = requests.post(G + f"models/{m}:generateContent", headers=H, timeout=300, json={"contents": [{"parts": [{"text": f"Voice direction: {estilo}{l.get('tono', '')}\nSay exactly this in Mexican Spanish: {l['texto']}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": l.get("voz", voz)}}}}})
        if r.ok and (d := dato_audio(r.json())): print("voz con", m, flush=True); return guarda(d)
        print("voz", m, r.status_code, r.text[:120].replace("\n", " "), flush=True)
    raise SystemExit("No se pudo generar la voz de: " + l["texto"])


def letrero(txt, f, tam, color, ancho=960):
    fu = lambda t: ImageFont.truetype(str(AQUI / "fonts/Poppins-Bold.ttf"), t)
    ls, act = [], ""
    for p in txt.split():
        if fu(tam).getlength(f"{act} {p}".strip()) > ancho and act: ls.append(act); act = p
        else: act = f"{act} {p}".strip()
    ls.append(act); alto = int(tam * 1.25)
    im = Image.new("RGBA", (W, alto * len(ls) + 24)); d = ImageDraw.Draw(im)
    for i, s in enumerate(ls): d.text((W / 2, 12 + alto * i), s, font=fu(tam), fill=color, anchor="ma", stroke_width=max(3, tam // 11), stroke_fill="black")
    im.save(f); return im.height


def main(vid, falsa=False):
    job = json.load(open(RAIZ / "jobs" / vid / "job.json", encoding="utf-8")); T = pathlib.Path(f"/tmp/escena_{vid}"); T.mkdir(exist_ok=True)
    OUT = RAIZ / "out"; OUT.mkdir(exist_ok=True); doblaje = job.get("audio", "original") == "doblaje"
    if job.get("solo_voces"):
        for i, l in enumerate(job["lineas"]): tts(l, OUT / f"linea{i}.wav"); print(f"línea {i}: {dur(OUT / f'linea{i}.wav'):.2f} s", flush=True)
        open(OUT / "preparacion.md", "w").write("voces listas\n"); return
    for n, u in job["brutas"].items():
        v = T / f"{n}.mp4"
        if not v.exists(): sh(f'curl -sSfL -o "{v}" "{u}"')
        if sh(f'ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "{v}"').strip(): sh(f'ffmpeg -v error -y -i "{v}" -vn -ac 2 -ar 48000 {T}/{n}.wav')
        else: sh(f"ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t {dur(v)} {T}/{n}.wav")
        if doblaje and not falsa:
            sh(f"python -m demucs --two-stems=vocals -n htdemucs -o {T}/sep {T}/{n}.wav && ffmpeg -v error -y -i {T}/sep/htdemucs/{n}/no_vocals.wav -ar 48000 {T}/{n}.wav")
    # Imagen: el juego casi completo (no se recorta a 9:16) sobre fondo oscuro
    ent, fc, tot = "", "", 0
    for i, (n, a, b) in enumerate(job["cortes"]):
        x, y, w, h = job["recorte"][n]; ent += f" -ss {a} -t {b - a} -i {T}/{n}.mp4 -ss {a} -t {b - a} -i {T}/{n}.wav"; tot += b - a
        fc += f"[{2*i}:v]crop={w}:{h}:{x}:{y},scale={W}:-2:flags=lanczos,fps={FPS},setsar=1[v{i}];[{2*i+1}:a]afade=t=in:d=0.02,afade=t=out:st={b-a-0.03}:d=0.03[a{i}];"
    N = len(job["cortes"]); altos = {2 * round(W * job["recorte"][n][3] / job["recorte"][n][2] / 2) for n, _, _ in job["cortes"]}
    if len(altos) > 1: raise SystemExit("Todos los recortes deben tener la misma proporción")
    alto = altos.pop(); y0 = int((H - alto) * 0.46)
    fc += "".join(f"[v{i}][a{i}]" for i in range(N)) + f"concat=n={N}:v=1:a=1[g][amb];[g]pad={W}:{H}:0:{y0}:color=0x0d0d10[p0];"
    k, cap, voces, info = 2 * N, 0, [], []
    def poner(f, y, a, b):
        nonlocal ent, fc, k, cap
        ent += f" -i {f}"; fc += f"[p{cap}][{k}:v]overlay=0:{y}:enable='between(t,{a:.2f},{b:.2f})'[p{cap+1}];"; k += 1; cap += 1
    ht = letrero(job["titulo"], T / "tit.png", 84, "white"); poner(T / "tit.png", y0 - ht - 34, 0, 999)
    for i, l in enumerate(job.get("lineas", [])):
        fin = l["t"] + l["max"]
        if doblaje:
            f = T / f"l{i}.wav"
            if falsa: sh(f"ffmpeg -v error -y -f lavfi -i sine=300:d={l['max'] * 0.9} -ar 48000 {f}")
            elif l.get("wav"): sh(f'curl -sSfL -o {T}/x{i} "{l["wav"]}" && ffmpeg -v error -y -i {T}/x{i} -ac 1 -ar 48000 {f}')
            else: tts(l, f)
            sh(f"ffmpeg -v error -y -i {f} -af silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse {T}/r{i}.wav")
            sh(f"cp {T}/r{i}.wav {OUT}/linea{i}.wav"); d0 = dur(T / f"r{i}.wav"); vel = max(1.0, d0 / l["max"])
            info.append(f"- línea {i} ({l['q']}): {d0:.2f} s, cabe {l['max']} s, velocidad x{vel:.2f}" + ("  <- MUY LARGA, acorta el texto" if vel > 1.3 else ""))
            vel = min(vel, 1.3); fin = l["t"] + d0 / vel
            sh(f"ffmpeg -v error -y -i {T}/r{i}.wav -af atempo={vel},loudnorm=I=-15:TP=-2,aresample=48000 {T}/k{i}.wav"); voces.append((T / f"k{i}.wav", l["t"], 1.0))
        if job.get("subs"): continue
        letrero(l.get("sub") or l["texto"], T / f"s{i}.png", 66, VOCES[l["q"]][1]); poner(T / f"s{i}.png", y0 + alto + 28, l["t"], tot if i == len(job["lineas"]) - 1 else min(max(fin + 0.12, l["t"] + 0.8), tot))   # el remate se queda hasta el final
    for i, (a, b, s) in enumerate(job.get("subs", [])): letrero(s, T / f"u{i}.png", 66, "white"); poner(T / f"u{i}.png", y0 + alto + 28, a, b)
    if job.get("musica"): voces.append((AQUI / f"musica_lib/{job['musica']}.mp3", 0, job.get("vol_musica", 0.5)))
    voces += [(AQUI / f"sfx/{s}.mp3", t, v) for s, t, v in job.get("golpes", [])]
    mez = f"[amb]volume={job.get('vol_ambiente', 0.8 if doblaje else 1)}[m0];"
    for i, (f, t, v) in enumerate(voces):
        ent += f" -i {f}"; mez += f"[{k}:a]aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[m{i+1}];"; k += 1
    mez += "".join(f"[m{i}]" for i in range(len(voces) + 1)) + f"amix=inputs={len(voces)+1}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aud]"
    sal = OUT / "short.mp4"
    sh(f'ffmpeg -v error -y {ent} -filter_complex "{fc}{mez}" -map "[p{cap}]" -map "[aud]" -t {tot:.3f} -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart {sal}')
    open(OUT / "preparacion.md", "w", encoding="utf-8").write("\n".join([f"# Escena {vid}: {tot:.1f} s"] + info) + "\n"); print("\n".join(info), "\nLISTO", sal)
    if not falsa: subprocess.run([sys.executable, str(AQUI / "revisar.py"), str(sal), str(RAIZ / "jobs" / vid / "job.json"), str(OUT / "revision.md")])


if __name__ == "__main__": main(sys.argv[1], "--voz-falsa" in sys.argv)
