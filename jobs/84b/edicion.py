# "Si la vida real fuera GTA": comedia rápida, 120 bpm (0.5 s por golpe). Marcador propio encima de tomas propias.
from cine import *
D = 17.0
# (inicio, fin, toma, seg0, seg1, encuadre 0, encuadre 1, texto)
PL = [(0, 2.5, "g5", .35, 2.95, (400, 640, 700), (400, 650, 600), "¿me lo prestas?"), (2.5, 3.5, "g2", 0, .85, (330, 640, 690), (360, 560, 560), "¡corre!"), (3.5, 6.0, "g3", .25, 3.0, (352, 640, 700), (400, 620, 610), "pintas el carro…"),
      (6.0, 8.0, "g2", .9, 3.0, (400, 560, 640), (420, 420, 420), "…y se les olvida"), (8.0, 10.0, "g6", .1, 2.4, (352, 640, 690), (300, 680, 560), "chocas y sale dinero"), (10.0, 12.0, "g8", .55, 2.75, (352, 640, 700), (380, 620, 600), "a nadie le importa"),
      (12.0, 14.0, "g4", .55, 3.0, (330, 760, 680), (380, 560, 620), "caída del piso 20"), (14.0, 17.0, "g1", .25, 2.6, (330, 600, 690), (350, 560, 620), "un hot dog y como nuevo")]
Q, IC = {}, {}
def preparar(T):
    for n in {p[2] for p in PL}: F = Fuente(str(T / f"{n}.mp4"), (0, 0, 704, 1280)); a, fr = F.cargar(0, 3.05); Q[n] = (a, fr, F.fps)
def estrella(lleno):
    if lleno not in IC:
        s = 88; I = Image.new("RGBA", (s * 4, s * 4)); d = ImageDraw.Draw(I); pt = [(2 * s + np.sin(i * np.pi / 5) * (1.75 if i % 2 == 0 else .78) * s, 2.08 * s - np.cos(i * np.pi / 5) * (1.75 if i % 2 == 0 else .78) * s) for i in range(10)]; d.polygon(pt, fill=(255, 255, 255, 255) if lleno else (20, 20, 26, 120)); d.line(pt + pt[:2], fill=(20, 20, 26, 255 if lleno else 170), width=26, joint="curve"); IC[lleno] = np.array(I.resize((s, s), Image.LANCZOS))[..., [2, 1, 0, 3]].astype(F32)
    return IC[lleno]
