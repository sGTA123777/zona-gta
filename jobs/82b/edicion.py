# Chop, versión cine. Tiempo del compás: 0.75 s (80 bpm); todos los cortes caen en él.
from cine import *
import wave
D = 20.25; C1, C2, C3, C4, C5, C6, C7, C8, C9 = 2.25, 3.75, 6.0, 6.75, 9.0, 10.5, 12.0, 14.25, 17.25
SUBS = [(.12, 2.2, "Este perro no sabe que salió GTA 6."), (4.3, 5.95, "Lo atropellaban por tu culpa…"), (7.1, 8.95, "y siempre regresaba contigo."), (9.1, 10.5, "Hasta que un día te fuiste"), (12.4, 14.0, "Él no entendió."), (17.75, 20.1, "Y todavía te está esperando.")]
Q = {}
def preparar(T):
    c, b, v = str(T / "c.mp4"), str(T / "b.mp4"), str(T / "v.mp4"); RC = (0, 578, 1080, 848)
    for n, f, r, a, z in [("cara", c, RC, 1.0, 3.35), ("nombre", c, RC, 44.95, 45.98), ("calle", b, (0, 0, 1080, 1690), 4.3, 6.05), ("vuelve", b, (0, 0, 1080, 1690), 25.7, 26.95), ("nada", c, RC, 47.35, 48.75), ("vice", v, (0, 0, 1080, 1920), 0, 1.85), ("orilla", c, RC, 49.05, 51.25), ("mira", c, (0, 700, 1080, 734), 58.0, 60.7)]:
        F = Fuente(f, r); a0, fr = F.cargar(a, z); Q[n] = (a0, fr, F.fps)
mano = lambda t, k=1.: ((np.sin(t * 2.1) + .6 * np.sin(t * 5.3 + 1)) * 5 * k, (np.sin(t * 1.7 + 2) + .5 * np.sin(t * 4.6)) * 5 * k, (np.sin(t * 1.3) + .4 * np.sin(t * 3.9)) * .28 * k)
def toma(n, ts, K, u, t, vib=1.):
    a, fr, fps = Q[n]; cx, cy, w = claves(K, u); dx, dy, g = mano(t, vib); s = w / W; return encuadre(muestra(a, fr, fps, ts), cx + dx * s, cy + dy * s, w, g)
def perro(img):   # máscara del perro (lo oscuro sobre arena clara): permite poner el texto DETRÁS
    s = cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA); g = s.max(axis=2); m = ((g < 92) | ((s[..., 2] > 120) & (s[..., 0] < 60))).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(m); 
    if n > 1: m = np.where(l == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
    return cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.1), (W, H), interpolation=cv2.INTER_CUBIC).astype(F32) / 255
def rayos(x, t, k):   # luz de atardecer que entra de lado
    d = XX * .8 + YY * .6; r = (.5 + .5 * np.sin(d / 95 + t * .5)) * (.5 + .5 * np.sin(d / 41 - t * .3)); m = np.clip(1 - (XX * .55 + YY) / 1500, 0, 1) * (.55 + .45 * r); return x + m[..., None] * np.array([70, 125, 170], F32) * k * .75
