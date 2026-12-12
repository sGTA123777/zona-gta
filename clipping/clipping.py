#!/usr/bin/env python3
"""Clipping de directos de Twitch para campañas de Content Rewards. NO publica nada.

python clipping/clipping.py jobs/clipping.txt out
jobs/clipping.txt: línea 1 = etiqueta; luego una orden por línea:
  momentos <campaña> [url_vod] [inicio fin]          picos del chat + revisión de Gemini
  cortar   <campaña> <nombre> <url_vod> <inicio> <fin>   clip 9:16 con subtítulos + ficha
Tiempos en hh:mm:ss. <campaña> = archivo en clipping/campanas/ sin .json
"""
import base64, collections, json, math, os, pathlib, re, statistics, subprocess, sys, time
import requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

AQUI = pathlib.Path(__file__).resolve().parent
KEY = os.environ.get("GEMINI_KEY", "").strip()
HYPE = re.compile(r"(kekw|lul|omegalul|lmao|lol\b|\bw\b|\bl\b|pog|wtf|omg|no way|clip|ja(ja)+|jsjs|xd|\?\?\?|!!!|💀|😂|🤣)", re.I)
BOTS = {"nightbot", "streamelements", "streamlabs", "moobot", "fossabot", "wizebot", "sery_bot", "soundalerts"}


def run(cmd, **kw):
    print("+", " ".join(map(str, cmd))[:170], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def seg(t):
    s = 0.0
    for p in str(t).split(":"):
        s = s * 60 + float(p)
    return s


def hms(s):
    s = max(0, int(s))
    return "%02d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)


def campana(nombre):
    f = AQUI / "campanas" / f"{re.sub(r'[^a-zA-Z0-9_-]', '', nombre)}.json"
    return json.loads(f.read_text(encoding="utf-8"))


def avisos(c):
    """Razones para NO gastar tiempo en una campaña."""
    a = []
    if c.get("prueba"):
        a.append("CAMPAÑA DE PRUEBA: no publicar este material.")
    elif not c.get("activa"):
        a.append("Campaña marcada como pausada o sin presupuesto: confirma en Content Rewards antes de publicar.")
    t1 = c.get("publico_tier1_min", 0)
    if t1 and c.get("idioma") != "en":
        a.append(f"Exige {t1}% de público de EE. UU./Reino Unido/Canadá/Australia y los clips no están en inglés.")
    elif t1:
        a.append(f"Exige {t1}% de público de EE. UU./Reino Unido/Canadá/Australia.")
    if c.get("revisada", "") == "":
        a.append("Faltan las reglas completas (solo se ven al unirte): pégalas antes de publicar.")
    return a


def apify_url(url):
    """YouTube bloquea las descargas desde Actions: Apify da un link directo del video en 1080p."""
    A, T = "https://api.apify.com/v2", os.environ["APIFY_TOKEN"]
    r = requests.post(f"{A}/acts/solidcode~youtube-video-downloader/run-sync-get-dataset-items", params={"token": T, "timeout": 900},
                      json={"urls": [url], "quality": "1080", "format": "video", "residentialProxyMode": "disabled"}, timeout=960).json()
    it = (r or [{}])[0] if isinstance(r, list) else {}
    if not it.get("downloadUrl"):
        raise RuntimeError(f"Apify no dio el video: {json.dumps(r)[:300]}")
    return it["downloadUrl"]


_DRIVE = {}


def drive(url):
    """Link de Google Drive (compartido 'cualquiera con el enlace') -> archivo local, se baja una sola vez."""
    if url not in _DRIVE:
        import gdown
        d = pathlib.Path("/tmp/drive"); d.mkdir(exist_ok=True)
        fid = re.search(r"/d/([\w-]+)|id=([\w-]+)", url)
        fid = fid.group(1) or fid.group(2)
        _DRIVE[url] = gdown.download(f"https://drive.google.com/uc?id={fid}", str(d / f"{fid}.mp4"), quiet=True)
        if not _DRIVE[url]:
            raise RuntimeError("No se pudo bajar de Drive: revisa que esté compartido como 'cualquiera con el enlace'.")
    return _DRIVE[url]


def fuente(url):
    if "raw.githubusercontent.com" in url:     # archivo ya subido a una rama del repo
        dst = pathlib.Path("/tmp/drive") / url.rsplit("/", 1)[-1]
        dst.parent.mkdir(exist_ok=True)
        if not dst.exists():
            with requests.get(url, stream=True, timeout=600) as r:
                r.raise_for_status()
                with open(dst, "wb") as f:
                    for ch in r.iter_content(1 << 20):
                        f.write(ch)
        return str(dst)
    return drive(url) if "drive.google.com" in url else apify_url(url)


def ytdlp(url, dst, ini, fin, alto):
    if "youtu" in url or "drive.google.com" in url:
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.2f}", "-to", f"{fin:.2f}", "-i", fuente(url),
             "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", str(dst)])
        return
    run(["yt-dlp", "-q", "--no-warnings", "-f", f"best[height<={alto}]/best", "--download-sections",
         f"*{hms(ini)}-{hms(fin)}", "--force-keyframes-at-cuts", "-o", dst, url])