def letra(s, tam, col, f="Anton-Regular.ttf"):
    k = (s, tam, col)
    if k not in IC: fo = fuente(tam, f); w = int(fo.getlength(s)) + 60; I = Image.new("RGBA", (w, int(tam * 1.7))); ImageDraw.Draw(I).text((30, 10), s, font=fo, fill=col, stroke_width=max(4, tam // 12), stroke_fill=(18, 18, 24)); IC[k] = np.array(I)[..., [2, 1, 0, 3]].astype(F32)
    return IC[k]
def estado(t):   # estrellas, vida (0-1), dinero
    e = 0 if t < 1.1 else 1 if t < 1.7 else 2 if t < 2.5 else 3 if t < 5.05 else 0; v = .8
    if t >= 12: v = .04 if t < 12.15 or t < 15.5 else mix(.04, 1, sua(pr(t, 15.5, 16.2)))
    elif t < .0: v = 1
    d = 350 if t < 8.35 else int(350 + 9650 * sua(pr(t, 8.35, 9.5))); return e, v, d
def marcador(x, t):
    e, v, d = estado(t); par = t > 4.2 and t < 5.05 and int(t * 8) % 2; X0 = 1000
    for i in range(5): on = i < e and not par; z = 1 + .55 * max(0, 1 - abs(t - (1.1, 1.7, 2.5)[i]) / .22) if i < 3 and i < e and t >= (1.1, 1.7, 2.5)[i] else 1; x = pega(x, estrella(on), X0 - i * 82, 262, 1. if on else .75, z)
    c = letra("$" + f"{d:,}", 74, (96, 214, 110, 255)); z = 1 + (.12 * np.sin(t * 40) if 8.35 < t < 9.5 else 0); x = pega(x, c, X0 + 40 - c.shape[1] / 2 + 8, 374, 1, z)
    a, b = 640, 1040; y = 424; x[y:y + 34, a:b] = (24, 18, 18); w = int((b - a - 12) * v); low = v < .25; col = np.array((60, 60, 235) if low else (96, 214, 110), F32) * (1 if not low or int(t * 6) % 2 else .55); x[y + 6:y + 28, a + 6:a + 6 + max(2, w)] = col; return x
def cuadro(t):
    t = min(t, D - .001); p = next(q for q in PL if q[0] <= t < q[1]); a, b, n, s0, s1, k0, k1, txt = p; u = (t - a) / (b - a)
    uu = u ** 1.25 if n == "g4" else u; s, fr, fps = Q[n]; im = fr[int(cl((s0 + (s1 - s0) * uu) * fps, 0, len(fr) - 1))]; cx, cy, w = [mix(i, j, sua(u)) for i, j in zip(k0, k1)]; h = 0
    for ti, f in ((0, 6), (2.5, 9), (8.3, 10), (12.05, 26), (15.5, 8)):
        q = t - ti
        if 0 <= q < .35: h += f * (1 - q / .35)
    x = encuadre(im, cx + np.sin(t * 70) * h + np.sin(t * 2.3) * 3, cy + np.cos(t * 83) * h + np.sin(t * 1.9) * 3, w - 40 * max(0, 1 - (t - a) / .18), np.sin(t * 55) * h * .06)
    x = tono(x, "neutro") * 1.03
    if n == "g4": k = 1 - pr(u, .35, .55); g = x.mean(axis=2, keepdims=True); x = x * (1 - .7 * k) + g * np.array([.92, .92, 1.0], F32) * .7 * k
    if n == "g3" and t > 5.05: x += 150 * max(0, 1 - (t - 5.05) / .18)
    if n == "g1" and 15.5 < t < 16.3: r = 1 - abs(t - 15.85) / .45; x = x + np.array([40, 95, 35], F32) * max(0, r) * np.clip(((XX - 540) / 540) ** 2 + ((YY - 960) / 960) ** 2, 0, 1)[..., None]
    x = brillo(x, .18); k = pr(t, a, a + .1)
    if a > 0: x = barrido(x.astype(F32), 170 * (1 - k))
    x = marcador(x.astype(F32), t)
    if n == "g2" and t >= 6.4: q = letra("?", 300, (255, 255, 255, 255)); z = min(1.15, .3 + (t - 6.4) * 5) if t < 6.57 else 1.; x = pega(x, q, 890, 600, 1, z * (1 + .04 * np.sin(t * 9)))
    if 8.35 < t < 10: q = letra("+$9,650", 170, (96, 214, 110, 255)); x = pega(x, q, W / 2, 800 - 170 * pr(t, 8.35, 9.9), 1 - pr(t, 9.5, 9.95), .6 + .4 * sua(pr(t, 8.35, 8.5)))
    if 15.5 < t: q = letra("+100 VIDA", 150, (96, 214, 110, 255)); x = pega(x, q, W / 2, 1260 - 60 * pr(t, 15.5, 17), 1, .6 + .4 * sua(pr(t, 15.5, 15.66)))
    if t < 2.5: z = 1.12 - .12 * sua(pr(t, 0, .16)); x = pega(x, letra("SI LA VIDA REAL", 128, (255, 255, 255, 255)), W / 2, 610, 1, z); x = pega(x, letra("FUERA GTA", 190, (255, 210, 62, 255)), W / 2, 775, 1, z)
    q = letra(txt, 92, (255, 255, 255, 255), "Poppins-Bold.ttf"); k = pr(t, a + (.75 if a == 0 else .12), a + (.9 if a == 0 else .24)); z = min(1., 960 / q.shape[1]); return pega(x, q, W / 2, 1420, k, z * (1.25 - .25 * sua(k))) / VIN ** .65
def sonido(T, sal):
    m = Mezcla(D); sr = m.sr; R = np.random.default_rng(7)
    def bombo(t, v=.5): n = np.arange(int(.28 * sr)) / sr; m.pon(m.X, np.sin(2 * np.pi * (47 * n + 5.2 * (1 - np.exp(-n * 32)))) * np.exp(-n * 13), t, v, .002)
    def palma(t, v=.13): [m.ruido(900, 5200, t + d, t + d + (.02 if d < .02 else .13), v, .006) for d in (0, .012, .024)]
    def bajo(n, t, l, v=.17): f = 440 * 2 ** ((n - 69) / 12); q = np.arange(int(l * sr)) / sr; y = sum(np.sin(2 * np.pi * f * k * q) / k for k in (1, 2, 3)) * np.exp(-q * 2.2); m.pon(m.X, np.tanh(y * 1.6), t, v, .008)
    def silbido(n, t, l, v=.05): f = 440 * 2 ** ((n - 69) / 12); q = np.arange(int(l * sr)) / sr; y = np.sin(2 * np.pi * f * q + 2.2 * np.sin(2 * np.pi * 5.6 * q) * np.minimum(1, q * 5)); m.pon(m.X, y + .25 * np.sin(4 * np.pi * f * q), t, v, .03)
    def golpeteo(ns, t, l=.16, v=.045):
        for n in ns: f = 440 * 2 ** ((n - 69) / 12); q = np.arange(int(l * sr)) / sr; m.pon(m.X, sum(np.sin(2 * np.pi * f * k * q) / k for k in range(1, 6)) * np.exp(-q * 14), t, v, .003)
    B = [45, 45, 43, 41]; C = [(57, 60, 64), (57, 60, 64), (55, 59, 62), (53, 57, 60)]; M = [(76, 0, .7), (74, .75, .2), (72, 1, .45), (69, 1.5, .4), (76, 2, .7), (79, 2.75, .2), (76, 3, .8), (74, 4, .7), (71, 4.75, .2), (67, 5, .8), (72, 6, .5), (69, 6.5, .5), (69, 7, .8)]
    for i in range(34):
        t = i * .5; calla = 12.0 <= t < 14.0
        if not calla:
            if i % 4 in (0, 3) or i % 8 == 5: bombo(t)
            if i % 2: palma(t)
            c = int(t // 2) % 4; bajo(B[c], t, .3); bajo(B[c] + (12 if i % 2 else 0), t + .25, .16, .11); golpeteo(C[c], t + .25)
        for d in (0, .25): m.ruido(6500, 12000, t + d, t + d + .035, .035 if not calla else .015, .004)
    for r in (0, 8, 14):
        for n, t, l in M:
            if r + t < D and not (12 <= r + t < 14): silbido(n, r + t, l)
    for t in (1.1, 1.7, 2.5): m.sfx("pop", t - .02, .8); m.tono(1320, t, .14, .12, 16)
    q = np.arange(int(2.5 * sr)) / sr; f = 760 + 260 * np.sign(np.sin(2 * np.pi * 1.5 * q)); m.pon(m.X, np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, q * 3), 2.5, .055, .2)
    m.ruido(1500, 8000, 3.95, 5.0, .12, .2); m.sfx("ding", 5.05, .55); m.sfx("scratch", 6.05, .4, 0, .7); m.sfx("pop", 6.4, .7); m.sfx("impact", 8.28, .45); m.sfx("cash", 8.4, .75); m.ruido(300, 1600, 10, 12, .16, .2); m.ruido(3000, 8000, 10, 12, .03, .2)
    m.sfx("impact", 12.0, .95); m.sfx("boom", 12.02, .5, 0, 1.2, .3); [m.tono(880, 12.5 + i * .5, .1, .07, 20) for i in range(3)]; [m.ruido(700, 3500, 14.75 + i * .22, 14.82 + i * .22, .16, .015) for i in range(3)]; m.sfx("tada", 15.5, .5); m.tono(880, 15.5, .5, .1, 6); m.tono(1320, 15.62, .6, .1, 5)
    for p in PL[1:]: m.sfx("whoosh", p[0] - .1, .35)
    m.guarda(sal)
