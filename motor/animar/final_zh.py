# Zona Historia: sonido + subtítulos + video final. Uso: python final_zh.py guion.json salida.mp4   (frames/, out/voz.wav, out/tiempos.json, /tmp/musica.wav)
import json, os, re, subprocess, sys, urllib.parse, urllib.request
G = json.load(open(sys.argv[1])); T = json.load(open("out/tiempos.json")); I = T["inicios"] + [T["total"]]; KEY = os.environ.get("FREESOUND_API_KEY", ""); sh = lambda c: subprocess.run(c, shell=True, check=True)
B = {"viento": ("wind howling", 8, 90), "metal": ("metal creak", 3.5, 30), "trueno": ("metal impact deep", 3, 12), "whoosh": ("whoosh swing fast", .6, 2), "splash": ("water splash big", 1.6, 5), "servir": ("pouring drink glass", 1.6, 8), "trago": ("gulp drinking swallow", .8, 4), "camara": ("camera shutter click", .6, 3), "pasos": ("marching footsteps", 3, 20), "susto": ("woman gasp", .9, 4), "madera": ("wood thud impact", .6, 3), "polea": ("rope creak", 2.5, 12), "corazon": ("heartbeat slow", 4, 20), "gente": ("crowd panic screaming", 4, 40), "tela": ("fabric rustle clothes", 1, 5), "burbujas": ("underwater bubbles", 2.5, 12), "frio": ("man breathing heavy", 2.5, 20), "reloj": ("clock ticking", 5, 40), "olas": ("calm sea waves gentle", 9, 90), "golpe": ("body hit punch thud", .7, 3), "mano": ("hand clap single", .5, 3), "hielo": ("ice cracking freeze", 1.6, 8), "apagon": ("power down electric", 1.6, 6), "agua": ("water stream river", 4, 90), "choque": ("ship crash metal impact", 3, 12), "campana": ("ship bell ding", 1.6, 6), "papel": ("paper drop", .5, 3), "morse": ("morse code", 2.2, 30), "ronca": ("man snoring", 2.2, 15), "digital": ("ui blip data", .8, 4), "viva": ("small crowd cheer short", 1.4, 6), "correr": ("running footsteps wood", 1.6, 12)}
B.update({k: tuple(v) for k, v in G.get("busca", {}).items()})   # sonidos propios de cada historia: nombre -> [búsqueda, segundos, duración máxima]
if "sonidos" in G: B = {k: v for k, v in B.items() if k in {q[0] for q in G["sonidos"]} | {"whoosh"}}
usados = {}
for k, (q, corte, dm) in B.items():
    sint = f"ffmpeg -v error -y -f lavfi -i 'anoisesrc=d={min(corte, 1)}:c=brown:a=0.5' -af 'afade=t=out:st=0.05:d={min(corte, 1) - .06}' -ar 48000 -ac 1 /tmp/z_{k}.wav"
    try:
        u = "https://freesound.org/apiv2/search/text/?" + urllib.parse.urlencode(dict(query=q, filter=f'license:"Creative Commons 0" duration:[0.1 TO {dm}]', sort="rating_desc", fields="id,name,license,previews", page_size=10, token=KEY)); r = json.load(urllib.request.urlopen(u, timeout=30))["results"]; s = next(x for x in r if ("zero" in x["license"] or "Commons 0" in x["license"]) and not any(m in x["name"].lower() for m in ("nightmare", "music", "song", "voice", "street", "tragedy", "disaster", "melody", "woman", "female", "sleep")))
        urllib.request.urlretrieve(s["previews"]["preview-hq-mp3"], "/tmp/x.mp3"); sh(f"ffmpeg -v error -y -i /tmp/x.mp3 -af 'silenceremove=start_periods=1:start_threshold=-42dB,atrim=0:{corte},afade=t=out:st={corte * .65}:d={corte * .35},loudnorm=I=-18' -ar 48000 -ac 1 /tmp/z_{k}.wav"); usados[k] = [s["id"], s["name"]]
    except Exception as e: print("sfx", k, repr(e)[:80]); sh(sint)
json.dump(usados, open("sonidos.json", "w"), ensure_ascii=False, indent=1)
D = lambda i: I[i + 1] - I[i]; S = []
def x(k, i, u=0., v=.6, s=0.): S.append((f"/tmp/z_{k}.wav", max(0, I[i] + u * D(i) + s), v))
for i in range(1, len(I) - 1): x("whoosh", i, v=.22 if i < 19 else .10, s=-.15)
CO = eval(re.search(r"^CORTES = (\{.*?\]\})", open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), G.get("escena", "escena_zh.py"))).read(), re.S | re.M).group(1))   # un soplido suave en cada corte de cámara
for i, q in CO.items():
    for a in q[1:]: x("whoosh", i, a[0], .13, -.12)