# ---------------------------------------------------------------- momentos
def listar(canal, filtro):
    r = subprocess.run(["yt-dlp", "--flat-playlist", "--no-warnings", "--playlist-end", "15", "-J",
                        f"https://www.twitch.tv/{canal}/{filtro}"], capture_output=True, text=True)
    try:
        return json.loads(r.stdout).get("entries") or []
    except Exception:
        print(r.stderr[-400:])
        return []


def picos(chat_json, n=10):
    d = json.load(open(chat_json, encoding="utf-8"))
    cub = collections.defaultdict(dict)   # cubeta de 5 s -> {usuario: peso}  (el spam de uno cuenta una vez)
    textos = collections.defaultdict(list)
    for m in d.get("comments", []):
        user = ((m.get("commenter") or {}).get("name") or "").lower()
        body = ((m.get("message") or {}).get("body") or "").strip()
        if not body or body.startswith("!") or user in BOTS:
            continue
        b = int(m.get("content_offset_seconds", 0) // 5)
        peso = 1 + (1 if HYPE.search(body) else 0) + (2 if re.search(r"\bclip", body, re.I) else 0)
        cub[b][user] = max(peso, cub[b].get(user, 0))
        textos[b].append(body)
    if not cub:
        return []
    lo, hi = min(cub), max(cub)
    serie = {b: sum(cub.get(b, {}).values()) for b in range(lo, hi + 1)}
    cand = []
    for b in range(lo, hi + 1):
        v = sum(serie.get(b + k, 0) for k in range(3))                       # 15 s
        base = 3 * statistics.median(serie.get(k, 0) for k in range(b - 60, b + 61, 2))  # ±5 min
        cand.append(((v - base) / math.sqrt(base + 4), v / (base + 1), b))
    out = []
    for z, veces, b in sorted(cand, reverse=True):
        t = b * 5
        if any(abs(t - o["pico"]) < 90 for o in out):
            continue
        frases = collections.Counter(x[:30] for k in range(3) for x in textos.get(b + k, []))
        # el chat reacciona unos segundos tarde: se toma bastante antes del pico
        out.append({"pico": t, "ini": max(0, t - 30), "fin": t + 12, "fuerza": round(z, 1),
                    "veces": round(veces, 1), "chat": [x for x, _ in frases.most_common(5)]})
        if len(out) == n:
            break
    return out


PROMPT = """Eres editor de clips virales de directos. Mira y escucha este fragmento ({dur} s) de un directo de {canal}.
Responde SOLO con JSON:
{{"nota": 1-10 (qué tanto engancharía a alguien que NO conoce al streamer), "que_pasa": "una frase en español",
"inicio": segundo donde debe empezar el clip, "fin": segundo donde termina justo tras el remate (15-45 s de duración),
"titulo": "título corto en {idioma}, sin clickbait falso",
"riesgos": ["cinemática sola", "spoiler de historia", "glitch/trucos/mods", "insultos graves", "música con derechos", "desnudos o gore"] solo los que SÍ aparezcan}}"""


def gemini(video, dur, canal, idioma):
    if not KEY:
        return None
    chico = str(video) + ".chico.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", "scale=-2:360,fps=2", "-c:v", "libx264", "-crf", "32",
         "-preset", "veryfast", "-c:a", "aac", "-b:a", "64k", "-ac", "1", chico])
    body = {"contents": [{"parts": [
        {"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(open(chico, "rb").read()).decode()}},
        {"text": PROMPT.format(dur=int(dur), canal=canal, idioma="inglés" if idioma == "en" else "español")}]}],
        "generationConfig": {"responseMimeType": "application/json"}}
    os.remove(chico)
    for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]:
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                          headers={"x-goog-api-key": KEY}, json=body, timeout=600)
        if r.ok:
            try:
                return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
            except Exception as e:
                print(m, "respuesta ilegible", e)
        else:
            print(m, r.status_code, r.text[:160])
            time.sleep(15)
    return None


