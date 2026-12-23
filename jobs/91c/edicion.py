# El final que Chop merecía. Compás de 0.75 s (80 bpm): todos los cortes caen en él. Sin narrador: música, sonido y tres líneas.
from cine import *
D = 19.5
SUBS = [(3.05, 4.45, "Un día se fue."), (4.55, 6.7, "Y Chop esperó 13 años."), (16.9, 19.47, "Ya no tiene que esperar.")]
RC = (0, 580, 1080, 842); RA = (0, 0, 1080, 1920); IA = (0, 0, 704, 1280)
# inicio, archivo, recorte, desde, hasta en la fuente, claves de cámara (u, cx, cy, ancho), color. El juego cuenta la historia; con IA solo lo que el juego no tiene (viejo, oye, abrazo)
P = [(0, "r3", IA, .15, 1.75, [(0, 350, 410, 450), (1, 345, 390, 395)], "frio"),
     (1.5, "c", RC, 54.75, 55.5, [(0, 505, 421, 470), (1, 500, 400, 455)], "calido"),
     (2.25, "c", RC, 44.32, 44.7, [(0, 560, 421, 470), (1, 590, 410, 440)], "calido"),
     (3, "a", RA, 33.6, 35.7, [(0, 540, 1000, 1000), (1, 540, 900, 760)], "calido"),
     (4.5, "r1", IA, .2, 2.6, [(0, 330, 760, 560), (1, 330, 700, 690)], "frio"),
     (6.75, "c", RC, 50.2, 51.0, [(0, 480, 421, 430), (1, 480, 430, 360)], "frio"),
     (7.5, "r4", IA, .02, .3, [(0, 300, 800, 620), (1, 300, 820, 560)], "noche"),
     (9, "r4", IA, .35, 1.9, [(0, 330, 700, 660), (1, 345, 480, 500)], "sube"),
     (10.5, "c", RC, 39.4, 39.98, [(0, 500, 421, 470), (1, 500, 440, 400)], "calido"),
     (11.25, "c", RC, 0, .62, [(0, 500, 421, 470), (1, 500, 400, 400)], "calido"),
     (12, "c", RC, 44.9, 45.45, [(0, 600, 421, 440), (1, 600, 400, 350)], "calido"),
     (12.75, "r5", IA, .1, 1.65, [(0, 340, 760, 700), (1, 330, 740, 560)], "calido"),
     (14.25, "c", RC, .05, .62, [(0, 500, 330, 300), (1, 500, 310, 230)], "calido"),
     (15, "r6", IA, .9, 2.5, [(0, 285, 500, 330), (1, 280, 490, 280)], "calido"),
     (16.5, "c", RC, 56.25, 57.85, [(0, 545, 400, 400), (1, 560, 421, 470)], "calido"),
     (18, "c", RC, 51.5, 53.2, [(0, 560, 421, 440), (1, 580, 421, 470)], "calido")]
FALTA = {}
Q = {}
def preparar(T):
    for i, (t, f, r, a, z, K, c) in enumerate(P):
        g = T / f"{f}.mp4"; g = g if g.exists() else T / f"{FALTA[f]}.mp4"; F = Fuente(str(g), r); a0, fr = F.cargar(a, z); Q[i] = (a0, fr, F.fps)
TIT = letrero('el final que Chop merecía')
mano = lambda t, k=1.: ((np.sin(t * 2.1) + .6 * np.sin(t * 5.3 + 1)) * 5 * k, (np.sin(t * 1.7 + 2) + .5 * np.sin(t * 4.6)) * 5 * k, (np.sin(t * 1.3) + .4 * np.sin(t * 3.9)) * .28 * k)
def rayos(x, t, k):
    d = XX * .8 + YY * .6; r = (.5 + .5 * np.sin(d / 95 + t * .5)) * (.5 + .5 * np.sin(d / 41 - t * .3)); m = np.clip(1 - (XX * .55 + YY) / 1500, 0, 1) * (.55 + .45 * r); return x + m[..., None] * np.array([70, 125, 170], F32) * k * .75
