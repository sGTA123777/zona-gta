"""Formato "reacción" para clips de YouTubers con cámara fija en una esquina (p. ej. Foltyn).

Arriba: la cámara del creador en grande (o dos cámaras lado a lado). Abajo: el juego, recortado
sin la esquina de la cámara. Título tipo banner en la unión. Subtítulos karaoke (la palabra que
se dice en amarillo) que se apagan solos cuando el video original ya trae sus propios subtítulos
(se detectan con OCR comparando contra lo que se dice).
"""
import re
import shutil
import subprocess
from pathlib import Path

W, H = 1080, 1920
AMARILLO = "&H0000E6FF&"   # FFE600 en BGR
RESALTE = {"amarillo": "&H0000E6FF&", "verde": "&H006AFF00&", "rojo": "&H003C3CFF&", "azul": "&H00FFC800&"}
CAJA = {  # (texto, caja) en BGR para el título con caja (BorderStyle 3 usa OutlineColour como caja)
    "negro": ("&H00FFFFFF", "&H00000000"), "amarillo": ("&H00000000", "&H0000E6FF"),
    "blanco": ("&H00000000", "&H00FFFFFF"), "rojo": ("&H00FFFFFF", "&H002020E0")}


def ass_t(s):
    cs = int(round(max(0, s) * 100))
    return "%d:%02d:%02d.%02d" % (cs // 360000, cs % 360000 // 6000, cs % 6000 // 100, cs % 100)


def limpiar(t):
    return t.replace("{", "(").replace("}", ")").replace("\\", "")


def sin_emojis(t):
    return "".join(ch for ch in t if ord(ch) < 0x2190 or 0x2E80 <= ord(ch) < 0x1F000).strip()


def palabras(video):
    from faster_whisper import WhisperModel
    import numpy as np
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(video), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"])
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, info = WhisperModel("small", device="cpu", compute_type="int8").transcribe(
        audio, word_timestamps=True, vad_filter=True, language="en")
    pal = [(x.start, x.end, x.word.strip()) for s in segs for x in (s.words or []) if x.word.strip()]
    return info.language, pal


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def subtitulos_propios(video, dur, pal, tmp):
    """Momentos (t) en que el video original ya muestra subtítulos de lo que se dice."""
    if not shutil.which("tesseract"):
        print("sin tesseract: no se detectan subtítulos del original")
        return []
    d = Path(tmp) / "ocr"
    d.mkdir(exist_ok=True)
    paso = 0.5
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf",
                    f"fps={1 / paso},crop=iw*0.6:ih*0.45:iw*0.2:ih*0.53,scale=iw*1.5:-2,format=gray",
                    str(d / "f%04d.png")], check=True)
    ocupado = []
    for i, f in enumerate(sorted(d.glob("f*.png"))):
        t = i * paso
        txt = subprocess.run(["tesseract", str(f), "-", "--psm", "6"], capture_output=True, text=True).stdout
        vistos = {norm(w) for w in txt.split() if len(norm(w)) >= 3}
        dichos = {norm(p[2]) for p in pal if t - 2.5 <= p[0] <= t + 1.5 and len(norm(p[2])) >= 3}
        if len(vistos & dichos) >= 1:
            ocupado.append(t)
        f.unlink()
    return ocupado


def grupos(pal):
    out, g = [], []
    for p in pal:
        if g and (len(g) == 3 or p[0] - g[-1][1] > 0.5 or len(" ".join(q[2] for q in g + [p])) > 16
                  or g[-1][2][-1] in ".?!,"):
            out.append(g)
            g = []
        g.append(p)
    if g:
        out.append(g)
    return out


