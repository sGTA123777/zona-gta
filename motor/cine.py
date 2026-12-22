# -*- coding: utf-8 -*-
"""Motor CINE (22-dic-2026): edición de calidad para historias. "motor": "cine" + jobs/<id>/edicion.py con PLANOS, TEXTOS y sonido.
Medido contra un edit de 17M: planos ~1.5 s, cámara siempre en movimiento, cortes en el golpe de la música, color por acto, textos dentro de la escena.
Uso: python motor/cine.py <id> [--cuadros 0.5,3.1 hoja.jpg]"""
import sys, os, json, subprocess, pathlib, importlib.util
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = pathlib.Path(__file__).resolve().parent; RAIZ = AQUI.parent; W, H, FPS = 1080, 1920, 30
F32 = np.float32
sua = lambda k: k * k * (3 - 2 * k); cl = lambda x, a=0., b=1.: max(a, min(b, x)); pr = lambda t, a, b: cl((t - a) / (b - a)); mix = lambda a, b, k: a + (b - a) * k
def claves(K, u):   # interpolación suave entre puntos [(u, v...), ...]
    for a, b in zip(K, K[1:]):
        if u <= b[0]: k = sua(pr(u, a[0], b[0])); return [mix(x, y, k) for x, y in zip(a[1:], b[1:])]
    return list(K[-1][1:])
class Fuente:
    def __init__(s, f, rect):
        s.f, s.r, s.c = f, rect, {}; s.fps = eval(sh(f'ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "{f}"').strip().strip(","))
    def cargar(s, a, b):
        x, y, w, h = s.r; a = max(0, a - .1); raw = subprocess.run(f'ffmpeg -v error -ss {a} -t {b - a + .25} -i "{s.f}" -vf crop={w}:{h}:{x}:{y} -f rawvideo -pix_fmt bgr24 -', shell=True, capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3); return a, fr
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: raise SystemExit(c[:200] + "\n" + r.stderr[-500:])
    return r.stdout
def muestra(a, fr, fps, t):   # mezcla de cuadros vecinos: velocidad variable sin brincos
    p = cl((t - a) * fps, 0, len(fr) - 1.001); i = int(p); k = p - i
    return fr[i] if k < .08 else fr[i + 1] if k > .92 else cv2.addWeighted(fr[i], 1 - k, fr[i + 1], k, 0)