def momentos(args, out):
    c = campana(args[0])
    if c.get("youtube") and len(args) > 1:   # un video de YouTube: Gemini lo ve completo y escoge momentos
        return momentos_video(c, args, out)
    if c.get("youtube"):           # campañas de videos de YouTube: lista los más nuevos para escoger
        r = subprocess.run(["yt-dlp", "--flat-playlist", "--no-warnings", "--playlist-end", "15", "--print",
                            "%(url)s | %(duration_string)s | %(view_count)s vistas | %(title)s",
                            f"https://www.youtube.com/{c['youtube']}/videos"], capture_output=True, text=True)
        md = [f"# Videos recientes: {c['nombre']}"] + [f"⚠ {a}" for a in avisos(c)] + ["", r.stdout or r.stderr[-400:]]
        (out / "momentos.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        print("\n".join(md))
        return
    canal = c["twitch"]
    md = [f"# Momentos: {c['nombre']} (twitch.tv/{canal})"] + [f"⚠ {a}" for a in avisos(c)]
    vod = args[1] if len(args) > 1 else None
    if not vod:
        vods = listar(canal, "videos?filter=archives&sort=time")
        md.append("\n## Directos recientes")
        md += [f"- {v.get('url')} | {hms(v.get('duration') or 0)} | {v.get('title')}" for v in vods[:8]]
        vod = vods[0].get("url") if vods else None
    md.append("\n## Clips del público más vistos (7 días)")
    md += [f"- {v.get('view_count')} vistas | {v.get('url')} | {v.get('title')}"
           for v in listar(canal, "clips?filter=clips&range=7d")[:10]]
    if vod:
        vid = re.search(r"(\d{6,})", vod).group(1)
        url = f"https://www.twitch.tv/videos/{vid}"
        chat = out / f"chat_{vid}.json"
        cmd = [os.environ.get("TDCLI", "TwitchDownloaderCLI"), "chatdownload", "--id", vid, "-o", chat]
        if len(args) > 3:
            cmd += ["-b", f"{int(seg(args[2]))}s", "-e", f"{int(seg(args[3]))}s"]
        try:
            run(cmd, stdout=subprocess.DEVNULL, timeout=2400)
            p = picos(chat)
        except Exception as e:
            md.append(f"\n(No se pudo bajar el chat: {e})")
            p = []
        if chat.exists():
            chat.unlink()
        for i, m in enumerate(p[:6], 1):                    # Gemini revisa los 6 picos más fuertes
            f = out / f"cand{i}.mp4"
            try:
                ytdlp(url, f, m["ini"], m["fin"], 480)
                g = gemini(f, m["fin"] - m["ini"], canal, c.get("idioma", "es"))
                if g:
                    a, b = float(g.get("inicio", 0)), float(g.get("fin", 0))
                    m["gemini"] = g
                    if 0 <= a < b <= m["fin"] - m["ini"] + 2:
                        lo = c.get("duracion", [15, 59])[0]          # nunca menos del mínimo de la campaña
                        fin = m["ini"] + math.ceil(b)
                        m["corte"] = [hms(max(0, min(m["ini"] + a, fin - lo))), hms(fin)]
            except Exception as e:
                print("candidato", i, e)
            if f.exists():
                f.unlink()
        p.sort(key=lambda m: -(m.get("gemini", {}).get("nota", 0) * 100 + m["fuerza"]))
        md.append(f"\n## Picos del chat en {url}")
        for m in p:
            g = m.get("gemini", {})
            ini, fin = m.get("corte", [hms(m["ini"]), hms(m["fin"])])
            md.append(f"- **{g.get('nota', '-')}/10** {ini}–{fin} | chat x{m['veces']} | {g.get('que_pasa', 'sin revisar')}"
                      f" | título: {g.get('titulo', '-')} | riesgos: {', '.join(g.get('riesgos', [])) or ('ninguno' if g else '?')}"
                      f" | chat: {' · '.join(m['chat'])}\n  `cortar {args[0]} clip{p.index(m) + 1} {url} {ini} {fin}`")
    (out / "momentos.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


PROMPT_VIDEO = """Eres editor de Shorts virales en inglés para público de EE. UU. Mira y escucha este video completo de {canal}.
Escoge los 5 mejores momentos para Shorts de 20-45 s que se entiendan SIN haber visto el video: gancho fuerte en el
primer segundo (acción, reacción o frase que da curiosidad) y remate claro al final. Evita intros, patrocinios,
pedir suscripción, cinemáticas solas, spoilers de la historia, glitches/trucos/mods y momentos que necesiten contexto.
Responde SOLO con JSON: [{{"inicio": segundo, "fin": segundo, "nota": 1-10, "que_pasa": "frase en español",
"titulo": "título en inglés, corto y honesto, con 1 emoji como máximo", "comentario": "comentario corto en inglés,
en minúsculas, reacción concreta al momento, sin emojis de flecha", "riesgos": []}}] ordenado de mejor a peor."""


def momentos_video(c, args, out):
    url = args[1]
    chico = out / "video_chico.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", fuente(url), "-vf", "scale=-2:240,fps=1", "-c:v", "libx264", "-crf", "34",
         "-preset", "veryfast", "-c:a", "aac", "-b:a", "32k", "-ac", "1", chico])
    up = requests.post("https://generativelanguage.googleapis.com/upload/v1beta/files", headers={
        "x-goog-api-key": KEY, "X-Goog-Upload-Protocol": "raw", "Content-Type": "video/mp4"}, data=open(chico, "rb"), timeout=600).json()
    f = up["file"]
    while f.get("state") == "PROCESSING":
        time.sleep(10)
        f = requests.get(f"https://generativelanguage.googleapis.com/v1beta/{f['name']}", headers={"x-goog-api-key": KEY}).json()
    body = {"contents": [{"parts": [{"file_data": {"mime_type": "video/mp4", "file_uri": f["uri"]}},
                                    {"text": PROMPT_VIDEO.format(canal=c["nombre"])}]}],
            "generationConfig": {"responseMimeType": "application/json"}}
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", chico]).decode())
    # transcripción completa: Gemini la recibe con tiempos exactos y la usa para no inventar momentos
    from faster_whisper import WhisperModel
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(chico), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"])
    import numpy as np
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(
        np.frombuffer(raw, np.int16).astype(np.float32) / 32768, vad_filter=True, language="en")
    trans = "\n".join(f"[{hms(x.start)}] {x.text.strip()}" for x in segs)
    (out / f"transcripcion_{url.split('/d/')[-1][:8]}.txt").write_text(trans, encoding="utf-8")
    body["contents"][0]["parts"].append({"text": f"El video dura {hms(dur)}. Ningún momento puede pasar de ahí. "
        "Usa esta transcripción con tiempos para ubicar los momentos exactos y descarta los que dependan de algo que se dijo antes:\n" + trans[:60000]})
    res = None
    for intento in range(8):   # solo el modelo bueno: los modelos chicos inventaron tiempos
        m = "gemini-3.8-flash" if intento % 2 == 0 else "gemini-flash-latest"
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                          headers={"x-goog-api-key": KEY}, json=body, timeout=900)
        if r.ok:
            try:
                res = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"]); break
            except Exception as e:
                print(m, "ilegible", e)
        else:
            print(m, r.status_code, r.text[:200]); time.sleep(60)
    res = [x for x in (res or []) if 0 <= float(x.get("inicio", -1)) < float(x.get("fin", 0)) <= dur]
    chico.unlink()
    md = [f"# Momentos de {url}", f"Duración del video: {hms(dur)}", *[f"⚠ {a}" for a in avisos(c)], ""]
    nombre = re.sub(r"[^a-zA-Z0-9_-]", "", args[0])
    for i, m in enumerate(res or [], 1):
        md.append(f"- **{m.get('nota')}/10** {hms(m['inicio'])}–{hms(m['fin'])} | {m.get('que_pasa')} | título: {m.get('titulo')}"
                  f" | comentario: {m.get('comentario')} | riesgos: {', '.join(m.get('riesgos') or []) or 'ninguno'}\n"
                  f"  `cortar {nombre} clip{i} {url} {hms(m['inicio'])} {hms(m['fin'])}`")
    k = re.sub(r"[^a-zA-Z0-9]", "", url.split("/d/")[-1].split("/")[0] if "/d/" in url else url[-11:])[:8]
    json.dump(res, open(out / f"momentos_{k}.json", "w"), ensure_ascii=False, indent=1)
    (out / f"momentos_{k}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


def transcribir(args, out):
    """Transcripción con tiempos + hojas de cuadros cada 10 s, sin Gemini: Claude escoge los momentos."""
    url = args[1]
    k = re.sub(r"[^a-zA-Z0-9]", "", url.split("/d/")[-1].split("/")[0] if "/d/" in url else url[-11:])[:8]
    src = fuente(url)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).decode())
    for i in range(0, int(dur), 600):    # una hoja por cada 10 min: 60 cuadros (6x10), cada 10 s
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(i), "-t", "600", "-i", src, "-vf",
             "fps=1/10,scale=320:-2,drawtext=text='%{pts\\:hms\\:" + str(i) + "}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x10",
             "-frames:v", "1", out / f"cuadros_{k}_{i // 60:03d}min.jpg"])
    from faster_whisper import WhisperModel
    import numpy as np
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", src, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"])
    segs, info = WhisperModel("small", device="cpu", compute_type="int8").transcribe(
        np.frombuffer(raw, np.int16).astype(np.float32) / 32768, vad_filter=True)
    trans = "\n".join(f"[{hms(x.start)}] {x.text.strip()}" for x in segs)
    (out / f"transcripcion_{k}.txt").write_text(f"# {url} | dura {hms(dur)} | idioma {info.language}\n" + trans, encoding="utf-8")
    print(f"transcripción {k}: {hms(dur)}, {len(trans)} caracteres")


