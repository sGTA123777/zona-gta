# Clip v6 de Foltyn: cámara arriba (cara grande), juego abajo, título fijo en la unión, subtítulos palabra por palabra.
# uso: render_foltyn.py config.json salida.mp4
# config: {"src":..., "ini":s, "fin":s, "titulo":"Foltyn opened the *WRONG TRUNK*", "cam":[x,y,w,h], "juego_x":[x0,x1],
#          "color":"amarillo", "alto_cam":860, "quitar":[[a,b],...] (tramos a quitar, relativos), "zoom_extra":[t,...]}
import json, sys, subprocess, re, numpy as np, tempfile, os
sys.path.insert(0, os.path.dirname(__file__))
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
FONTS = "/home/user/work/fonts"
tmp = tempfile.mkdtemp()
def run(c): subprocess.run(c, check=True)
W, H = 1080, 1920
AC = cfg.get("alto_cam", 860); AJ = H - AC
# 1) recorte del tramo (con tramos internos quitados)
ini, fin = cfg["ini"], cfg["fin"]
keep, t = [], 0.0
for a, b in sorted(cfg.get("quitar", [])):
    keep.append((t, a)); t = b
keep.append((t, fin - ini))
base = f"{tmp}/base.mkv"
f = []
for i, (a, b) in enumerate(keep):
    f.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[a{i}]")
cat = "".join(f"[v{i}][a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[v][a]"
run(["ffmpeg", "-v", "error", "-y", "-ss", str(ini), "-to", str(fin), "-i", cfg["src"], "-filter_complex", ";".join(f) + ";" + cat,
     "-map", "[v]", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-c:a", "pcm_s16le", "-ar", "48000", base])
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base], capture_output=True, text=True).stdout)
# 2) palabras (parakeet)
import sherpa_onnx
D = "/home/user/work/asr/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8"
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{D}/encoder.int8.onnx", decoder=f"{D}/decoder.int8.onnx", joiner=f"{D}/joiner.int8.onnx",
                                                   tokens=f"{D}/tokens.txt", model_type="nemo_transducer", num_threads=4)
au = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", base, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
words = []
for c0 in np.arange(0, dur, 18.0):
    if dur - c0 < 0.6: break
    s = rec.create_stream(); s.accept_waveform(16000, au[int(c0 * 16000):int(min(dur, c0 + 18.5) * 16000)]); rec.decode_stream(s)
    cur = None
    for tok, ts in zip(s.result.tokens, s.result.timestamps):
        if c0 > 0 and ts > 18.0: break
        if tok.startswith(" ") or cur is None:
            cur = [tok.strip(), c0 + ts, c0 + ts + 0.3]; words.append(cur)
        else:
            cur[0] += tok
        cur[2] = c0 + ts + 0.25
for k in range(len(words) - 1): words[k][2] = min(words[k][2] + 0.1, words[k + 1][1])
for a, b in cfg.get("arreglos", {}).items():
    for w_ in words:
        if w_[0].lower().strip(".,!?") == a.lower(): w_[0] = b
def nrm(x): return re.sub(r"[^\w']", "", x.lower())
for viejo, nuevo in cfg.get("frases", []):
    vs_ = [nrm(x) for x in viejo.split()]; ns = nuevo.split()
    i = 0
    while i <= len(words) - len(vs_):
        if [nrm(w_[0]) for w_ in words[i:i + len(vs_)]] == vs_:
            a_, b_ = words[i][1], words[i + len(vs_) - 1][2]
            rep = []
            for k_, nw in enumerate(ns):
                ta = a_ + (b_ - a_) * k_ / max(1, len(ns)); tb = a_ + (b_ - a_) * (k_ + 1) / max(1, len(ns))
                rep.append([nw, ta, tb])
            words[i:i + len(vs_)] = rep; i += max(1, len(rep))
        else:
            i += 1
