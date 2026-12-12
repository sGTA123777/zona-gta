# Render vertical "cinematic clip" for Perfectos Mentirosos. usage: render_pm.py config.json out.mp4
import json, sys, subprocess, numpy as np, cv2, os, tempfile
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
FONT_DIR = "/home/user/work/fonts"
tmp = tempfile.mkdtemp()
def run(c): subprocess.run(c, check=True)
# 1) join segments
parts = []
for i, (src, a, b) in enumerate(cfg["segmentos"]):
    p = f"{tmp}/p{i}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", src, "-c:v", "libx264", "-crf", "12", "-preset", "fast",
         "-r", "24", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", p.replace(".mp4", ".mkv")])
    parts.append(p.replace(".mp4", ".mkv"))
lst = f"{tmp}/l.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
base = f"{tmp}/base.mkv"
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base], capture_output=True, text=True).stdout)
# 2) frames small
W, H = 480, 270
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", base, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); n = len(fr); fps = 24
gray = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]
# shot cuts by histogram diff
cuts = [0]
hp = None
for i, g in enumerate(gray):
    h = cv2.calcHist([g], [0], None, [64], [0, 256]); h = h / h.sum()
    if hp is not None:
        pd = np.abs(g.astype(np.int16) - gp.astype(np.int16)).mean()
        if (np.abs(h - hp).sum() > 0.3 or pd > 22) and i - cuts[-1] > 6: cuts.append(i)
    hp = h; gp = g
cuts.append(n)
fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
pc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
cw = H * cfg.get('alto', 1036) / 1080 * 9 / 16  # crop width in small coords
xs_all = np.full(n, np.nan)
def det(i):
    g = cv2.equalizeHist(gray[i])
    f = list(fc.detectMultiScale(g, 1.1, 5, minSize=(22, 22)))
    f += list(pc.detectMultiScale(g, 1.1, 5, minSize=(22, 22)))
    f += [(W - x - w, y, w, h) for (x, y, w, h) in pc.detectMultiScale(cv2.flip(g, 1), 1.1, 5, minSize=(22, 22))]
    return f
cx = np.zeros(n)
for a, b in zip(cuts[:-1], cuts[1:]):
    idx = list(range(a, b, 2)); vals = []
    for i in idx:
        f = det(i)
        vals.append(max(f, key=lambda r: r[2] * r[3]) if f else None)
    pts = [(i, v[0] + v[2] / 2) for i, v in zip(idx, vals) if v is not None]
    ov = cfg.get("centros", {}).get(str(round(a / fps, 1)))
    if ov is not None: pts = [(a, ov * W)]
    if not pts: seg = np.full(b - a, W / 2)
    else:
        pi = [p[0] for p in pts]; pv = [p[1] for p in pts]
        seg = np.interp(np.arange(a, b), pi, pv)
        k = 19
        if len(seg) > k:
            pad = np.pad(seg, (k // 2, k // 2), mode="edge"); seg = np.convolve(pad, np.ones(k) / k, "valid")
        # dead zone: avoid micro drift
        if seg.max() - seg.min() < cw * 0.18: seg[:] = np.median(seg)
    cx[a:b] = seg
    print(f"toma {a/fps:6.2f}-{b/fps:6.2f} caras={len(pts)} x={seg.min()/W:.2f}..{seg.max()/W:.2f}")
x0 = np.clip(cx - cw / 2, 0, W - cw) / W
SW = 1920; SH = cfg.get('alto', 1036); CY = cfg.get('y0', 22); CW = int(SH * 9 / 16) // 2 * 2
# 3) subtitles ASS
def ts(t): t = max(t, 0); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,TikTok Sans SemiBold,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,2.2,1.5,2,90,90,{cfg.get('sub_y', 520)},1
Style: Hook,TikTok Sans SemiBold,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,3.2,0,8,80,80,{cfg.get('hook_y', 330)},1
Style: Fin,TikTok Sans SemiBold,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,2,1.2,2,90,90,{cfg.get('sub_y', 520) - 110},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for a, b, t in cfg.get("subs", []):
    ass += f"Dialogue: 0,{ts(a)},{ts(min(b, dur - 3.05 if cfg.get('fin_aparte') else b))},Sub,,0,0,0,,{t}\n"
if cfg.get("hook"):
    h = cfg["hook"]; ass += f"Dialogue: 1,{ts(0)},{ts(h.get('dur', 2.8))},Hook,,0,0,0,,{{\\fad(0,250)}}{h['texto']}\n"
ass += f"Dialogue: 2,{ts(dur - 3.0)},{ts(dur)},Fin,,0,0,0,,{{\\fad(200,0)}}Perfectos Mentirosos, ya disponible en Prime Video.\n"
open(f"{tmp}/s.ass", "w").write(ass)
vf = (f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,"
      f"eq=contrast=1.03:saturation=1.04,subtitles={tmp}/s.ass:fontsdir={FONT_DIR}")
af = "loudnorm=I=-14:TP=-1.2:LRA=11"
fade = cfg.get("fade_out", 0.4)
af += f",afade=t=out:st={dur - fade:.2f}:d={fade}"
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{CW}x{SH}", "-r", "24", "-i", "-",
     "-i", base, "-map", "0:v", "-map", "1:a", "-vf", vf, "-af", af, "-c:v", "libx264", "-crf", "18", "-preset", "medium",
     "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
fs = 1920 * 1080 * 3; i = 0
while True:
    buf = dec.stdout.read(fs)
    if len(buf) < fs: break
    f = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
    xx = int(round(x0[min(i, n - 1)] * SW)); xx = min(max(xx, 0), SW - CW)
    enc.stdin.write(np.ascontiguousarray(f[CY:CY + SH, xx:xx + CW]).tobytes()); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("ok", out, round(dur, 2))