# ---------------------------------------------------------------- cortar
def fuente_montserrat(out):
    from fontTools.ttLib import TTFont
    d = out.parent / "fuentes"
    d.mkdir(exist_ok=True)
    f = TTFont(AQUI.parent / "motor/fonts/node_modules/@fontsource/montserrat/files/montserrat-latin-900-normal.woff2")
    f.flavor = None
    f.save(d / "m900.ttf")
    return d, f["name"].getDebugName(1)


def ass_t(s):
    cs = int(round(max(0, s) * 100))
    return "%d:%02d:%02d.%02d" % (cs // 360000, cs % 360000 // 6000, cs % 6000 // 100, cs % 100)


def subtitulos(video, ass, fam, y, aviso, dur, titulo="", cierre="", idioma=None, vocab=None, voz=True, fix=None):
    from faster_whisper import WhisperModel
    w = WhisperModel("small", device="cpu", compute_type="int8")
    import numpy as np   # el audio se decodifica con ffmpeg (el lector propio de faster-whisper falla con PyAV nuevo)
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(video), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"])
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, info = w.transcribe(audio, word_timestamps=True, vad_filter=True, language=idioma, initial_prompt=vocab)
    pal = [(x.start, x.end, x.word.strip()) for s in segs for x in (s.words or []) if x.word.strip()]
    fix = fix or {}     # correcciones de palabras mal oídas (campaña -> "reemplazos")
    pal = [(a, b, fix.get(w.lower().strip(".,?!¿¡"), w) if w.lower().strip(".,?!¿¡") in fix else w) for a, b, w in pal]
    grupos, g = [], []
    for p in pal:
        if g and (len(g) == 3 or p[0] - g[-1][1] > 0.5 or len(" ".join(q[2] for q in g + [p])) > 18
                  or g[-1][2][-1] in ".?!"):
            grupos.append(g)
            g = []
        g.append(p)
    if g:
        grupos.append(g)
    L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
         "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
         f"Style: S,{fam},100,&H00FFFFFF,&H00000000,&H80000000,-1,1,7,2,5,60,60,0,1",
         f"Style: AD,{fam},44,&H00FFFFFF,&H00000000,&H00000000,-1,3,8,0,7,30,30,24,1",
         f"Style: T,{fam},78,&H00FFFFFF,&H00000000,&H64000000,-1,1,8,3,5,50,50,0,1",
         "", "[Events]", "Format: Layer,Start,End,Style,Text",
         f"Dialogue: 1,{ass_t(0)},{ass_t(min(4, dur))},AD,{aviso}"]
    if titulo:     # título fijo en la franja de arriba, máx. 2 líneas
        t = titulo.replace("{", "(").replace("}", ")").replace("\\", "")
        t = "".join(ch for ch in t if ord(ch) < 0x2190 or 0x2E80 <= ord(ch) < 0x1F000).strip()   # sin emojis: la fuente no los tiene
        pal_t, lin, cur = t.split(), [], ""
        for w_ in pal_t:
            if cur and len(cur) + 1 + len(w_) > 22:
                lin.append(cur); cur = w_
            else:
                cur = (cur + " " + w_).strip()
        lin.append(cur)
        L.append(f"Dialogue: 2,{ass_t(0)},{ass_t(dur + 1)},T,{{\\pos(540,150)}}{'\\N'.join(lin[:3])}")
    if cierre:     # subtítulo obligatorio de la campaña, fijo en los últimos 4 s
        cz = cierre.replace("{", "(").replace("}", ")").replace("\\", "")
        L.append(f"Dialogue: 3,{ass_t(max(0, dur - 4))},{ass_t(dur + 1)},AD,{{\\an2\\pos(540,1840)\\fs58}}{cz}")
    for i, g in enumerate(grupos if voz else []):
        fin = g[-1][1] + 0.15
        if i + 1 < len(grupos):
            fin = min(fin, grupos[i + 1][0][0])
        txt = " ".join(q[2] for q in g).replace("{", "(").replace("}", ")").replace("\\", "").upper()
        L.append(f"Dialogue: 0,{ass_t(g[0][0])},{ass_t(fin)},S,{{\\pos(540,{y})}}{txt}")
    ass.write_text("\n".join(L) + "\n", encoding="utf-8")
    return info.language, " ".join(p[2] for p in pal)


