# -*- coding: utf-8 -*-
"""Mete momentos con su AUDIO ORIGINAL (pantalla completa 9:16) dentro del Short narrado.
python3 splice.py <short.mp4> <words.json> <plan.json> <salida.mp4>
plan.json: {"lufs_ins": -11, "inserts": [{"tras": "frase exacta del texto", "clip": "x.mp4", "ini": 0, "fin": 3.2,
            "caps": [[t0, t1, "TEXTO", "white|yellow"], ...]}]}   (t relativo al inicio del inserto)"""
import sys, os, json, re, subprocess, unicodedata
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
ENC = ["-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Italic[wght].ttf"
short, wj, pj, out = sys.argv[1:5]
words = json.load(open(wj))["words"]; plan = json.load(open(pj)); tmp = "/tmp/splice"; os.makedirs(tmp, exist_ok=True)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
ws = [norm(w["w"]) for w in words]
SHOTS = json.load(open(sys.argv[5]))["shots"] if len(sys.argv) > 5 else []
def corte(frase):
    f = norm(frase).split()
    for i in range(len(ws) - len(f) + 1):
        if ws[i:i + len(f)] == f:
            k = i + len(f) - 1
            fin = words[k]["e"]
            nxt = words[k + 1]["t"] if k + 1 < len(words) else fin + 0.3
            c = min(fin + 0.12, (fin + nxt) / 2)
            for sh in SHOTS:   # no dejar ver ni un cuadro de la toma siguiente antes del inserto
                if words[k]["t"] < sh["t0"] < c: c = sh["t0"] - 0.034
            return round(c, 3), round(max(c, nxt - 0.02), 3)
    raise SystemExit("frase no encontrada: " + frase)
def run(c): print("+", " ".join(c)[:200], flush=True); subprocess.check_call(c)
def cap_png(txt, color, p, size=104, maxw=960, stroke=13):
    size0 = size
    while True:
        f = ImageFont.truetype(FONT, size)
        try: f.set_variation_by_axes([900])
        except Exception: pass
        im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if d.textlength(txt, font=f) + 30 <= maxw or size <= 36: break
        size -= 4
    col = (255, 225, 77, 255) if color == "yellow" else (255, 255, 255, 255)
    d.text((W / 2 + 4, 136), txt, font=f, fill=(0, 0, 0, 150), anchor="mm", stroke_width=stroke + 1, stroke_fill=(0, 0, 0, 150))
    d.text((W / 2, 130), txt, font=f, fill=col, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    im.save(p)
cr = [corte(x["tras"]) for x in plan["inserts"]]; cuts = [a for a, _ in cr]; res = [b for _, b in cr]
parts, t0 = [], 0.0
for n, (ins, c, rs) in enumerate(zip(plan["inserts"], cuts, res)):
    p = f"{tmp}/n{n}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-to", str(c), "-i", short,
         "-af", "afade=t=in:d=0.04,afade=t=out:st=%.3f:d=0.06" % (c - t0 - 0.06)] + ENC + [p]); parts.append(p)
    a, b = ins.get("ini", 0), ins["fin"]; d = b - a
    inputs = ["-ss", str(a), "-to", str(b), "-i", ins["clip"]]
    flt, last = [], "[0:v]"
    flt.append(f"[0:v]scale={W}:{H},setsar=1,fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.10:color=white[v0]"); last = "[v0]"
    if ins.get("zoom_at") is not None:   # golpe de zoom (remate)
        zf = ins.get("zoom", 1.15)
        flt.append(f"[v0]split[za][zb];[zb]scale=iw*{zf}:ih*{zf},crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.6[zz];[za][zz]overlay=0:0:enable='gte(t,{ins['zoom_at']})'[v0z]"); last = "[v0z]"
    for k, (c0, c1, txt, col) in enumerate(ins.get("caps", [])):
        pp = f"{tmp}/cap{n}_{k}.png"; cap_png(txt, col, pp); inputs += ["-i", pp]
        flt.append(f"{last}[{k+1}:v]overlay=0:{ins.get('cap_y', 1120)}:enable='between(t,{c0},{c1})'[v{k+1}]"); last = f"[v{k+1}]"
    kk = len(ins.get("caps", []))
    for j, (c0, c1, txt) in enumerate(ins.get("trad", [])):
        pp = f"{tmp}/trad{n}_{j}.png"; cap_png(txt, "white", pp, size=62, maxw=1000, stroke=10); inputs += ["-i", pp]
        flt.append(f"{last}[{kk+j+1}:v]overlay=0:{ins.get('cap_y', 1120) + 120}:enable='between(t,{c0},{c1})'[t{j}]"); last = f"[t{j}]"
    flt.append(f"{last}null[v]")
    lufs = plan.get("lufs_ins", -11)
    af = f"loudnorm=I={lufs}:TP=-1.0:LRA=11,afade=t=in:d=0.04,afade=t=out:st={d-0.12:.3f}:d=0.12"
    p = f"{tmp}/i{n}.mp4"
    run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(flt), "-map", "[v]", "-map", "0:a", "-af", af, "-t", f"{d:.3f}"] + ENC + [p]); parts.append(p)
    t0 = rs
p = f"{tmp}/n_fin.mp4"
run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-i", short, "-af", "afade=t=in:d=0.06"] + ENC + [p]); parts.append(p)
open(f"{tmp}/l.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", "-movflags", "+faststart", out])
print("OK", out, cuts)
