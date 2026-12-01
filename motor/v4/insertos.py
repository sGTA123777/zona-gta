# -*- coding: utf-8 -*-
"""Inserta momentos reales (audio original del streamer) dentro del Short narrado.
python3 v4/insertos.py <short.mp4> <words.json> <job.json> <dir_fuentes> <salida.mp4>
job "insertos": [[frase_tras_la_que_entra, fuente, ini, fin, [fx,fy,fw,fh facecam], "NOMBRE"], ...]"""
import sys, os, json, re, subprocess, unicodedata
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
ENC = ["-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
FONTS = ["/usr/share/fonts/truetype/google-fonts/Poppins-Black.ttf", "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
short, wj, jj, srcdir, out = sys.argv[1:6]
words = json.load(open(wj))["words"]; job = json.load(open(jj)); tmp = "/tmp/ins"; os.makedirs(tmp, exist_ok=True)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
ws = [norm(w["w"]) for w in words]
def corte(frase):
    f = norm(frase).split()
    for i in range(len(ws) - len(f) + 1):
        if ws[i:i + len(f)] == f:
            k = i + len(f) - 1
            return round(words[k + 1]["t"] - 0.02 if k + 1 < len(words) else words[k]["e"], 3)
    raise SystemExit("frase no encontrada: " + frase)
def run(c): subprocess.check_call(c)
def tag(nombre, p):
    font = next(ImageFont.truetype(f, 64) for f in FONTS if os.path.exists(f))
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tw = d.textlength(nombre, font=font); x0 = (W - tw) / 2 - 34
    d.rounded_rectangle([x0, 18, x0 + tw + 68, 112], 22, fill=(124, 58, 237, 255))
    d.text((W / 2, 65), nombre, font=font, fill="white", anchor="mm", stroke_width=3, stroke_fill=(30, 10, 60))
    im.save(p)
cuts = [corte(x[0]) for x in job["insertos"]]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", short]))
parts, t0 = [], 0.0
for n, (ins, c) in enumerate(zip(job["insertos"], cuts)):
    _, src, a, b, fc, nombre = ins
    p = f"{tmp}/n{n}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-to", str(c), "-i", short, "-af", "afade=t=out:st=%.3f:d=0.08" % (c - t0 - 0.08)] + ENC + [p]); parts.append(p)
    fx, fy, fw, fh = fc; tg = f"{tmp}/tag{n}.png"; tag(nombre, tg)
    # juego: recorta 88% de arriba (quita subtítulos en vivo y HUD de abajo) y llena 9:16; facecam arriba con borde; nombre debajo
    fcw = 620
    flt = (f"[0:v]crop=iw:ih*0.88:0:0,scale=-2:{H},crop={W}:{H}:(iw-{W})*0.5:0,setsar=1[bg];"
           f"[0:v]crop=iw*{fw}:ih*{fh}:iw*{fx}:ih*{fy},scale={fcw}:-2,pad=iw+16:ih+16:8:8:white[fc];"
           f"[bg][fc]overlay=(W-w)/2:150[v1];[v1][1:v]overlay=0:150+{int(fcw*fh/fw*9/16)}+30,fps={FPS},format=yuv420p,"
           f"fade=t=in:st=0:d=0.12:color=white[v]")
    p = f"{tmp}/i{n}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", f"{srcdir}/{src}", "-i", tg, "-filter_complex", flt, "-map", "[v]", "-map", "0:a",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.05,afade=t=out:st=%.3f:d=0.15" % (b - a - 0.15)] + ENC + [p]); parts.append(p)
    t0 = c
p = f"{tmp}/n_fin.mp4"
run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-i", short, "-af", "afade=t=in:d=0.08"] + ENC + [p]); parts.append(p)
open(f"{tmp}/l.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", "-movflags", "+faststart", out + ".part.mp4"])
os.replace(out + ".part.mp4", out); print("OK insertos", out, cuts)