def cortar(args, out):
    nombre_c, nombre, url, ini, fin = args[:5]
    titulo = " ".join(args[5:])
    c = campana(nombre_c)
    nombre = re.sub(r"[^a-zA-Z0-9_-]", "", nombre)
    lo, hi = c.get("duracion", [15, 59])
    dur = seg(fin) - seg(ini)
    src = out / f"{nombre}_src.mp4"
    ytdlp(url, src, seg(ini), seg(fin), 1080)
    W, H = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height", "-of", "csv=p=0", str(src)]).decode().split()[0].split(",")[:2])
    if c.get("camaras"):           # formato reacción: cámara(s) del creador arriba, juego abajo
        return cortar_reaccion(c, nombre, url, ini, fin, titulo, src, dur, out, W, H, lo, hi)
    cam = c.get("camara")          # [x, y, ancho, alto] en fracciones 0-1 del directo
    if cam:                        # cámara arriba 40 %, juego abajo 60 %
        x, y, w, h = cam
        vf = (f"[0:v]split[a][b];[a]crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale=1080:768:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:768[top];"
              f"[b]crop='min(iw,ih*1080/1152)':ih:'max(0,min(iw-ow,iw*{c.get('juego_x', 0.5)}-ow/2))':0,scale=1080:1152:flags=lanczos[bot];[top][bot]vstack")
        ysub = 790
    else:                          # panel 4:5 nítido + fondo desenfocado (no corta tanto la escena)
        vf = ("[0:v]split[a][b];[a]crop='min(iw,ih*4/5)':ih,scale=1080:1350:flags=lanczos[fg];"
              "[b]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.12[bg];"
              "[bg][fg]overlay=0:285")
        ysub = 1470
    fdir, fam = fuente_montserrat(out)
    ass = out.parent / f"{nombre}.ass"
    idioma, texto = subtitulos(src, ass, fam, ysub, c.get("aviso_publicidad", "#ad"), dur, titulo,
                               c.get("subtitulo_obligatorio", ""), c.get("idioma"), c.get("vocabulario"),
                               nombre not in c.get("sin_subtitulos", []), c.get("reemplazos"))
    entradas = ["-i", src]
    logo = AQUI / "logos" / c["logo"] if c.get("logo") else None
    if logo:
        if not logo.exists():
            raise SystemExit(f"La campaña exige logo y falta clipping/logos/{c['logo']}")
        entradas += ["-i", logo]
        vf += f"[base];[1:v]scale={int(c.get('logo_ancho', 260))}:-1[lg];[base][lg]overlay=W-w-40:H-h-260"
    vf += f",subtitles={ass}:fontsdir={fdir},setsar=1,format=yuv420p[v]"
    final = out / f"{nombre}.mp4"
    run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", vf, "-map", "[v]", "-map", "0:a?",
         "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final])
    run(["ffmpeg", "-v", "error", "-y", "-i", final, "-vf", f"fps=8/{dur:.2f},scale=270:-2,tile=4x2",
         "-frames:v", "1", out / f"{nombre}_hoja.jpg"])
    # cuadro original completo: sirve para medir dónde está la cámara del streamer
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur / 2:.2f}", "-i", src, "-frames:v", "1", "-vf", "scale=960:-2",
         out / f"{nombre}_original.jpg"])
    src.unlink()
    av = avisos(c)
    if H < 1080:
        av.append(f"La fuente es {W}x{H} (menos de 1080p): se verá menos nítido.")
    if not lo <= dur <= hi:
        av.append(f"Dura {dur:.0f} s y la campaña pide {lo}-{hi} s.")
    tags = " ".join(c.get("hashtags", []))
    desc = "\n".join(x for x in [*c.get("frases_obligatorias", []), f"{c.get('aviso_publicidad', '#ad')} {tags}".strip()] if x)
    ficha = [f"# {nombre}: {c['nombre']}", *[f"⚠ {a}" for a in av], "",
             "## Descripción (copiar y pegar)", "```", desc, "```", "",
             "## Pasos (en este orden)",
             "1. Ver el clip completo con sonido.",
             f"2. Subirlo ({', '.join(c.get('plataformas', []))}) y en YouTube marcar «Incluye promoción pagada».",
             f"3. Antes de 30 MINUTOS, pegar el link en la campaña: {c.get('url_campana', '')}",
             "4. Dejarlo público al menos 30 días. Un mismo post solo va a UNA campaña.", "",
             "## Revisar antes de subir", *[f"- {r}" for r in c.get("reglas", [])],
             "- Nada de cinemáticas solas, spoilers, glitches, trucos ni mods (política de Rockstar).",
             f"- Origen: {url} ({ini}–{fin}), idioma detectado: {idioma}",
             f"- Se oye: {texto[:600]}"]
    (out / f"{nombre}_ficha.md").write_text("\n".join(ficha) + "\n", encoding="utf-8")
    print("\n".join(ficha))