def ass(path, fam, dur, titulo, pal, ocupado, y_tit, y_sub, aviso, adelanto=0.0, saltar=0.0,
        y_gancho=None, texto_gancho="WAIT FOR IT...", texto_puente="", resalte="amarillo", caja="negro"):
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "", "[V4+ Styles]",
         "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,"
         "ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
         # subtítulos: blancos con borde negro grueso
         f"Style: S,{fam},88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,5,40,40,0,1",
         # título: caja negra opaca (BorderStyle 3), texto blanco
         f"Style: T,{fam},72,{CAJA[caja][0]},{CAJA[caja][0]},{CAJA[caja][1]},&H00000000,-1,0,0,0,100,100,0,0,3,18,0,5,40,40,0,1",
         f"Style: G,{fam},100,{RESALTE[resalte][:-1]},{RESALTE[resalte][:-1]},&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,9,4,5,40,40,0,1",
         f"Style: AD,{fam},34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,3,6,0,7,24,24,20,1",
         "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
         f"Dialogue: 3,{ass_t(0)},{ass_t(min(4, dur))},AD,,0,0,0,,{aviso}"]
    t = sin_emojis(limpiar(titulo)).upper()
    if t:
        lin, cur = [], ""
        for w_ in t.split():
            if cur and len(cur) + 1 + len(w_) > 22:
                lin.append(cur)
                cur = w_
            else:
                cur = (cur + " " + w_).strip()
        lin.append(cur)
        txt = "\\N".join(lin[:2])
        # entra con un "pop" (de 70 % a 108 % y vuelve a 100 %)
        L.append(f"Dialogue: 2,{ass_t(0)},{ass_t(dur + 1)},T,,0,0,0,,"
                 f"{{\\pos(540,{y_tit})\\fscx70\\fscy70\\t(0,120,\\fscx108\\fscy108)\\t(120,220,\\fscx100\\fscy100)}}{txt}")
    yg = y_gancho if y_gancho is not None else y_sub + 420
    def partir(t, n=16):
        lin, cur = [], ""
        for w_ in t.split():
            if cur and len(cur) + 1 + len(w_) > n:
                lin.append(cur); cur = w_
            else:
                cur = (cur + " " + w_).strip()
        return "\\N".join(lin + [cur])
    if adelanto > 0 and texto_gancho:
        L.append(f"Dialogue: 4,{ass_t(0)},{ass_t(adelanto)},G,,0,0,0,,"
                 f"{{\\pos(540,{yg})\\fscx60\\fscy60\\t(0,150,\\fscx100\\fscy100)}}{partir(sin_emojis(limpiar(texto_gancho)).upper())}")
    if saltar > adelanto and texto_puente:
        L.append(f"Dialogue: 4,{ass_t(adelanto)},{ass_t(saltar)},G,,0,0,0,,"
                 f"{{\\pos(540,{yg})\\c&H00FFFFFF&}}{partir(sin_emojis(limpiar(texto_puente)).upper())}")
    gs = grupos(pal)
    for k, g in enumerate(gs):
        g_ini, g_fin = g[0][0], g[-1][1] + 0.15
        if k + 1 < len(gs):
            g_fin = min(g_fin, gs[k + 1][0][0])
        if any(g_ini - 0.6 <= o <= g_fin + 0.3 for o in ocupado):
            continue
        if saltar and g_ini < saltar and g_fin > adelanto:
            continue                                   # es el tramo rebobinado                                   # el original ya lo subtitula
        ws = [limpiar(p[2]).upper() for p in g]
        for i, p in enumerate(g):
            a = p[0] if i else g_ini
            b = g[i + 1][0] if i + 1 < len(g) else g_fin
            if b <= a:
                continue
            txt = " ".join((f"{{\\c{RESALTE[resalte]}}}{w}{{\\c&H00FFFFFF&}}" if j == i else w) for j, w in enumerate(ws))
            L.append(f"Dialogue: 0,{ass_t(a)},{ass_t(b)},S,,0,0,0,,{{\\pos(540,{y_sub})}}{txt}")
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


def filtro(c, dos_camaras, zooms=(), orden="arriba"):
    """Devuelve (filter_complex sin subtítulos, y del título, y de subtítulos)."""
    gx0, gx1 = c.get("juego_x", [0.235, 0.765])
    if orden == "mitad" and not dos_camaras:
        gx0, gx1 = 0.235, 0.868          # juego más ancho, cámara más chica
    alto_juego = round(W * 1080 / ((gx1 - gx0) * 1920) / 2) * 2      # alto que ocupa el juego a 1080 de ancho
    alto_cam = H - alto_juego
    cams = c["camaras"][:2] if dos_camaras else c["camaras"][:1]
    partes, etiquetas = [], []
    # zoom rápido (14 %) de 0.6 s en cada pico de volumen: entra en 0.08 s y sale suave
    zexp = "+".join(f"0.14*between(t,{z - 0.05:.2f},{z + 0.6:.2f})" for z in zooms)
    zexp = f"1+{zexp}" if zexp else "1"
    ancho_cam = W // len(cams)
    for i, (x, y, w, h) in enumerate(cams):
        # recorte centrado en la cara a la proporción del hueco; la cara suele estar un poco abajo del centro
        partes.append(f"[c{i}]crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},"
                      f"crop='min(iw,ih*{ancho_cam}/{alto_cam})':'min(ih,iw*{alto_cam}/{ancho_cam})':"
                      f"'(iw-ow)/2':'(ih-oh)*0.3',scale={ancho_cam}:{alto_cam}:flags=lanczos,unsharp=5:5:0.8"
                      + (f",scale=w='{ancho_cam}*({zexp})':h='{alto_cam}*({zexp})':eval=frame:flags=bicubic,"
                         f"crop={ancho_cam}:{alto_cam}:'(iw-ow)/2':'(ih-oh)*0.35'" if zexp != "1" else "") + f"[k{i}]")
        etiquetas.append(f"[k{i}]")
    splits = "".join(f"[c{i}]" for i in range(len(cams)))
    vf = f"[0:v]split={len(cams) + 1}{splits}[g];" + ";".join(partes) + ";"
    top = etiquetas[0] if len(cams) == 1 else f"{''.join(etiquetas)}hstack=inputs={len(cams)}[top];"
    if len(cams) > 1:
        vf += top
        top = "[top]"
    vf += f"[g]crop=iw*{gx1 - gx0}:ih:iw*{gx0}:0,scale={W}:{alto_juego}:flags=lanczos[bot];"
    if orden == "abajo":                 # juego arriba, cámara abajo
        vf += f"[bot]{top}vstack,drawbox=x=0:y={alto_juego - 3}:w={W}:h=6:color=black@1:t=fill"
        return vf, alto_juego + 95, 210, int(alto_juego * 0.5)
    vf += f"{top}[bot]vstack,drawbox=x=0:y={alto_cam - 3}:w={W}:h=6:color=black@1:t=fill"
    return vf, alto_cam, alto_cam + 150, alto_cam + 150 + 420


