# Arma el Short: cuadros -> video 1080x1920, voz, subtítulos grandes por bloques, efectos de sonido en cada corte.
import json, os, re, subprocess, glob
G = json.load(open(os.environ.get("GUION", "motor/animar/guion.json"), encoding="utf-8")); T = json.load(open("out/tiempos.json"))
FPS = 24
def ts(s): h = int(s // 3600); m = int(s % 3600 // 60); return f"{h}:{m:02d}:{s % 60:05.2f}"
ass = ["[Script Info]", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Sub,Anton,118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,8,3,8,50,50,380,1",
       "Style: Tit,Anton,104,&H0000E6FF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,8,4,8,60,60,130,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ass.append(f"Dialogue: 1,{ts(0)},{ts(T['inicios'][1])},Tit,,0,0,0,,{{\\fad(80,120)}}{G['titulo']}")
for i, l in enumerate(G["lineas"]):
    pal = l["texto"].split(); t0 = T["inicios"][i]; d = T["duraciones"][i]
    bloques, b = [], []
    for w in pal:
        b.append(w)
        if len(b) >= 3 or w.endswith((",", ".", "?", "!")): bloques.append(b); b = []
    if b: bloques.append(b)
    pesos = [sum(len(w) + 1 for w in bl) for bl in bloques]; tot = sum(pesos); t = t0
    PW = T.get("palabras", [None] * len(G["lineas"]))[i]
    if PW and len(PW) == len(re.findall(r"\w+", l["voz"])) and len(pal) == len(l["voz"].split()):
        # tiempos reales de cada palabra (alinear.py): cada bloque entra cuando se dice su primera palabra
        k = 0; ini = []
        for bl in bloques: ini.append(k); k += len(bl)
        cuenta = [len(re.findall(r"\w+", x)) for x in l["voz"].split()]
        pos = [sum(cuenta[:k]) for k in ini]
        starts = [PW[min(p_, len(PW) - 1)][0] for p_ in pos] + [PW[-1][1] + 0.25]
        for b_, bl in enumerate(bloques):
            txt = " ".join("{\\c&H00E6FF&}" + w + "{\\c&HFFFFFF&}" if w.strip("¿?.,!").isupper() and len(w) > 2 else w for w in bl)
            ass.append(f"Dialogue: 0,{ts(starts[b_])},{ts(starts[b_ + 1])},Sub,,0,0,0,,{{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}}{txt}")
        continue
    for bl, p in zip(bloques, pesos):
        dd = d * p / tot
        txt = " ".join("{\\c&H00E6FF&}" + w + "{\\c&HFFFFFF&}" if w.strip("¿?.,!").isupper() and len(w) > 2 else w for w in bl)
        ass.append(f"Dialogue: 0,{ts(t)},{ts(t + dd)},Sub,,0,0,0,,{{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}}{txt}")
        t += dd
# contador de profundidad (guion "contador": [[desde, hasta] por plano]) arriba, bajo el título
if G.get("contador"):
    ass.insert(ass.index("[Events]") - 1, "Style: Cnt,Anton,92,&H0000E6FF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,7,3,8,60,60,255,1")
    def eio(x): x = max(0.0, min(1.0, x)); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
    n_ = len(T["inicios"]); D_ = [(T["inicios"][i + 1] if i + 1 < n_ else T["total"]) - T["inicios"][i] for i in range(n_)]
    paso = 1 / 12; t = 0.0; prev = None
    while t < T["total"]:
        i = max([k for k in range(n_) if T["inicios"][k] <= t + 1e-6], default=0); a, b = G["contador"][min(i, len(G["contador"]) - 1)]
        v = int(round(a + (b - a) * eio((t - T["inicios"][i]) / max(0.3, D_[i] * 0.92))))
        txt = f"{v:,} m"
        if prev and prev[0] == txt: prev[2] = t + paso
        else:
            if prev: ass.append(f"Dialogue: 2,{ts(prev[1])},{ts(prev[2])},Cnt,,0,0,0,,{prev[0]}")
            prev = [txt, t, t + paso]
        t += paso
    ass.append(f"Dialogue: 2,{ts(prev[1])},{ts(T['total'] + 1)},Cnt,,0,0,0,,{prev[0]}")
open("/tmp/subs.ass", "w", encoding="utf-8").write("\n".join(ass))
# efectos: whoosh en cada corte, "boing" cuando entra Tito, "ding" al final
sfx = []
subprocess.run("ffmpeg -v error -y -f lavfi -i 'anoisesrc=d=0.45:c=pink:a=0.6' -af 'bandpass=f=1200:w=900,afade=t=in:d=0.15,afade=t=out:st=0.2:d=0.25,volume=1.6' -ar 48000 -ac 1 /tmp/whoosh.wav", shell=True, check=True)
subprocess.run("ffmpeg -v error -y -f lavfi -i \"aevalsrc='0.5*sin(2*PI*(220+380*t)*t)*exp(-5*t)':d=0.5\" -ar 48000 -ac 1 /tmp/boing.wav", shell=True, check=True)
subprocess.run("ffmpeg -v error -y -f lavfi -i \"aevalsrc='0.35*(sin(2*PI*1320*t)+0.5*sin(2*PI*1980*t))*exp(-6*t)':d=0.8\" -ar 48000 -ac 1 /tmp/ding.wav", shell=True, check=True)
for t in T["inicios"][1:]: sfx.append(("/tmp/whoosh.wav", max(0, t - 0.2)))
subprocess.run("ffmpeg -v error -y -f lavfi -i \"aevalsrc='0.9*sin(2*PI*(70+90*exp(-25*t))*t)*exp(-14*t)':d=0.35\" -ar 48000 -ac 1 /tmp/golpe.wav", shell=True, check=True)
# bloque de metal que se asienta: golpe seco y corto
subprocess.run("ffmpeg -v error -y -f lavfi -i \"aevalsrc='0.7*sin(2*PI*180*t)*exp(-40*t)+0.25*sin(2*PI*620*t)*exp(-60*t)':d=0.15\" -ar 48000 -ac 1 /tmp/tac.wav", shell=True, check=True)
subprocess.run("ffmpeg -v error -y -f lavfi -i \"aevalsrc='0.6*sin(2*PI*(500+900*t)*t)*exp(-22*t)':d=0.2\" -ar 48000 -ac 1 /tmp/pop.wav", shell=True, check=True)
# respaldos sintéticos de los sonidos del océano (Freesound los cambia por reales si hay clave)
subprocess.run("ffmpeg -v error -y -f lavfi -i 'anoisesrc=d=1.2:c=brown:a=0.9' -af 'lowpass=f=1800,afade=t=in:d=0.02,afade=t=out:st=0.2:d=1.0,volume=2' -ar 48000 -ac 1 /tmp/splash.wav", shell=True, check=True)
subprocess.run("ffmpeg -v error -y -f lavfi -i \"aevalsrc='0.4*sin(2*PI*(300+600*mod(t*7,1))*t)*exp(-3*mod(t*7,1))':d=1.5\" -af 'afade=t=out:st=1:d=0.5' -ar 48000 -ac 1 /tmp/burbujas.wav", shell=True, check=True)
subprocess.run("ffmpeg -v error -y -f lavfi -i 'anoisesrc=d=0.5:c=white:a=0.8' -af 'highpass=f=900,afade=t=out:st=0.05:d=0.45,volume=1.4' -ar 48000 -ac 1 /tmp/crujido.wav", shell=True, check=True)
if os.environ.get("FREESOUND_API_KEY"): subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx_freesound.py")])
if os.path.exists("out/sfx.json"):
    for tipo, t in json.load(open("out/sfx.json")): sfx.append((f"/tmp/{tipo}.wav", t))
else:
    sfx.append(("/tmp/boing.wav", T["inicios"][1] + 0.3))
sfx.append(("/tmp/ding.wav", T["inicios"][-1] + 0.1))
ins = " ".join(f"-i {f}" for f, _ in sfx)
mix = "".join(f"[{k + 1}:a]adelay={int(t * 1000)}|{int(t * 1000)},volume=0.55[s{k}];" for k, (f, t) in enumerate(sfx))
musica = os.environ.get("MUSICA", "")
extra = ""
if musica and os.path.exists(musica):
    ins += f" -stream_loop -1 -i '{musica}'"; m = len(sfx) + 1
    extra = f"[{m}:a]volume=0.22,atrim=0:{T['total'] + 0.5},afade=t=out:st={T['total'] - 1}:d=1.4[mus];"
    mix = extra + mix + "[0:a]asplit=2[v1][v2];[mus][v2]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=300[musd];"
    mix += "[v1]" + "".join(f"[s{k}]" for k in range(len(sfx))) + f"[musd]amix=inputs={len(sfx) + 2}:normalize=0,loudnorm=I=-14:TP=-1.5[a]"
else:
    mix += "[0:a]" + "".join(f"[s{k}]" for k in range(len(sfx))) + f"amix=inputs={len(sfx) + 1}:normalize=0,loudnorm=I=-14:TP=-1.5[a]"
subprocess.run(f"ffmpeg -v error -y -i out/voz.wav {ins} -filter_complex '{mix}' -map '[a]' -ar 48000 /tmp/audio.wav", shell=True, check=True)
fr = sorted(glob.glob("frames/f_*.jpg")); print("cuadros", len(fr))
IMG = os.environ.get("IMAGEN", ""); IP = int(os.environ.get("IMG_PLANO", "-1"))
if IMG and os.path.exists(IMG) and 0 <= IP < len(T["inicios"]):
    # foto real del ejemplo (dominio público) como tarjeta encima del video, con borde blanco y entrada suave
    a0 = T["inicios"][IP] + 0.3; a1 = (T["inicios"][IP + 1] if IP + 1 < len(T["inicios"]) else T["total"]) - 0.2
    fc = (f"[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.4[v];"
          f"[2:v]scale=860:-2,pad=iw+28:ih+28:14:14:white,format=rgba,fade=t=in:st={a0}:d=0.35:alpha=1,fade=t=out:st={a1 - 0.3}:d=0.3:alpha=1[im];"
          f"[v][im]overlay=(W-w)/2:(H-h)/2+60:enable='between(t,{a0},{a1})',subtitles=/tmp/subs.ass:fontsdir=motor/fonts,format=yuv420p[o]")
    subprocess.run(f"ffmpeg -v error -y -framerate {FPS} -start_number 0 -i frames/f_%04d.jpg -i /tmp/audio.wav -loop 1 -framerate {FPS} -i {IMG} "
                   f"-filter_complex \"{fc}\" -map '[o]' -map 1:a -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -shortest out/short_prueba.mp4", shell=True, check=True)
    print("listo con imagen", os.path.getsize("out/short_prueba.mp4")); raise SystemExit
subprocess.run(f"ffmpeg -v error -y -framerate {FPS} -start_number 0 -i frames/f_%04d.jpg -i /tmp/audio.wav "
               f"-vf \"scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,subtitles=/tmp/subs.ass:fontsdir=motor/fonts,format=yuv420p\" "
               f"-c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -shortest out/short_prueba.mp4", shell=True, check=True)
print("listo", os.path.getsize("out/short_prueba.mp4"))