def cortar_reaccion(c, nombre, url, ini, fin, titulo, src, dur, out, W, H, lo, hi):
    import reaccion
    dos = "@2cam" in titulo
    op = dict(re.findall(r"@(\w)=(\S+)", titulo))       # @g=seg @t=transición @l=acomodo @c=resalte @b=caja @h=texto @p=puente
    gancho = float(op["g"]) if "g" in op else None
    titulo = re.sub(r"@2cam|@\w=\S+", "", titulo).strip()
    txt = lambda k, d: op.get(k, d).replace("_", " ")
    montado = out / f"{nombre}_mont.mp4"
    dur, quitado = reaccion.montar(src, montado, gancho, gancho_dur=1.5, transicion=op.get("t", "rebobinar"))
    src.unlink()
    montado.rename(src)
    zooms = reaccion.picos(src)
    fdir, fam = fuente_montserrat(out)
    idioma, pal = reaccion.palabras(src)
    ocupado = reaccion.subtitulos_propios(src, dur, pal, out.parent)
    vf, y_tit, y_sub, y_g = reaccion.filtro(c, dos, zooms, op.get("l", "arriba"))
    ass = out.parent / f"{nombre}.ass"
    reaccion.ass(ass, fam, dur, titulo, pal, ocupado, y_tit, y_sub, c.get("aviso_publicidad", "#ad"),
                 adelanto=getattr(reaccion.montar, "gancho_fin", 0), saltar=getattr(reaccion.montar, "pre", 0),
                 y_gancho=y_g, texto_gancho=txt("h", "WAIT FOR IT..."), texto_puente=txt("p", ""),
                 resalte=op.get("c", "amarillo"), caja=op.get("b", "negro"))
    vf += f",subtitles={ass}:fontsdir={fdir},setsar=1,format=yuv420p[v]"
    final = out / f"{nombre}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", vf, "-map", "[v]", "-map", "0:a?",
         "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final])
    run(["ffmpeg", "-v", "error", "-y", "-i", final, "-vf", f"fps=8/{dur:.2f},scale=270:-2,tile=4x2",
         "-frames:v", "1", out / f"{nombre}_hoja.jpg"])
    src.unlink()
    texto = " ".join(p[2] for p in pal)
    av = avisos(c)
    if H < 1080:
        av.append(f"La fuente es {W}x{H} (menos de 1080p): se verá menos nítido.")
    if not lo <= dur <= hi:
        av.append(f"Dura {dur:.0f} s y la campaña pide {lo}-{hi} s.")
    tags = " ".join(c.get("hashtags", []))
    desc = "\n".join(x for x in [*c.get("frases_obligatorias", []), f"{c.get('aviso_publicidad', '#ad')} {tags}".strip()] if x)
    ficha = [f"# {nombre}: {c['nombre']}", *[f"⚠ {a}" for a in av], "", f"Título: {titulo}",
             f"Dura {dur:.1f} s (se quitaron {quitado} s de silencios), gancho al inicio: {gancho}, zooms a la cara en: {', '.join(f'{z:.1f}s' for z in zooms) or 'ninguno'}",
             f"Subtítulos apagados (el original ya los trae) en: {', '.join(f'{t:.1f}s' for t in ocupado) or 'ninguno'}", "",
             "## Descripción (copiar y pegar)", "```", desc, "```", "",
             f"- Origen: {url} ({ini}–{fin}), idioma detectado: {idioma}", f"- Se oye: {texto[:600]}"]
    (out / f"{nombre}_ficha.md").write_text("\n".join(ficha) + "\n", encoding="utf-8")
    print("\n".join(ficha))


if __name__ == "__main__":
    lineas = [l.split() for l in open(sys.argv[1], encoding="utf-8") if l.strip() and not l.startswith("#")]
    out = pathlib.Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    fallas = 0
    for orden, *args in lineas[1:]:
        try:
            {"momentos": momentos, "cortar": cortar, "transcribir": transcribir}[orden](args, out)
        except (Exception, SystemExit) as e:
            fallas += 1
            print(f"ERROR en {orden} {' '.join(args)}: {e}")
            with open(out / "errores.txt", "a", encoding="utf-8") as f:
                f.write(f"{orden} {' '.join(args)}: {e}\n")
    sys.exit(1 if fallas else 0)
