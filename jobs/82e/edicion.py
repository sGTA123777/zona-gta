# "Si Chop fuera real": del juego a la vida real. Tomas propias con Wan 2.2 en Kaggle. 80 bpm.
from cine import *
D = 21.75; B1, B2, B3, B4, B5, B6, B7 = 1.5, 3.75, 6.0, 8.25, 11.25, 14.25, 17.25
SUBS = [(.1, 1.45, "Si Chop fuera real…"), (1.6, 3.5, "así te habría esperado."), (3.95, 5.6, "El primer día."), (6.15, 7.9, "La primera tormenta."), (8.4, 11.0, "Y todos los años que no volviste."), (11.4, 12.7, "Hasta que una tarde…"), (12.85, 14.1, "escuchó tu voz."), (17.6, 19.6, "Nunca te reclamó nada."), (19.9, 21.7, "Solo te estaba esperando.")]
Q = {}; PO = RNG.random((70, 4))
def preparar(T):
    F = Fuente(str(T / "c.mp4"), (0, 578, 1080, 848)); a, fr = F.cargar(1.9, 3.1); Q["g"] = (a, fr, F.fps)
    for n in ("r1", "r2", "r3", "r4", "r5", "r6"):
        f = T / f"{n}.mp4"
        if n != "r5":   # cuadros intermedios para poder bajar la velocidad sin fantasmas
            if not (T / f"{n}s.mp4").exists(): sh(f'ffmpeg -v error -y -i {f} -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1" -c:v libx264 -crf 14 -preset veryfast {T}/{n}s.mp4')
            f = T / f"{n}s.mp4"
        F = Fuente(str(f), (0, 0, 704, 1280)); a, fr = F.cargar(0, 3.05); Q[n] = (a, fr, F.fps)
def toma(n, ts, K, u, t, vib=1.):
    cx, cy, w = claves(K, u); s = w / W; dx, dy, g = (np.sin(t * 2.1) + .6 * np.sin(t * 5.3)) * 5 * vib, (np.sin(t * 1.7 + 2) + .5 * np.sin(t * 4.6)) * 5 * vib, np.sin(t * 1.3) * .3 * vib
    a, fr, fps = Q[n]; im = fr[int(cl((ts - a) * fps, 0, len(fr) - 1))] if n == "r5" else muestra(a, fr, fps, ts); return encuadre(im, cx + dx * s, cy + dy * s, w, g)