PO = RNG.random((60, 4))
def polvo(x, t, k=1., col=(150, 215, 255)):
    cp = np.zeros((H // 4, W // 4), F32)
    for a, b, v, s in PO: cv2.circle(cp, (int(((a + t * (.01 + v * .03)) % 1) * W / 4), int(((b - t * (.015 + v * .04)) % 1) * H / 4)), 1 + int(s * 3), float(.25 + .6 * v) * (.6 + .4 * np.sin(t * 3 + a * 30)), -1)
    return x + cv2.resize(cv2.GaussianBlur(cp, (0, 0), 1.6), (W, H))[..., None] * np.array(col, F32) * k
def sombras(x, g): return 255 * np.power(np.clip(x, 0, 255) / 255, g)
def cuadro(t):
    t = min(t, D - .001); i = max(j for j, p in enumerate(P) if t >= p[0]); t0, f, r, a, z, K, c = P[i]; t1 = P[i + 1][0] if i + 1 < len(P) else D; u = (t - t0) / (t1 - t0)
    a0, fr, fps = Q[i]; cx, cy, w = claves(K, u); dx, dy, g = mano(t, 1.4 if t0 in (12.75,) else .8); s = w / W; x = encuadre(muestra(a0, fr, fps, a + (z - a) * u), cx + dx * s, cy + dy * s, w, g)
    if c == "frio": x = brillo(tono(x, "frio", .72, "neutro") if 0 else tono(x, "neutro", .62, "frio"), .3) * 1.06
    elif c == "noche": x = brillo(tono(x, "neutro", .75, "frio"), .25) * 1.75; x = sombras(x, .72)
    elif c == "sube": x = sombras(x, mix(.62, 1, pr(u, .1, .6))); x = brillo(tono(x, "frio", sua(pr(u, .1, .7)), "calido"), .45); x = rayos(x, t, .9 * u); x = polvo(x, t, .6 * u)
    else: x = brillo(tono(x, "calido"), .45); x = rayos(x, t, .45 if t < 10.5 else .7); x = polvo(x, t, .35 if t < 10.5 else .7)
    if t0 in (1.5, 3, 11.25, 14.25): x = barrido(x, 120 * (1 - pr(t, t0, t0 + .13)))
    if t0 == 10.5: k = 1 - pr(t, 10.5, 10.9); x = x * (1 - k * .8) + 250 * k * .8   # entra la luz con la música
    if t0 == 18: k = 1 - pr(t, 18, 18.3); x = x * (1 - k * .7) + 245 * k * .7
    x = pega(x.astype(F32), TIT, W / 2, 235, 1 - pr(t, 5.6, 6))   # la premisa desde el cuadro 0; el clímax queda limpio
    return subtitulo(x, t, SUBS)
def sonido(T, sal):
    import soundfile as sf
    from scipy.signal import butter, sosfilt
    sr = 48000; N = int(D * sr); R = np.random.default_rng(3); X = np.zeros((N + sr * 3, 2)); n_ = lambda l: np.arange(int(l * sr)) / sr
    def lee(f): return np.frombuffer(subprocess.run(f'ffmpeg -v error -i "{f}" -f f32le -ac 2 -ar {sr} -', shell=True, capture_output=True).stdout, F32).reshape(-1, 2).astype(float)
    def pon(y, t, v=1., f=.02, pan=0.):
        y = np.atleast_2d(y.T).T; y = np.repeat(y, 2, 1) if y.shape[1] == 1 else y.copy(); k = min(int(f * sr), len(y) // 2); y[:k] *= np.linspace(0, 1, k)[:, None]; y[-k:] *= np.linspace(1, 0, k)[:, None]
        pan = np.asarray(pan) * np.ones(len(y)); y = y * np.stack([1 - np.clip(pan, 0, 1), 1 + np.clip(pan, -1, 0)], 1); i = int(max(0, t) * sr); X[i:i + len(y)] += v * y[:len(X) - i]
    banda = lambda l, a, b: sosfilt(butter(2, [a, b], "band", fs=sr, output="sos"), R.normal(0, 1, int(l * sr)))
    m = lee(T / "musica.wav")[:N]; q = np.arange(len(m)) / sr   # sube lo callado: en el celular el piano solo no se oye
    m *= (10 ** (np.interp(q, [0, 6, 7, 8.9, 10.3, 10.5, 16.1, 17.1, 18, 19.5], [11, 10, 10, 11, 2, 1, 1, 7, 12, 16]) / 20))[:, None]; X[:len(m)] += m
    mar = banda(D, 160, 1300) * (.4 + .6 * np.sin(2 * np.pi * n_(D) / 4.4) ** 2); mar *= np.interp(n_(D), [0, 1.45, 1.55, 4.45, 4.6, 7.4, 7.6, 10.3, 10.5, 19.5], [.9, .9, .12, .12, 1, 1, 1.5, 1.2, .45, .5]); pon(mar, 0, .05)
    l = 2.5; e = np.exp(-((n_(l) - 1.1) / .5) ** 2); mot = (np.sin(2 * np.pi * np.cumsum(np.interp(n_(l), [0, 1.1, 1.5, l], [92, 88, 74, 70])) / sr) + .5 * np.sin(2 * np.pi * np.cumsum(np.interp(n_(l), [0, 1.1, 1.5, l], [184, 176, 148, 140])) / sr)) * .5 + banda(l, 250, 2200) * .8; pon(mot * e, 9.6, .3, .1, np.linspace(-.3, .3, len(e)))   # llega su carro
    l = .95; f = np.interp(n_(l), [0, .1, .34, .42, .5, .7, l], [1250, 1900, 2050, 2050, 1500, 2450, 1700]); v = np.interp(n_(l), [0, .05, .33, .38, .44, .5, .85, l], [0, 1, .9, 0, 0, 1, .8, 0]); ch = (np.sin(2 * np.pi * np.cumsum(f * (1 + .006 * np.sin(2 * np.pi * 27 * n_(l)))) / sr) + .05 * banda(l, 1500, 4000)) * v   # el chiflido
    pon(ch, 8.3, .16, .005, .3); [pon(ch, 8.3 + d, .16 * g, .005, -.3) for d, g in ((.13, .3), (.27, .2), (.44, .12))]
    for k in range(5): pon(banda(.22, 500, 5000) * np.exp(-n_(.22) * 16), 12.8 + k * .3, .22, .005, (-1) ** k * .3)   # patas en el agua
    S = lambda s: lee(AQUI / f"sfx/{s}.mp3"); pon(S("whoosh"), 1.38, .3); pon(S("riser")[-int(1.4 * sr):], 9.1, .3); pon(S("boom")[:int(1.6 * sr)], 10.48, .5, .3); pon(S("boom")[:int(1.6 * sr)], 14.98, .45, .3)
    for a in (15.5, 16.25): [pon(np.sin(2 * np.pi * (46 + 26 * np.exp(-n_(.25) * 30)) * n_(.25)) * np.exp(-n_(.25) * 13), a + d, .3) for d in (0, .2)]   # corazón
    y = np.tanh(X[:N] * 1.15) * .92; k = int(.12 * sr); y[-k:] *= np.linspace(1, .15, k)[:, None]; sf.write(str(sal), y, sr, subtype="PCM_16")
