# Liberó a su "hermana". Risa negra con escena real del juego. Coordenadas de fuente siempre en 2560x1440 (a: MindYourGames, c: Croke Gaming).
from cine import *
D = 24.3
SUBS = [(-.6, 1.95, "Esta chica cree que una orca…"), (1.95, 3.2, "es su hermana."), (3.3, 4.6, "Y para que la reconozca,"), (4.6, 6.45, "se bañó en carnada de pescado."),
        (6.55, 7.65, "Se roban a la orca"), (7.65, 8.8, "y se la llevan al mar."), (8.9, 10.5, "Hasta le regala un collar"), (10.5, 12.35, "para que la proteja siempre."),
        (16.95, 18.5, "¡Para! ¡Soy tu hermana!"), (21.0, 23.1, "Bueno… sí la reconoció."), (23.15, 25.5, "Como cena.")]
# inicio, archivo, (y, alto) útil, desde, hasta, claves (u, cx, cy, ancho) en 2560x1440, gamma
A = (84, 1166); C = (242, 950)   # sin los subtítulos en inglés del juego. c viene aplastado: se le regresa su altura (x 1.333)
SAL = [(0, 1250, 640, 725), (.27, 1370, 640, 725), (.56, 1180, 640, 725), (.85, 950, 640, 725), (1, 900, 640, 725)]
P = [(0, "a", (84, 1278), 886.2, 886.95, [(0, 1300, 640, 725), (.45, 1370, 640, 700), (1, 1210, 640, 700)], 1.),   # primero el salto; el final cae al agua y enlaza aquí
     (.85, "a", A, 828.9, 831.5, [(0, 1420, 500, 640), (1, 1490, 480, 500)], .8),
     (3.2, "c", (242, 790), 47.5, 49.0, [(0, 1320, 526, 592), (1, 1320, 560, 480)], .74),
     (4.7, "c", (242, 840), 56.05, 56.95, [(0, 1290, 560, 630), (1, 1290, 520, 580)], .82),
     (5.6, "c", C, 57.95, 58.6, [(0, 1290, 500, 640), (1, 1290, 450, 540)], .82),
     (6.5, "a", A, 795.6, 798.0, [(0, 1290, 640, 656), (1, 1290, 800, 440)], .58),
     (8.85, "a", A, 839.8, 841.5, [(0, 1560, 470, 620), (.45, 1500, 620, 640), (1, 1400, 720, 600)], .62),
     (10.5, "a", A, 842.7, 844.4, [(0, 1640, 520, 620), (1, 1720, 470, 520)], .66),
     (12.4, "a", A, 867.1, 868.1, [(0, 1760, 640, 656), (.4, 1830, 660, 656), (1, 1780, 680, 656)], .85),
     (13.6, "a", A, 868.2, 869.2, [(0, 1800, 700, 656), (1, 2000, 700, 620)], .95),
     (14.6, "a", A, 872.7, 874.3, [(0, 1420, 600, 656), (1, 1560, 520, 656)], .95),
     (16.1, "a", A, 877.45, 878.25, [(0, 1560, 760, 620), (1, 1500, 780, 480)], .9),
     (16.95, "a", A, 880.6, 882.2, [(0, 1420, 700, 600), (.45, 1380, 700, 560), (.8, 1270, 700, 560), (1, 1290, 700, 600)], .88),
     (18.45, "a", A, 879.35, 880.3, [(0, 1700, 540, 656), (1, 1700, 460, 540)], .8),
     (19.4, "a", (84, 1278), 886.05, 887.75, SAL, 1.),
     (21.1, "a", A, 890.0, 891.2, [(0, 1640, 560, 656), (1, 1700, 500, 540)], .8),
     (23.1, "a", (84, 1278), 887.65, 888.75, [(0, 940, 640, 725), (.3, 1000, 640, 725), (1, 1060, 700, 640)], 1.)]
Q = {}
def preparar(T):
    for i, (t, f, (y0, al), a, z, K, g) in enumerate(P):
        dur = (P[i + 1][0] if i + 1 < len(P) else D) - t; v = (z - a) / dur
        x0 = max(0, int(min(k[1] - k[3] / 2 for k in K)) - 60) // 2 * 2; x1 = min(2560, int(max(k[1] + k[3] / 2 for k in K)) + 60) // 2 * 2; al2 = round(al * (4 / 3 if f == "c" else 1) / 2) * 2
        s = min(1, 1100 / (x1 - x0)); w, h = int((x1 - x0) * s) // 2 * 2, int(al2 * s) // 2 * 2; ini = a
        raw = subprocess.run(f'ffmpeg -v error -ss {ini} -t {z - a + .3} -i "{T}/{f}.mp4" -vf "scale=2560:1440:flags=lanczos,crop={x1 - x0}:{al}:{x0}:{y0},scale={w}:{h}:flags=lanczos,setpts=(PTS-STARTPTS)/{v:.5f},fps=30" -f rawvideo -pix_fmt bgr24 -', shell=True, capture_output=True).stdout
        Q[i] = (ini, np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3), x0, y0, s)