json.dump(words, open(out + ".palabras.json", "w"))
print(" ".join(w_[0] for w_ in words))
# 3) picos de volumen (zoom a la cara)
r = subprocess.run(["ffmpeg", "-i", base, "-af", "asetnsamples=4800,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
ts_ = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r)]
vs = [float(x) if x not in ("-inf", "inf") else -99 for x in re.findall(r"RMS_level=(-?[\w.]+)", r)]
val = sorted(v for v in vs if v > -90); med = val[len(val) // 2] if val else -30
umb = max(med + 8, val[int(len(val) * 0.95)] if val else -10)
picos = []
for t_, v in sorted(zip(ts_, vs), key=lambda x: -x[1]):
    if v < umb or len(picos) >= 5: break
    if all(abs(t_ - o) > 2.0 for o in picos): picos.append(t_)
picos = sorted(picos + cfg.get("zoom_extra", []))
print("picos", [round(p, 1) for p in picos])
# 4) subtítulos ASS
COL = {"amarillo": "&H0000E5FF&", "verde": "&H0050FF7A&", "rojo": "&H003C3CFF&", "cian": "&H00FFE14D&"}
col = COL[cfg.get("color", "amarillo")]
def at(t): t = max(t, 0); return f"0:{int(t // 60):02d}:{t % 60:05.2f}"
y_tit = AC; y_sub = AC + int(AJ * 0.40)
ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
       "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
       "Style: T,TikTok Sans Black,74,&H00111111,&H00111111,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,3,16,0,5,60,60,0,1",
       "Style: S,TikTok Sans Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,7,3,5,50,50,0,1",
       "Style: AD,TikTok Sans SemiBold,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,3,5,0,7,22,22,18,1",
       "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
       f"Dialogue: 3,{at(0)},{at(3.5)},AD,,0,0,0,,#ad"]
tit = cfg["titulo"]
if len(re.sub(r"\*", "", tit)) > 24 and "\\N" not in tit:
    ws_ = tit.split(); best = min(range(1, len(ws_)), key=lambda i: abs(len(" ".join(ws_[:i])) - len(" ".join(ws_[i:]))))
    tit = " ".join(ws_[:best]) + "\\N" + " ".join(ws_[best:])
# *palabra* -> rojo
tit = re.sub(r"\*(.+?)\*", r"{\\c&H002020E8&}\1{\\c&H00111111&}", tit)
ass.append(f"Dialogue: 2,{at(0)},{at(dur + 1)},T,,0,0,0,,{{\\pos(540,{y_tit})}}{tit}")
# grupos de 1-3 palabras
grupos, g = [], []
for w_ in words:
    if g and (len(g) >= 3 or w_[1] - g[-1][2] > 0.35 or len(" ".join(x[0] for x in g + [w_])) > 16):
        grupos.append(g); g = []
    g.append(w_)
if g: grupos.append(g)
for k, g in enumerate(grupos):
    ws = [re.sub(r"[^\w'$%?!]", "", x[0]).upper() for x in g]
    for i, x in enumerate(g):
        a = x[1]; b = g[i + 1][1] if i + 1 < len(g) else (min(x[2] + 0.2, grupos[k + 1][0][1]) if k + 1 < len(grupos) else x[2] + 0.3)
        if b <= a: continue
        txt = " ".join((f"{{\\c{col}}}{w}{{\\c&H00FFFFFF&}}" if j == i else w) for j, w in enumerate(ws))
        pop = "\\fscx85\\fscy85\\t(0,80,\\fscx100\\fscy100)" if i == 0 else ""
        ass.append(f"Dialogue: 0,{at(a)},{at(b)},S,,0,0,0,,{{\\pos(540,{y_sub}){pop}}}{txt}")
open(f"{tmp}/s.ass", "w").write("\n".join(ass) + "\n")
# 5) composición
x, y, w, h = cfg["cam"]; gx0, gx1 = cfg.get("juego_x", [0.235, 0.765]); gy0, gy1 = cfg.get("juego_y", [0.0, 0.80])
zexp = "+".join(f"0.12*between(t,{p - 0.05:.2f},{p + 0.7:.2f})" for p in picos)
zexp = f"1+{zexp}" if zexp else "1"
fy = cfg.get("cam_y", 0.25)
vf = (f"[0:v]split=2[c][g];"
      f"[c]crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},crop='min(iw,ih*{W}/{AC})':'min(ih,iw*{AC}/{W})':'(iw-ow)/2':'(ih-oh)*{fy}',"
      f"scale={W}:{AC}:flags=lanczos,unsharp=5:5:0.7,"
      f"scale=w='{W}*({zexp})':h='{AC}*({zexp})':eval=frame:flags=bicubic,crop={W}:{AC}:'(iw-ow)/2':'(ih-oh)*0.35'[top];"
      f"[g]crop=iw*{gx1 - gx0}:ih*{gy1 - gy0}:iw*{gx0}:ih*{gy0},crop='min(iw,ih*{W}/{AJ})':'min(ih,iw*{AJ}/{W})',scale={W}:{AJ}:flags=lanczos,unsharp=5:5:0.4[bot];"
      f"[top][bot]vstack,eq=saturation=1.08:contrast=1.03,subtitles={tmp}/s.ass:fontsdir={FONTS}[v]")
run(["ffmpeg", "-v", "error", "-y", "-i", base, "-filter_complex", vf, "-map", "[v]", "-map", "0:a",
     "-af", f"loudnorm=I=-13:TP=-1:LRA=9,afade=t=out:st={dur - 0.15:.2f}:d=0.15",
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
print("ok", out, round(dur, 2))