def polvo(x, t, k, col=(150, 215, 255)):
    cp = np.zeros((H // 4, W // 4), F32)
    for a, b, v, s in PO: cv2.circle(cp, (int(((a + t * (.01 + v * .03)) % 1) * W / 4), int(((b - t * (.015 + v * .04)) % 1) * H / 4)), 1 + int(s * 3), float(.25 + .6 * v) * (.6 + .4 * np.sin(t * 3 + a * 30)), -1)
    return x + cv2.resize(cv2.GaussianBlur(cp, (0, 0), 1.6), (W, H))[..., None] * np.array(col, F32) * k
def lluvia(x, t, k):
    R = np.random.default_rng(int(t * 30))
    for n, l0, a in ((260, 22, .3), (90, 60, .55)):
        cp = np.zeros((H // 2, W // 2), F32)
        for p, q, l in R.random((n, 3)): X, Y = int(p * W / 2 * 1.1), int(q * H / 2 * 1.1) - 30; L = l0 + int(l * l0); cv2.line(cp, (X, Y), (X - L // 7, Y + L), a * (.5 + .5 * l), 1 if l0 < 40 else 2, cv2.LINE_AA)
        x = x + cv2.resize(cv2.GaussianBlur(cp, (0, 0), .7), (W, H))[..., None] * np.array([235, 225, 215], F32) * k
    return x
NUM = {}
def cielo(n):   # año grande en el cielo, detrás del perro
    if n not in NUM: cp = capa(str(n), 400, color=(255, 255, 255)); NUM[n] = cp; cp[..., 3] *= .82
    return NUM[n]
def oscuro(img): g = cv2.GaussianBlur(img.max(axis=2), (0, 0), 3).astype(F32); return np.clip((95 - g) / 40, 0, 1)
def limpia(x):   # mancha naranja en la manga del abrazo: se lleva al gris de la sudadera
    f = x.astype(F32); m = np.clip((f[..., 2] - f[..., 0] - 38) / 40, 0, 1); z = np.zeros_like(m); z[780:930, 130:420] = 1; z[840:1040, 330:515] = 1; z = cv2.GaussianBlur(z, (0, 0), 12); m = cv2.GaussianBlur(m, (0, 0), 7) * z; m = np.clip(m * 2.2, 0, 1)[..., None]; g = cv2.GaussianBlur(f, (0, 0), 9).mean(axis=2, keepdims=True); return (f * (1 - m) + np.minimum(g * .55, 34) * np.array([.93, .97, 1.05], F32) * m).astype(np.uint8)
def cuadro(t):
    t = min(t, D - .001)
    if t < B1:
        u = t / B1; x = brillo(tono(toma("g", 1.95 + .95 * u, [(0, 545, 424, 474), (1, 580, 330, 400)], u, t), "calido"), .45); g = pr(t, B1 - .3, B1)
        if g > 0:   # el juego se rompe
            R = np.random.default_rng(int(t * 30)); q = 1 + int(26 * g); x = cv2.resize(cv2.resize(x, (W // q, H // q), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)
            for _ in range(int(14 * g)): y, h, d = R.integers(0, H - 90), R.integers(12, 90), R.integers(-160, 160); x[y:y + h] = np.roll(x[y:y + h], d, 1)
            x[..., 2] = np.roll(x[..., 2], int(24 * g), 1); x[..., 0] = np.roll(x[..., 0], -int(24 * g), 1)
        x = x * (.6 + .4 * pr(t, 0, .15))
    elif t < B2:
        u = (t - B1) / (B2 - B1); x = tono(toma("r3", .1 + 1.9 * u, [(0, 340, 500, 560), (1, 345, 430, 440)], u, t, .7), "neutro", .35, "frio"); x = brillo(x, .3); k = 1 - pr(t, B1, B1 + .28); x = x * (1 - k) + 255 * k
    elif t < B3: u = (t - B2) / (B3 - B2); x = polvo(brillo(tono(toma("r1", .7 + 1.5 * u, [(0, 330, 640, 700), (1, 330, 690, 590)], u, t), "calido"), .5), t, .5); x = barrido(x.astype(F32), 110 * (1 - pr(t, B2, B2 + .13)))
    elif t < B4:
        u = (t - B3) / (B4 - B3); f = toma("r2", .3 + 2.5 * u, [(0, 350, 690, 680), (1, 350, 640, 560)], u, t, 1.3); x = tono(f, "gris") * np.array([1.06, .92, .82], F32) * .78; r = max(np.exp(-((t - 6.75) / .07) ** 2), .8 * np.exp(-((t - 7.0) / .12) ** 2)); x = x * (1 + 1.1 * r) + 26 * r; x = lluvia(x, t, .75); x = brillo(x, .3); x = barrido(x.astype(F32), 110 * (1 - pr(t, B3, B3 + .13)))
    elif t < B5:
        u = (t - B4) / (B5 - B4); f = toma("r1", 1.1 + 1.7 * u, [(0, 330, 700, 590), (1, 325, 720, 430)], u, t, .5); m = oscuro(f); q = u ** .85; ano = 2014 + int(min(12.999, q * 13)); fa = (q * 5.5) % 1; d = .5 - .5 * np.cos(fa * 2 * np.pi); x = tono(f, "calido", .45, "frio") * d + tono(f, "gris") * np.array([1.05, .72, .6], F32) * .6 * (1 - d); x = pega(x.astype(F32), cielo(ano), W / 2, 420, .9, 1 + .08 * u, mascara=m)
        if ano in (2016, 2019, 2023): x = lluvia(x, t, .5)
        x = brillo(x, .3); x = barrido(x.astype(F32), 110 * (1 - pr(t, B4, B4 + .13)))
    elif t < B6:
        u = t - B5; ts = .05 + .52 * u / 1.55 if u < 1.55 else .57 + 2.2 * ((u - 1.55) / 1.45) ** .8; k = sua(pr(u, 1.5, 2.4)); x = toma("r4", ts, [(0, 330, 700, 690), (.5, 330, 690, 610), (1, 350, 560, 560)], u / 3, t, .8); x = (255 * (x / 255.) ** (.62 + .16 * k)).astype(np.uint8); x = brillo(tono(x, "frio", k, "calido") * (1.12 - .1 * k), .3 + .3 * k); x = polvo(x, t, .8 * k)
    elif t < B7:
        u = (t - B6) / (B7 - B6); x = toma("r5", .02 + 2.95 * u, [(0, 400, 690, 640), (.5, 370, 660, 600), (1, 380, 640, 640)], u, t, 2.2); x = polvo(brillo(tono(x, "calido"), .6), t, .8); k = 1 - pr(t, B6, B6 + .2); x = x * (1 - k) + 250 * k
    else:
        u = (t - B7) / (D - B7); a, fr, fps = Q["r6"]; p = cl((.12 + 2.8 * u) * fps, 0, len(fr) - 1); im = limpia(fr[int(p)]); cx, cy, w = claves([(0, 360, 585, 640), (1, 380, 470, 500)], u); x = encuadre(im, cx + np.sin(t * 1.6) * 3, cy + np.sin(t * 1.2) * 3, w, np.sin(t) * .3); x = polvo(brillo(tono(x, "calido"), .55), t, 1.); k = 1 - pr(t, B7, B7 + .3); x = x * (1 - k) + 250 * k; x = x * (1 - .9 * sua(pr(t, D - .35, D)))
    return subtitulo(x.astype(F32), t, SUBS)
def sonido(T, sal):
    m = Mezcla(D); v = T / "voz0.wav"; b = .75
    for a, z, t in [(0, 1.42, .1), (2.03, 3.8, 1.6), (4.83, 6.03, 3.95), (7.0, 8.37, 6.15), (9.34, 11.9, 8.4), (13.2, 14.58, 11.35), (15.25, 16.3, 12.85), (18.44, 20.75, 17.55), (22.4, 23.74, 19.95)]: m.voz(v, a, z, t)
    A = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]
    def arp(t, c, k, f): m.nota(A[c][0], t, 1.4 * f, 5); [m.nota(A[c][1][[0, 1, 2, 3, 2, 1, 2, 1][i % 8]], t + i * b / 2, f) for i in range(k)]
    arp(0, 0, 4, .5); m.nota(76, 0, .9); arp(B1, 1, 6, .55); m.nota(77, B1, 1); m.nota(76, B1 + 1.5, .8); arp(B2, 2, 6, .55); m.nota(79, B2, .9); m.nota(76, B2 + 1.5, .8); arp(B3, 3, 6, .55); m.nota(74, B3, .9); m.nota(71, B3 + 1.5, .8); arp(B4, 0, 8, .55); m.nota(72, B4, .9); m.nota(69, B4 + 1.5, .8); m.cuerdas([45, 57, 60, 64], B4 + .7, 2.2, .3, 1.1)
    m.nota(41, B5, .7, 5); m.nota(69, B5 + .1, .7); m.cuerdas([53, 60, 65, 69], 12.75, 1.6, .3, 2.0)
    for t0, c in ((B6, 2), (B6 + 1.5, 3)): arp(t0, c, 4, .9); m.cuerdas([A[c][0]] + [n + 12 for n in A[c][1][1:]], t0, 1.7, 1.7, 2.0)
    for i, n in enumerate([84, 83, 79, 76, 79, 81, 83, 86]): m.nota(n, B6 + i * b / 2, 1.0)
    for i in range(4): m.tono(50, B6 + i * b, .35, .28, 9)
    arp(B7, 1, 4, .7); m.nota(81, B7, 1.1); m.cuerdas([53, 60, 65, 69], B7, 1.8, 1.4, .7); arp(B7 + 1.5, 2, 4, .55); m.nota(79, B7 + 1.5, .9); m.nota(48, B7 + 3, .9, 4); m.nota(76, B7 + 3, .9); m.nota(72, B7 + 3.75, .8); m.cuerdas([48, 55, 60, 64], B7 + 2.6, 1.8, .6, .8)
    m.ruido(200, 1400, B1, B3 + .1, .035, .4); m.ruido(700, 9000, B3 - .05, B4 + .1, .06, .12); m.ruido(35, 140, 6.8, 8.6, .22, .5); m.ruido(200, 1300, B4, D, .03, .5)
    for i in range(9): t = B6 + .1 + i * .32; m.ruido(500, 6000, t, t + .16, .07, .03)
    for i in range(5): m.ruido(2000, 9000, B1 - .3 + i * .06, B1 - .27 + i * .06, .2, .004)
    m.sfx("glitch", B1 - .32, .4, 0, .35); m.sfx("impact", B1 - .02, .45); m.sfx("whoosh", B2 - .12, .3); m.sfx("whoosh", B3 - .12, .3); m.sfx("riser", B6 - 1.5, .35); m.sfx("boom", B6, .4, 0, 1.6, .5); m.guarda(sal)