YY, XX = np.mgrid[0:H, 0:W].astype(F32); VIN = 1 - .42 * np.clip(((XX - W / 2) / (W * .78)) ** 2 + ((YY - H * .47) / (H * .66)) ** 2, 0, 1)[..., None] ** 1.3
RNG = np.random.default_rng(5); GR = [cv2.GaussianBlur(RNG.normal(0, 1, (H, W)).astype(F32), (0, 0), .8)[..., None] * 9 for _ in range(6)]
def encuadre(img, cx, cy, w, giro=0., asp=None):
    """recorta (cx, cy, ancho) a 9:16; si la fuente no alcanza de alto, extiende arriba y abajo con la misma textura desenfocada (sin franjas)"""
    h, wi = img.shape[:2]; asp = asp or H / W; al = w * asp; alto = H
    if al > h: al = h; alto = int(round(W * al / w))
    s = W / w; cy = cl(cy, al / 2, h - al / 2); cx = cl(cx, w / 2, wi - w / 2)
    M = cv2.getRotationMatrix2D((cx, cy), giro, s); M[0, 2] += W / 2 - cx; M[1, 2] += alto / 2 - cy
    o = cv2.warpAffine(img, M, (W, alto), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if s > 1.3: o = cv2.addWeighted(o, 1.45, cv2.GaussianBlur(o, (0, 0), 2.2), -.45, 0)
    if alto >= H - 2: return cv2.resize(o, (W, H)) if alto != H else o
    ar = int((H - alto) * .42); ab = H - alto - ar; g = cv2.copyMakeBorder(o, ar, ab, 0, 0, cv2.BORDER_REFLECT)
    ch = cv2.resize(g, (W // 8, H // 8), interpolation=cv2.INTER_AREA); bl = cv2.resize(cv2.GaussianBlur(ch, (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC)
    y = np.arange(H, dtype=F32); m = np.clip(np.minimum((y - ar) / 150, (H - ab - y) / 150), 0, 1); m = (m * m * (3 - 2 * m))[:, None, None]
    return (g * m + bl * (1 - m)).astype(np.uint8)
TONOS = {"calido": (1.06, (.90, .99, 1.09), .98, 1.1), "frio": (.42, (1.16, 1.0, .84), .80, 1.12), "neon": (1.5, (1.10, .94, 1.12), 1.02, 1.16), "neutro": (1.0, (1, 1, 1), 1, 1.05), "gris": (.22, (1.1, 1.0, .92), .74, 1.15)}
def tono(x, n, k=1., m=None):
    p = np.array([*TONOS[n]], dtype=object)
    if m: q = TONOS[m]; p = [mix(p[0], q[0], k), [mix(a, b, k) for a, b in zip(p[1], q[1])], mix(p[2], q[2], k), mix(p[3], q[3], k)]
    x = x.astype(F32) / 255; g = (x @ np.array([.114, .587, .299], F32))[..., None]; x = (g + (x - g) * p[0]) * np.array(p[1], F32) * p[2]; x = (x - .46) * p[3] + .46
    x = np.clip(x, 0, 1.2); x = x / (1 + np.maximum(0, x - .82) * .75); return x * 255
def brillo(x, k=.3):
    s = cv2.resize(np.clip(x, 0, 255), (W // 6, H // 6), interpolation=cv2.INTER_AREA); s = np.maximum(0, s - 165) * 1.8; s = cv2.GaussianBlur(s, (0, 0), 14); return 255 - (255 - np.clip(x, 0, 255)) * (1 - np.clip(cv2.resize(s, (W, H)) / 255 * k, 0, 1))
def barrido(x, k):   # desenfoque de movimiento horizontal
    n = int(k) | 1; return cv2.blur(x, (n, 1)) if n > 2 else x
FU = {}
def fuente(t, f="Poppins-Bold.ttf"): return FU.setdefault((t, f), ImageFont.truetype(str(AQUI / "fonts" / f), t))
def capa(txt, tam, f="Poppins-Bold.ttf", color=(255, 255, 255), sep=0):
    fo = fuente(tam, f); w = int(sum(fo.getlength(c) + sep for c in txt)) + 60; im = Image.new("RGBA", (w, int(tam * 1.5) + 40)); d = ImageDraw.Draw(im); x = 30
    for c in txt: d.text((x, 20), c, font=fo, fill=color); x += fo.getlength(c) + sep
    return np.array(im)[..., [2, 1, 0, 3]].astype(F32)
def pega(x, cp, cx, cy, a=1., z=1., multiplica=False, mascara=None):
    if a <= .01: return x
    if z != 1: cp = cv2.resize(cp, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC)
    h, w = cp.shape[:2]; X, Y = int(cx - w / 2), int(cy - h / 2); a0, b0 = max(0, -X), max(0, -Y); X2, Y2 = min(W, X + w), min(H, Y + h); X, Y = max(0, X), max(0, Y)
    if X2 <= X or Y2 <= Y: return x
    c = cp[b0:b0 + Y2 - Y, a0:a0 + X2 - X]; m = c[..., 3:] / 255 * a
    if mascara is not None: m = m * (1 - mascara[Y:Y2, X:X2, None])
    z_ = x[Y:Y2, X:X2]; x[Y:Y2, X:X2] = z_ * (1 - m) + (z_ * c[..., :3] / 255 if multiplica else c[..., :3]) * m; return x
def subtitulo(x, t, S, y=1395):
    for a, b, txt in S:
        if a <= t < b:
            fo = fuente(76); ps = txt.split(); ls = [[]]
            for p in ps:
                if fo.getlength(" ".join(ls[-1] + [p])) > 860 and ls[-1]: ls.append([])
                ls[-1].append(p)
            im = Image.new("RGBA", (W, 110 * len(ls) + 60)); d = ImageDraw.Draw(im); n = 0; paso = min(.2, (b - a) * .6 / max(1, len(ps)))
            for i, l in enumerate(ls):
                X = W / 2 - fo.getlength(" ".join(l)) / 2
                for p in l:
                    k = sua(pr(t, a + n * paso, a + n * paso + .16)); d.text((X, 25 + i * 100 + 16 * (1 - k)), p, font=fo, fill=(255, 255, 255, int(255 * k))); X += fo.getlength(p + " "); n += 1
            cp = np.array(im)[..., [2, 1, 0, 3]].astype(F32); so = cp.copy(); so[..., :3] = 0; so[..., 3] = np.clip(cv2.GaussianBlur(cp[..., 3], (0, 0), 13) * 1.9, 0, 255) * .8; f = 1 - pr(t, b - .14, b)
            x = pega(x, so, W / 2, y + 6, f); x = pega(x, cp, W / 2, y, f)
    return x
def main():
    vid = sys.argv[1]; T = pathlib.Path(f"/tmp/cine_{vid}"); T.mkdir(exist_ok=True); job = json.load(open(RAIZ / "jobs" / vid / "job.json", encoding="utf-8")); OUT = RAIZ / "out"; OUT.mkdir(exist_ok=True)
    for n, u in job["brutas"].items():
        if not (T / f"{n}.mp4").exists(): sh(f'curl -sSfL -o {T}/{n}.mp4 "{u}"')
    for i, u in enumerate(job.get("voces", [])):
        if not (T / f"voz{i}.wav").exists(): sh(f'curl -sSfL -o {T}/voz{i}.wav "{u}"')
    sp = importlib.util.spec_from_file_location("edicion", RAIZ / "jobs" / vid / "edicion.py"); ed = importlib.util.module_from_spec(sp); sys.modules["cine"] = sys.modules["__main__"]; ed.T = T; sp.loader.exec_module(ed); ed.preparar(T)
    fin = lambda x, i: np.clip(x * VIN + GR[(i * 7) % 6] * .55, 0, 255).astype(np.uint8)
    if "--cuadros" in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index("--cuadros") + 1].split(",")]; c = [cv2.resize(fin(ed.cuadro(t), i), (270, 480), interpolation=cv2.INTER_AREA) for i, t in enumerate(ts)]
        while len(c) % 8: c.append(np.zeros_like(c[0]))
        cv2.imwrite(sys.argv[-1], np.vstack([np.hstack(c[i:i + 8]) for i in range(0, len(c), 8)])); return
    ff = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p {T}/v.mp4", shell=True, stdin=subprocess.PIPE)
    for i in range(int(ed.D * FPS)): ff.stdin.write(fin(ed.cuadro(i / FPS), i).tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    ed.sonido(T, T / "a.wav"); sh(f'ffmpeg -v error -y -i {T}/v.mp4 -i {T}/a.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=14,aresample=48000" -c:a aac -b:a 192k -t {ed.D} -movflags +faststart {OUT}/short.mp4')
    open(OUT / "preparacion.md", "w", encoding="utf-8").write(f"# Cine {vid}: {ed.D} s\n")
    if os.environ.get("GEMINI_KEY"): subprocess.run([sys.executable, str(AQUI / "revisar.py"), str(OUT / "short.mp4"), str(RAIZ / "jobs" / vid / "job.json"), str(OUT / "revision.md")])
    print("LISTO")
if __name__ == "__main__": main()