mano = lambda t, k=1.: ((np.sin(t * 2.1) + .6 * np.sin(t * 5.3 + 1)) * 5 * k, (np.sin(t * 1.7 + 2) + .5 * np.sin(t * 4.6)) * 5 * k, (np.sin(t * 1.3) + .4 * np.sin(t * 3.9)) * .22 * k)
def cuadro(t):
    t = min(t, D - .001); i = max(j for j, p in enumerate(P) if t >= p[0]); t0, f, _, a, z, K, g = P[i]; t1 = P[i + 1][0] if i + 1 < len(P) else D; u = (t - t0) / (t1 - t0)
    ini, fr, x0, y0, s = Q[i]; cx, cy, w = claves(K, u); dx, dy, gi = mano(t, 1.6 if t0 in (16.1, 16.95) else .7); e = w * s / W
    x = encuadre(fr[min(len(fr) - 1, round((t - t0) * 30))], (cx - x0) * s + dx * e, (cy - y0 if f == "a" else cy) * s + dy * e, w * s, gi)
    x = 255 * np.power(np.clip(x, 0, 255).astype(F32) / 255, g); x = brillo(tono(x, "neutro", .35, "calido"), .22)
    if f == "c" or t0 in (0, 19.4, 23.1):   # la carnada y la salpicada: menos rojo, para que no parezca sangre
        ro = np.clip((x[..., 2] - np.maximum(x[..., 1], x[..., 0]) * 1.25) / 60, 0, 1)[..., None] * (.62 if f == "c" else .4); gr = x @ np.array([.114, .587, .299], F32); x = x * (1 - ro) + (gr[..., None] * np.array([.62, .86, 1.12], F32)) * ro
    if t0 in (3.2, 6.5): x = barrido(x, 110 * (1 - pr(t, t0, t0 + .12)))
    return subtitulo(x, t, SUBS)
def sonido(T, sal):
    import soundfile as sf
    sr = 48000; N = int(D * sr); X = np.zeros((N + sr * 3, 2)); V = np.zeros_like(X)
    lee = lambda f, a=0, l=None, fx="anull": np.frombuffer(subprocess.run(f'ffmpeg -v error -ss {a} {"-t " + str(l) if l else ""} -i "{f}" -af "{fx}" -f f32le -ac 2 -ar {sr} -', shell=True, capture_output=True).stdout, F32).reshape(-1, 2).astype(float)
    def pon(B, y, t, v=1., f=.02, g=None):
        y = y.copy(); k = min(int(f * sr), len(y) // 2); k2 = min(int((g or f) * sr), len(y) // 2); y[:k] *= np.linspace(0, 1, k)[:, None]; y[-k2:] *= np.linspace(1, 0, k2)[:, None]; i = int(t * sr); B[i:i + len(y)] += v * y[:len(B) - i]
    for a, b, t in ((.08, 3.58, 0.03), (3.7, 7.15, 3.25), (7.95, 10.4, 6.55), (10.58, 14.4, 8.88), (14.9, 17.2, 21.0), (17.45, 18.5, 23.12)):
        pon(V, lee(T / "voz0.wav", a, b - a, "atempo=1.07,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2"), t, 1., .01, .04)
    V *= .16 / np.sqrt((V[np.abs(V[:, 0]) > .01] ** 2).mean())
    m = lee(T / "musica.wav")[:N]; q = np.arange(len(m)) / sr; X[:len(m)] += m * np.interp(q, [0, 12.2, 12.5, 16.0, 16.12, 16.13, 24.5], [.8, .8, 1.5, 1.7, 1.7, 1.1, 1.1])[:, None]
    # sonido real del juego
    pon(X, lee(T / "a.mp4", 796.8, 1.2), 6.5, .5, .08); pon(X, lee(T / "a.mp4", 866.8, 2.4), 12.4, 1.2, .1); pon(X, lee(T / "a.mp4", 872.7, 1.5), 14.6, 1.2, .1); pon(X, lee(T / "a.mp4", 886.0, 1.0), 0, .9, .005, .4)
    pon(X, lee(T / "a.mp4", 877.45, .85), 16.1, 2.2, .02); pon(X, lee(T / "a.mp4", 879.3, 3.25), 16.95, 2.6, .03, .3); pon(X, lee(T / "a.mp4", 885.9, 2.0), 19.25, 2.0, .15, .4); pon(X, lee(T / "a.mp4", 889.9, 2.0), 21.1, .7, .3, .3); pon(X, lee(T / "a.mp4", 887.65, 1.2), 23.1, 1.3, .05, .05)
    S = lambda s: lee(AQUI / f"sfx/{s}.mp3")
    pon(X, S("whoosh"), 3.05, .25); pon(X, S("whoosh"), 6.35, .25); pon(X, S("scratch"), 16.0, .5); pon(X, S("boom")[:int(1.4 * sr)], 16.12, .55, .005, .4)
    e = np.convolve(np.abs(V[::48, 0]), np.ones(150) / 150, "same"); e = np.interp(np.arange(len(V)), np.arange(len(e)) * 48, e); X *= (1 - .5 * np.clip(e / .05, 0, 1))[:, None]
    y = np.tanh((X + V)[:N] * 1.1) * .92; k = int(.06 * sr); y[-k:] *= np.linspace(1, .2, k)[:, None]; sf.write(str(sal), y, sr, subtype="PCM_16")