def video1():
    x("viento", 0, v=.35); x("metal", 0, v=.7); x("madera", 0, 0, .9, .35); x("agua", 0, .2, .35); x("trago", 1, .3, .7); x("camara", 2, .08, .8); x("pasos", 3, 0, .5); x("pasos", 3, .5, .4)
    c = 1.9 if D(4) > 3.2 else D(4)
    for j in range(int(D(4) / c)): x("susto", 4, 0, .5, j * c + .36 * c); x("whoosh", 4, 0, .6, j * c + .45 * c); x("madera", 4, 0, .7, j * c + .82 * c)
    x("polea", 5, .3, .6); x("servir", 6, .2, .8); x("trago", 6, .75, .7); x("corazon", 7, 0, .7); x("viento", 7, 0, .4)
    for j in range(int(D(8) / 1.15)): x("whoosh", 8, 0, .65, j * 1.15 + .42)
    for j in range(6):
        s = j * .33 - .5 + 1.03
        if s < D(9): x("splash", 9, 0, .55, s)
    x("metal", 10, 0, 1.); x("trueno", 10, .35, 1.); x("apagon", 10, .4, .7); x("gente", 11, 0, .5); x("madera", 11, .6, .8); x("tela", 12, .4, .8); x("metal", 12, .1, .5); x("agua", 13, 0, .8); x("burbujas", 13, .5, .6); x("viento", 14, 0, .3); x("frio", 14, .1, .3); x("reloj", 15, 0, .7); x("olas", 16, 0, .4); x("golpe", 17, .5, .9); x("splash", 17, .52, .9); x("mano", 18, .5, .8); x("hielo", 19, .45, .8); x("viento", 20, 0, .4); x("metal", 20, .2, .6)
if "sonidos" in G: [x(*q) for q in G["sonidos"]]   # [sonido, toma, fracción, volumen, segundos extra]
else: video1()
S = [a for a in S if a[1] < T["total"] - .1]; ins = " ".join(f"-i {f}" for f, _, _ in S); fc = "".join(f"[{k + 2}:a]adelay={int(s * 1000)}|{int(s * 1000)},volume={v}[s{k}];" for k, (_, s, v) in enumerate(S))
fc += "[0:a]asplit=2[v1][v2];[1:a]aformat=channel_layouts=mono,volume=0.42[mu];" + "".join(f"[s{k}]" for k in range(len(S))) + f"[mu]amix=inputs={len(S) + 1}:normalize=0[f];[f][v2]sidechaincompress=threshold=0.03:ratio=4:attack=15:release=260[fd];[v1]volume=1.25[vv];[vv][fd]amix=inputs=2:normalize=0,atrim=0:{T['total']},loudnorm=I=-14:TP=-1.5:LRA=9,volume=2.2dB,alimiter=limit=0.84:level=false[a]"
sh(f"ffmpeg -v error -y -i out/voz.wav -i /tmp/musica.wav {ins} -filter_complex '{fc}' -map '[a]' -ar 48000 /tmp/audio.wav")
ts = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
A = ["[Script Info]", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding", "Style: R,Anton,TAM,&H002820C4,&H00FFFFFF,&H00120C0E,&H00000000,0,1,0,0,100,100,1,0,1,12,0,5,40,40,0,1", "Style: B,Anton,TAM,&H00FFFFFF,&H00FFFFFF,&H00120C0E,&H00000000,0,1,0,0,100,100,1,0,1,5,0,5,40,40,0,1", "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for i, l in enumerate(G["lineas"]):
    P = l.get("texto", l["voz"]).split(); C = [max(1, len(re.findall(r"\w+", w))) for w in l["voz"].split()]; W = T["palabras"][i]; g = []; b = []
    for k, w in enumerate(P):
        if b and len(" ".join(P[j] for j in b + [k])) > 14: g.append(b); b = []
        b.append(k)
        if len(b) >= 3 or w[-1] in ",.?!:": g.append(b); b = []
    if b: g.append(b)
    ini = [W[min(len(W) - 1, sum(C[:x_[0]]))][0] for x_ in g] + [min(W[-1][1] + .3, I[i + 1])]
    for j, x_ in enumerate(g):
        tx = " ".join(P[k] for k in x_).upper(); an = "\\fscx82\\fscy82\\t(0,80,\\fscx100\\fscy100)"
        for ly, st, dx, dy in ((0, "R", 5, 7), (1, "B", 0, 0)): A.append(f"Dialogue: {ly},{ts(ini[j])},{ts(max(ini[j] + .1, ini[j + 1]))},{st},,0,0,0,,{{\\pos({540 + dx},{1395 + dy}){an}}}{tx}")
open("/tmp/s.ass", "w").write("\n".join(A).replace(",TAM,", f",{G.get('tam', 150)},")); sh(f"ffmpeg -v error -y -framerate 24 -start_number 0 -i frames/f_%04d.jpg -i /tmp/audio.wav -vf 'subtitles=/tmp/s.ass:fontsdir=motor/fonts,format=yuv420p' -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -shortest -movflags +faststart {sys.argv[2]}")