def silencios(video, minimo=0.8, nivel="-34dB"):
    r = subprocess.run(["ffmpeg", "-i", str(video), "-af", f"silencedetect=n={nivel}:d={minimo}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    fin = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return list(zip(ini, fin))


def duracion(video):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(video)]).decode())


def montar(src, dst, gancho=None, gancho_dur=1.3, dejar=0.3, transicion="rebobinar"):
    """Quita los silencios largos (deja `dejar` s) y, si hay gancho, pone primero ese momento.
    Devuelve la nueva duración y cuántos segundos se quitaron."""
    dur = duracion(src)
    tramos, t = [], 0.0
    for a, b in silencios(src):
        if b - a > dejar + 0.3:
            corte_a, corte_b = a + dejar / 2, b - dejar / 2
            if corte_a > t:
                tramos.append((t, corte_a))
            t = corte_b
    if t < dur:
        tramos.append((t, dur))
    f, n, pre = [], 0, 0.0
    if gancho is not None and 0 <= gancho < dur - 0.5:
        a, b = gancho, min(dur, gancho + gancho_dur)
        # adelanto + rebobinado: el mismo tramo hacia atrás a 2.5x, con su sonido de rebobinar
        f.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[gv];[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[ga]")
        if transicion == "congelar":     # cuadro congelado con acercamiento lento y el audio en silencio
            fr = 0.9
            f.append(f"[0:v]trim={b - 0.05:.3f}:{b:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={fr},"
                     f"trim=0:{fr},scale=w='iw*(1+0.08*t/{fr})':h='ih*(1+0.08*t/{fr})':eval=frame,"
                     f"crop=1920:1080,eq=saturation=0.6,setpts=PTS-STARTPTS[rv];"
                     f"anullsrc=r=48000:cl=stereo,atrim=0:{fr}[ra]")
            pre = (b - a) + fr
        elif transicion == "flash":      # solo destello
            f.append(f"[0:v]trim={a:.3f}:{a + 0.04:.3f},setpts=PTS-STARTPTS[rv];anullsrc=r=48000:cl=stereo,atrim=0:0.04[ra]")
            pre = (b - a) + 0.04
        else:                            # rebobinado a 2.5x con su sonido
            f.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,reverse,setpts=PTS/2.5,"
                     f"eq=saturation=0.4:contrast=1.15,noise=alls=18:allf=t[rv];"
                     f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,areverse,atempo=2.0,atempo=1.25,volume=0.7[ra]")
            pre = (b - a) + (b - a) / 2.5
        n = 2
    for i, (a, b) in enumerate(tramos):
        f.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[a{i}]")
    k = len(tramos)
    cat = ("[gv][ga][rv][ra]" if n else "") + "".join(f"[v{i}][a{i}]" for i in range(k)) + f"concat=n={k + n}:v=1:a=1[vc][ac]"
    # destello blanco justo donde empieza la historia
    flash = f";[vc]drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{pre - 0.02:.2f},{pre + 0.12:.2f})'[v]" if n else ";[vc]null[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex", ";".join(f) + ";" + cat + flash,
                    "-map", "[v]", "-map", "[ac]", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast",
                    "-c:a", "aac", "-b:a", "192k", str(dst)], check=True)
    nuevo = duracion(dst)
    montar.pre = pre
    montar.gancho_fin = (gancho_dur if n else 0)
    return nuevo, round(dur - (nuevo - pre), 1)


def picos(video, umbral_db=-14.0, max_picos=6):
    """Momentos de grito/sorpresa: ventanas de 0.1 s con volumen muy alto (para el zoom a la cara)."""
    r = subprocess.run(["ffmpeg", "-i", str(video), "-af",
                        "asetnsamples=4800,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    ts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r)]
    vs = [float(x) if x not in ("-inf", "inf") else -99 for x in re.findall(r"RMS_level=(-?[\w.]+)", r)]
    out = []
    validos = sorted(v for v in vs if v > -90)
    if not validos:
        return []
    mediana = validos[len(validos) // 2]
    umbral = max(mediana + 9, validos[int(len(validos) * 0.96)])   # muy por encima de lo normal del clip
    for t, v in sorted(zip(ts, vs), key=lambda x: -x[1]):
        if v < umbral or len(out) >= max_picos:
            break
        if all(abs(t - o) > 2.0 for o in out):
            out.append(t)
    return sorted(out)