PO = RNG.random((60, 4))
def polvo(x, t, k=1., col=(150, 215, 255)):
    cp = np.zeros((H // 4, W // 4), F32)
    for a, b, v, s in PO: cv2.circle(cp, (int(((a + t * (.01 + v * .03)) % 1) * W / 4), int(((b - t * (.015 + v * .04)) % 1) * H / 4)), 1 + int(s * 3), float(.25 + .6 * v) * (.6 + .4 * np.sin(t * 3 + a * 30)), -1)
    return x + cv2.resize(cv2.GaussianBlur(cp, (0, 0), 1.6), (W, H))[..., None] * np.array(col, F32) * k
def lluvia(x, t, k):
    cp = np.zeros((H // 2, W // 2), F32); R = np.random.default_rng(int(t * 30))
    for a, b, l in R.random((170, 3)): X, Y = int(a * W / 2), int(b * H / 2); cv2.line(cp, (X, Y), (X - 5, Y + 26 + int(l * 34)), .35 + .4 * l, 1)
    return x + cv2.resize(cp, (W, H))[..., None] * 120 * k
NUM = {}
def arena(n, tam=430):
    if n not in NUM:
        cp = capa(str(n), tam, color=(120, 84, 52)); h, w = cp.shape[:2]; m = cp[..., 3] / 255; R = cv2.GaussianBlur(np.random.default_rng(n).normal(0, 1, (h, w)).astype(F32), (0, 0), 1.2); cp[..., 3] = np.clip(cv2.GaussianBlur(m, (0, 0), 2.2) * (1 + R * .55), 0, 1) * 235
        P = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32([[w * .09, h * .16], [w * .91, h * .16], [w, h * .9], [0, h * .9]])); NUM[n] = cv2.warpPerspective(cp, P, (w, h))
    return NUM[n]
def cuadro(t):
    t = min(t, D - .001)
    if t < C1:
        u = t / C1; x = toma("cara", 1.12 + 1.88 * u ** .9, [(0, 540, 428, 474), (1, 585, 330, 430)], u, t); x = brillo(tono(x, "calido"), .5); x = polvo(rayos(x, t, .5), t, .5)
        z = pr(t, 0, .22); x = x * (.55 + .45 * z) + (1 - z) * 90
    elif t < C2:
        u = (t - C1) / (C2 - C1); f = toma("nombre", 45.0 + .66 * u, [(0, 545, 428, 474), (1, 555, 400, 440)], u, t, .7); m = perro(f); x = brillo(tono(f, "calido"), .45); k = pr(t, C1, C1 + .16); z = 1.35 - .35 * sua(k) + .05 * u
        cp = CH.setdefault("n", capa("CHOP", 345, color=(255, 255, 255), sep=-8)); so = CH.setdefault("s", np.dstack([cp[..., :3] * 0, cv2.GaussianBlur(cp[..., 3], (0, 0), 18)])); x = pega(x, so, W / 2 + 10, 560, .55 * k, z, mascara=m); x = pega(x, cp, W / 2, 540, k, z, mascara=m); x = rayos(x, t, .4); x = polvo(x, t, .5)
        x = barrido(x, 130 * (1 - pr(t, C1, C1 + .14)))
    elif t < C3:
        u = (t - C2) / (C3 - C2); ts = 4.32 + 1.66 * (u ** .85); x = toma("calle", ts, [(0, 700, 960, 940), (.35, 690, 930, 800), (.7, 625, 850, 640), (1, 590, 800, 430)], u, t, 1.6); x = brillo(tono(x, "calido", pr(u, .45, 1), "gris"), .35); x = barrido(x, 130 * (1 - pr(t, C2, C2 + .14)))
        if t > C3 - .1: x = x * .3 + 255 * .7
    elif t < C4:
        k = t - C3; p = sum(np.exp(-((k - q) / .07) ** 2) for q in (.2, .42)); x = np.zeros((H, W, 3), F32); r = ((XX - W / 2) / 520) ** 2 + ((YY - H / 2) / 760) ** 2; x += (np.exp(-r) * (70 * p + 7))[..., None] * np.array([.25, .2, 1.], F32)
    elif t < C5:
        u = (t - C4) / (C5 - C4); x = toma("vuelve", 26.0 + .88 * (u ** 1.1), [(0, 545, 960, 560), (.5, 560, 1010, 640), (1, 590, 1090, 700)], u, t, 1.3); x = brillo(tono(x, "calido"), .6); x = rayos(x, t, .9); x = polvo(x, t, .7); k = 1 - pr(t, C4, C4 + .38); x = x * (1 - k) + 255 * k
    elif t < C6:
        u = (t - C5) / (C6 - C5); x = toma("nada", 47.42 + 1.25 * u, [(0, 450, 428, 474), (1, 300, 424, 466)], u, t, 1.5); x = brillo(tono(x, "calido", sua(pr(u, .05, .7)), "frio"), .3); x = barrido(x, 90 * (1 - pr(t, C5, C5 + .12)))
    elif t < C7:
        u = (t - C6) / (C7 - C6); a, fr, fps = Q["vice"]; ts = .03 + (.62 * u / .42 if u < .42 else .74 + 1.0 * (u - .42) / .58); x = toma("vice", ts, [(0, 540, 960, 1040), (.419, 540, 960, 860), (.42, 540, 1000, 900), (1, 540, 1000, 1050)], u, t); x = brillo(tono(x, "neon"), .6)
        cp = CH.setdefault("v", capa("VICE CITY", 176, color=(255, 255, 255), sep=2)); gl = CH.setdefault("vg", np.dstack([np.full(cp.shape[:2], 190, F32), np.full(cp.shape[:2], 70, F32), np.full(cp.shape[:2], 255, F32), np.clip(cv2.GaussianBlur(cp[..., 3], (0, 0), 16) * 2, 0, 255)])); k = pr(t, C6 + .12, C6 + .25); z = 1.18 - .18 * sua(k); x = pega(x, gl, W / 2, 1390, k, z); x = pega(x, cp, W / 2, 1390, k, z)
        x = barrido(x, 160 * (1 - pr(t, C6, C6 + .13))); w = abs(u - .42); x = x + 150 * max(0, 1 - w / .06)
    elif t < C9:
        u = (t - C7) / (C9 - C7); v = (t - C7) * .72; v = 49.08 + (v % 4.2 if v % 4.2 < 2.1 else 4.2 - v % 4.2); f = toma("orilla", v, [(0, 490, 428, 474), (.42, 500, 424, 466), (1, 512, 440, 300)], u, t, .8)
        if t < C8: x = brillo(tono(f, "frio"), .25); k = pr(t, C7, C7 + .3); x = x * k
        else:
            q = pr(t, C8, C9); q2 = q ** .8; ano = 2014 + int(min(12.999, q2 * 13)); fa = (q2 * 6.5) % 1;   # 2 ciclos por segundo: más de 3 destellos por segundo es riesgo de epilepsia
            noche = .5 - .5 * np.cos(fa * 2 * np.pi + np.pi); dia = tono(f, "calido", .55, "frio"); no = tono(f, "gris") * np.array([1.0, .62, .5], F32) * .62; x = dia * noche + no * (1 - noche)
            s = np.clip(1 - np.abs((XX - (fa * 2.2 - .6) * W) + YY * .25) / 520, 0, 1)[..., None]; x = x * (1 - .28 * s * noche)
            x = pega(x, arena(ano), W / 2, 520, .92, 1 + .06 * q, multiplica=True)
            if ano in (2016, 2019, 2022, 2025): x = lluvia(x * .88, t, .75)
            x = brillo(x, .25)
    else:
        u = (t - C9) / (D - C9); x = toma("mira", 58.05 + 2.55 * u, [(0, 530, 367, 412), (1, 522, 225, 300)], u, t, .7); x = brillo(tono(x, "frio", sua(pr(u, .2, .85)), "calido"), .4); x = rayos(x, t, .8 * sua(pr(u, .25, .9))); x = polvo(x, t, .7 * u); k = 1 - pr(t, C9, C9 + .3); x = x * (1 - k) + 240 * k
    return subtitulo(x.astype(F32), t, SUBS)
CH = {}
def sonido(T, sal):
    sr = 48000; N = int(D * sr); L = np.zeros(N + sr * 3); V = np.zeros_like(L); R = np.random.default_rng(2)
    def lee(f, a=0, b=None):
        r = subprocess.run(f'ffmpeg -v error -ss {a} {"-t " + str(b - a) if b else ""} -i "{f}" -f f32le -ac 1 -ar {sr} -', shell=True, capture_output=True).stdout; return np.frombuffer(r, F32).astype(float)
    def pon(B, y, t, v=1., f=.02):
        y = y.copy(); n = min(int(f * sr), len(y) // 2); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); i = int(t * sr); j = min(len(B), i + len(y)); B[i:j] += v * y[:j - i]
    nor = lambda y, r=.12: y * r / (np.sqrt((y[np.abs(y) > .01] ** 2).mean()) + 1e-6)
    for i, a, b, t in [(0, .0, 2.65, .1), (1, .15, 1.2, 2.45), (1, 2.2, 3.85, 4.2), (1, 4.9, 6.5, 7.0), (2, 0, 1.75, 9.05), (2, 1.9, 3.22, 10.6), (3, 0, 1.3, 12.35), (3, 2.8, 4.34, 17.7)]: pon(V, nor(lee(T / f"voz{i}.wav", a, b)), t, 1.25)
    def nota(m, t, v, l=4.):
        f = 440 * 2 ** ((m - 69) / 12); n = np.arange(int(l * sr)) / sr; y = sum(a * np.exp(-n * (.7 + .5 * k) * (f / 260) ** .35) * np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * n) for k, a in ((1, 1), (2, .42), (3, .16), (4, .07))); y *= np.minimum(1, n / .01); pon(L, y, max(0, t + R.normal(0, .006)), v * .1, .005)
    def cuerdas(ms, t, l, v0, v1):
        n = np.arange(int(l * sr)) / sr; y = 0
        for m in ms:
            f = 440 * 2 ** ((m - 69) / 12)
            for d in (-.006, 0, .007): p = f * (1 + d) * n + .004 * np.sin(2 * np.pi * 5 * n); y = y + sum(np.sin(2 * np.pi * p * k + d * 900) / k ** 1.6 for k in range(1, 7))
        pon(L, y * np.linspace(v0, v1, len(n)) * .012, t, 1, .25)
    b = .75; A = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]
    def arp(t, c, k=8, v=.55):
        B, h = A[c]; nota(B, t, .8 * v / .55, 5)
        for i in range(k): nota(h[[0, 1, 2, 3, 2, 1, 2, 1][i % 8]], t + i * b / 2, v)
    arp(0, 0, 6); nota(76, 0, 1); nota(72, 1.5, .8); arp(C1, 1, 4, .6); nota(77, C1, 1.1); arp(C2, 2, 6, .65); nota(76, C2, 1); nota(74, C2 + 1.5, 1)
    arp(C4, 0, 6, .8); nota(81, C4, 1.3); nota(79, C4 + .75, 1); nota(76, C4 + 1.5, 1.1); cuerdas([57, 64, 69], C4, 2.4, .5, 1); arp(C5, 1, 4, .6); nota(72, C5, 1); cuerdas([53, 60, 65], C5, 1.6, .9, .4)
    for i in range(4): n = np.arange(int(.3 * sr)) / sr; pon(L, np.sin(2 * np.pi * (48 + 70 * np.exp(-n * 28)) * n) * np.exp(-n * 11), C6 + i * b / 2, .32)
    cuerdas([60, 64, 67, 72, 76], C6, 1.5, .9, 1.1); nota(84, C6, .9); nota(88, C6 + .375, .8); nota(91, C6 + .75, .9)
    nota(45, C7, 1); nota(76, C7 + .1, 1); nota(72, C7 + 1.5, .9)
    cuerdas([45, 57, 60, 64], C8, 1.5, .4, 1.3); cuerdas([41, 57, 60, 65, 69], C8 + 1.5, 1.6, 1.2, 2.3)
    for i in range(16): nota([69, 72, 76, 81][i % 4] + (0 if i < 8 else [0, 0, 1, 0][i % 4]), C8 + i * b / 4, .45 + .05 * i, 2.5)
    for i in range(13): n = np.arange(int(.12 * sr)) / sr; pon(L, np.sin(2 * np.pi * 1900 * n) * np.exp(-n * 90), C8 + ((i / 13) ** 1.25) * 3, .035 + .004 * i)
    nota(45, C9, 1.2, 5); nota(57, C9, .6); nota(76, C9 + .05, 1.2); nota(74, C9 + 1.5, .9); nota(69, C9 + 2.25, 1.1); cuerdas([57, 60, 64], C9 + .7, 2.6, .25, .8)
    r = L.copy()
    for d, g in ((.029, .28), (.047, .25), (.083, .2), (.131, .17), (.211, .12), (.337, .08)): k = int(d * sr); r[k:] += g * L[:-k]
    L = r; L[int(C3 * sr):int((C4 - .02) * sr)] *= np.linspace(.12, 0, int((C4 - .02) * sr) - int(C3 * sr))
    from scipy.signal import butter, sosfilt
    ru = R.normal(0, 1, len(L)); mar = sosfilt(butter(2, [180, 1500], "band", fs=sr, output="sos"), ru); n = np.arange(len(L)) / sr; mar *= (.45 + .55 * np.sin(2 * np.pi * n / 4.2) ** 2)
    def amb(a, z, v): i, j = int(a * sr), int(z * sr); pon(L, mar[i:j], a, v, .3)
    amb(0, C2, .05); amb(C5, C6, .12); amb(C7, C8 + 1, .13); amb(C9, D, .06)
    pon(L, nor(lee(T / "b.mp4", 4.3, 6.0), .06), C2, .9); pon(L, nor(lee(T / "b.mp4", 25.8, 27.6), .05), C4, .8)
    S = lambda s: lee(AQUI / f"sfx/{s}.mp3"); pon(L, S("impact"), C3 - .06, .85); pon(L, S("boom")[:int(.7 * sr)], C3 - .05, .45, .2); pon(L, S("riser")[-int(1.1 * sr):], C3 - 1.12, .3)
    for q in (.2, .42): n = np.arange(int(.25 * sr)) / sr; pon(L, np.sin(2 * np.pi * (44 + 30 * np.exp(-n * 30)) * n) * np.exp(-n * 13), C3 + q - .03, .55)
    for t in (C1, C2, C6): pon(L, S("whoosh"), t - .12, .35)
    pon(L, S("riser"), C9 - 1.5, .32); pon(L, S("boom")[:int(1.6 * sr)], C9, .35, .5)
    e = np.abs(V); k = int(.12 * sr); e = np.convolve(e[::48], np.ones(k // 48) / (k // 48), "same"); e = np.interp(np.arange(len(V)), np.arange(len(e)) * 48, e); L *= 1 - .42 * np.clip(e / .05, 0, 1)
    y = np.tanh((L * 1.0 + V)[:N] * 1.1) * .9; n = int(.12 * sr); y[-n:] *= np.linspace(1, .2, n); w = wave.open(str(sal), "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
