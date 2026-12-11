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


def ass(path, fam, dur, titulo, pal, ocupado, y_tit, y_sub, aviso):
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "", "[V4+ Styles]",
         "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,"
         "ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
         # subtítulos: blancos con borde negro grueso
         f"Style: S,{fam},88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,5,40,40,0,1",
         # título: caja negra opaca (BorderStyle 3), texto blanco
         f"Style: T,{fam},72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,3,18,0,5,40,40,0,1",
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
    gs = grupos(pal)
    for k, g in enumerate(gs):
        g_ini, g_fin = g[0][0], g[-1][1] + 0.15
        if k + 1 < len(gs):
            g_fin = min(g_fin, gs[k + 1][0][0])
        if any(g_ini - 0.6 <= o <= g_fin + 0.3 for o in ocupado):
            continue                                   # el original ya lo subtitula
        ws = [limpiar(p[2]).upper() for p in g]
        for i, p in enumerate(g):
            a = p[0] if i else g_ini
            b = g[i + 1][0] if i + 1 < len(g) else g_fin
            if b <= a:
                continue
            txt = " ".join((f"{{\\c{AMARILLO}}}{w}{{\\c&H00FFFFFF&}}" if j == i else w) for j, w in enumerate(ws))
            L.append(f"Dialogue: 0,{ass_t(a)},{ass_t(b)},S,,0,0,0,,{{\\pos(540,{y_sub})}}{txt}")
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


def filtro(c, dos_camaras):
    """Devuelve (filter_complex sin subtítulos, y del título, y de subtítulos)."""
    gx0, gx1 = c.get("juego_x", [0.235, 0.765])
    alto_juego = round(W * 1080 / ((gx1 - gx0) * 1920) / 2) * 2      # alto que ocupa el juego a 1080 de ancho
    alto_cam = H - alto_juego
    cams = c["camaras"][:2] if dos_camaras else c["camaras"][:1]
    partes, etiquetas = [], []
    ancho_cam = W // len(cams)
    for i, (x, y, w, h) in enumerate(cams):
        # recorte centrado en la cara a la proporción del hueco; la cara suele estar un poco abajo del centro
        partes.append(f"[c{i}]crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},"
                      f"crop='min(iw,ih*{ancho_cam}/{alto_cam})':'min(ih,iw*{alto_cam}/{ancho_cam})':"
                      f"'(iw-ow)/2':'(ih-oh)*0.3',scale={ancho_cam}:{alto_cam}:flags=lanczos,unsharp=5:5:0.8[k{i}]")
        etiquetas.append(f"[k{i}]")
    splits = "".join(f"[c{i}]" for i in range(len(cams)))
    vf = f"[0:v]split={len(cams) + 1}{splits}[g];" + ";".join(partes) + ";"
    top = etiquetas[0] if len(cams) == 1 else f"{''.join(etiquetas)}hstack=inputs={len(cams)}[top];"
    if len(cams) > 1:
        vf += top
        top = "[top]"
    vf += (f"[g]crop=iw*{gx1 - gx0}:ih:iw*{gx0}:0,scale={W}:{alto_juego}:flags=lanczos[bot];"
           f"{top}[bot]vstack,drawbox=x=0:y={alto_cam - 3}:w={W}:h=6:color=black@1:t=fill")
    return vf, alto_cam, alto_cam + 150
