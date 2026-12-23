# "CJ te vio crecer": una tele vieja en un cuarto oscuro. 80 bpm, cortes en múltiplos de 0.75 s. Tele, ciber y libreta: dibujos propios.
from cine import *
D = 21.75; B1, B2, B3, B4, B5, B6, B7, B8, B9 = 2.25, 5.25, 8.25, 11.25, 13.5, 14.25, 16.5, 18.75, 19.5
SUBS = [(.25, 1.95, "CJ te vio crecer."), (2.4, 5.1, "Lo conociste en el ciber, a diez pesos la hora."), (5.4, 7.9, "Con los códigos apuntados en una libreta."), (8.35, 10.0, "Nunca pasaste la misión del tren…"), (10.15, 11.2, "y te valía."), (11.4, 13.4, "Hasta que un día apagaste la consola…"), (14.4, 16.3, "y no supiste que era la última vez."), (18.85, 19.6, "Tú creciste."), (20.1, 21.7, "Él sigue en Grove Street.")]
Q, P = {}, {}; SX, SY, SW, SH = 340, 1200, 1480, 1110; PW, PH = 2160, 3840
def preparar(T):
    cs = (320, 178, 1920, 1124)
    for n, f, r, a, z in [("cj", "sb", cs, 22.75, 23.75), ("smoke", "sb", (320, 178, 1920, 1040), 40, 43.2), ("techo", "sb", (700, 130, 1150, 1000), 143, 146), ("lado", "sb", (700, 130, 1150, 1000), 117.6, 120), ("calle", "ah", (0, 0, 1280, 614), 1, 4.2), ("sol", "ah", (0, 0, 1280, 720), 11.7, 15.7), ("ch", "ch", (0, 0, 1080, 1920), 0, 4.3), ("tr", "tr", (0, 0, 1080, 1920), 0, 3)]:
        F = Fuente(str(T / f"{f}.mp4"), r); a0, fr = F.cargar(a, z); Q[n] = (a0, fr, F.fps)
    P["cuarto"] = tele((40, 38, 36), (52, 44, 42), (38, 62, 96)); P["ciber"] = tele((168, 190, 200), (96, 84, 62), (150, 160, 168), True)
    yy, xx = np.mgrid[0:SH, 0:SW].astype(F32); u, v = (xx / SW - .5) * 2, (yy / SH - .5) * 2; k = 1 + .035 * (u * u + v * v); P["mx"], P["my"] = ((u * k / 1.05 + 1) / 2 * SW).astype(F32), ((v * k / 1.05 + 1) / 2 * SH).astype(F32)
    P["linea"] = (.80 + .20 * np.cos(yy * 2 * np.pi / 5.55))[..., None]; P["vin"] = np.clip(1.12 - .42 * (u ** 4 + v ** 4), 0, 1)[..., None]
    m = np.zeros((SH, SW), np.uint8); redondo(m, 0, 0, SW, SH, 70, 255); P["m"] = (cv2.GaussianBlur(m, (0, 0), 3) / 255.).astype(F32)[..., None]
    d = np.clip(1 - np.abs(xx * .55 + yy - 620) / 190, 0, 1) * np.clip(1 - yy / 700, 0, 1); P["ref"] = cv2.GaussianBlur(d, (0, 0), 14)[..., None]
    R = np.random.default_rng(9); po = cv2.GaussianBlur(R.normal(0, 1, (PH // 4, PW // 4)).astype(F32), (0, 0), 1.1); g = cv2.GaussianBlur(R.normal(0, 1, (PH // 4, PW // 4)).astype(F32), (0, 0), 26); P["polvo"] = cv2.resize(np.clip(.72 + po * .2 + g * 7, .1, 1.2), (PW, PH), interpolation=cv2.INTER_CUBIC); mk = np.full((PH, PW), .16, F32); mk[2650:] = .85; q = np.zeros((PH, PW), np.uint8); redondo(q, 150, 1040, 1860, 1640, 110, 255); mk = np.where(q > 0, 1., mk); P["polvo"] *= cv2.GaussianBlur(mk, (0, 0), 7)
    P["libreta"] = None
def redondo(im, x, y, w, h, r, c):
    cv2.rectangle(im, (x + r, y), (x + w - r, y + h), c, -1); cv2.rectangle(im, (x, y + r), (x + w, y + h - r), c, -1)
    for a, b in ((x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)): cv2.circle(im, (a, b), r, c, -1, cv2.LINE_AA)
def bloque(im, x, y, w, h, r, col, alto=1.35, bajo=.62, borde=10):   # caja con volumen: degradado, filo de luz arriba y sombra abajo
    m = np.zeros(im.shape[:2], np.uint8); redondo(m, x, y, w, h, r, 255); a = cv2.GaussianBlur(m, (0, 0), 1.6).astype(F32)[..., None] / 255; g = np.linspace(alto, bajo, h, dtype=F32); G = np.ones(im.shape[0], F32); G[y:y + h] = g
    c = np.array(col, F32) * G[:, None, None]; e = cv2.GaussianBlur(m, (0, 0), borde).astype(F32) / 255; dy = np.roll(e, borde, 0) - np.roll(e, -borde, 0); dx = np.roll(e, borde, 1) - np.roll(e, -borde, 1); c = c * (1 - .55 * np.clip(dy, -1, 1)[..., None] - .22 * np.clip(dx, -1, 1)[..., None]); return im * (1 - a) + c * a
def sombra(im, x, y, w, h, s, k): m = np.zeros((im.shape[0] // 4, im.shape[1] // 4), F32); cv2.rectangle(m, (x // 4, y // 4), ((x + w) // 4, (y + h) // 4), 1, -1); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), s / 4), (im.shape[1], im.shape[0]))[..., None]; return im * (1 - k * m)
def tele(cuerpo, pared, mesa, ciber=False):
    R = np.random.default_rng(4); n = cv2.resize(cv2.GaussianBlur(R.normal(0, 1, (PH // 3, PW // 3)).astype(F32), (0, 0), 2), (PW, PH))[..., None]; y = np.linspace(0, 1, PH, dtype=F32)[:, None, None]; im = np.array(pared, F32) * (1.25 - .5 * y) * (1 + n * .22) + np.zeros((PH, PW, 1), F32)
    if ciber:   # otras pantallas del ciber, desenfocadas
        b = np.zeros((PH // 8, PW // 8, 3), F32)
        for i, (x, c) in enumerate([(-14, (200, 130, 60)), (62, (90, 190, 120)), (138, (210, 160, 90)), (214, (90, 120, 220))]): cv2.rectangle(b, (x, 52), (x + 56, 96), c, -1); cv2.rectangle(b, (x - 4, 48), (x + 60, 108), (60, 70, 74), 3)
        im += cv2.resize(cv2.GaussianBlur(b, (0, 0), 3.4), (PW, PH)) * .75
        cp = np.full((250, 760, 3), 235, F32); I = Image.fromarray(cp.astype(np.uint8)); d = ImageDraw.Draw(I); d.text((380, 70), "PROHIBIDO COMER", font=fuente(74), fill=(190, 30, 30), anchor="mm"); d.text((380, 170), "Y JUGAR FIADO", font=fuente(74), fill=(30, 30, 40), anchor="mm"); cp = cv2.warpAffine(np.array(I)[..., ::-1].astype(F32), cv2.getRotationMatrix2D((380, 125), 2.2, 1), (760, 250), borderValue=(-1, -1, -1)); z = im[830:1080, 700:1460]; m = (cp[..., :1] >= 0) & (cp.min(axis=2, keepdims=True) >= 0); im[830:1080, 700:1460] = np.where(m, cp * .62, z)
    v = cv2.resize(cv2.GaussianBlur(R.normal(0, 1, (260, 40)).astype(F32), (0, 0), 1), (PW, PH - 2640), interpolation=cv2.INTER_CUBIC); f = cv2.resize(R.normal(0, 1, (PH - 2640, 30)).astype(F32), (PW, PH - 2640)); yy = np.linspace(1.25, .55, PH - 2640, dtype=F32)[:, None]; im[2640:] = np.array(mesa, F32) * ((1 + v * .16 + f * .06) * yy)[..., None]; im[2640:2652] *= 1.5
    im = sombra(im, 200, 2600, 1760, 170, 60, .8); im = bloque(im, 150, 1040, 1860, 1640, 110, cuerpo); im = bloque(im, SX - 70, SY - 60, SW + 140, SH + 130, 90, [c * .42 for c in cuerpo], .8, 1.2)
    for i in range(16):
        for j in range(4): cv2.circle(im, (330 + i * 30, 2470 + j * 30), 8, [c * .3 for c in cuerpo], -1, cv2.LINE_AA)
    for i in range(4): im = bloque(im, 1240 + i * 110, 2490, 78, 46, 14, [c * .8 for c in cuerpo], 1.4, .7, 4)
    cv2.circle(im, (1770, 2512), 11, (40, 40, 230) if not ciber else (60, 220, 80), -1, cv2.LINE_AA)
    if ciber: im = sombra(im, 420, 2960, 1300, 260, 40, .6); im = bloque(im, 400, 2900, 1340, 300, 40, (150, 172, 182), 1.15, .8); [cv2.rectangle(im, (450 + k * 78, 2935 + r * 60), (450 + k * 78 + 62, 2935 + r * 60 + 44), (178, 200, 210), -1, cv2.LINE_AA) for r in range(4) for k in range(16)]
    else:
        im = sombra(im, 1080, 2860, 860, 210, 40, .7); im = bloque(im, 1080, 2790, 860, 230, 22, (34, 32, 31), 1.6, .6)
        for i in range(9): cv2.line(im, (1130, 2830 + i * 19), (1620, 2830 + i * 19), (16, 15, 15), 5, cv2.LINE_AA)
        cv2.circle(im, (1870, 2960), 9, (90, 230, 90), -1, cv2.LINE_AA); pts = np.array([[640 + 420 * np.sin(k / 9), 3100 - k * 4.3 + 90 * np.sin(k / 5)] for k in range(60)], np.int32); cv2.polylines(im, [pts + 6], False, (14, 14, 16), 16, cv2.LINE_AA); cv2.polylines(im, [pts], False, (40, 38, 38), 13, cv2.LINE_AA)
        im = sombra(im, 300, 3060, 620, 170, 40, .7)
        for x in (330, 750): im = bloque(im, x, 3020, 170, 270, 80, (50, 48, 47), 1.5, .6)
        im = bloque(im, 360, 3010, 530, 170, 70, (54, 52, 50), 1.6, .7)
        for x, y in ((520, 3140), (725, 3140)): cv2.circle(im, (x, y), 42, (24, 23, 23), -1, cv2.LINE_AA); cv2.circle(im, (x - 4, y - 8), 32, (72, 69, 67), -1, cv2.LINE_AA)
        for x, y, c in ((800, 3045, (120, 200, 90)), (838, 3080, (80, 80, 220)), (762, 3080, (190, 110, 200)), (800, 3115, (220, 150, 90))): cv2.circle(im, (x, y), 15, c, -1, cv2.LINE_AA)
    return im
def crt(img, t, k=1.):
    x = cv2.remap(cv2.resize(img, (SW, SH), interpolation=cv2.INTER_CUBIC), P["mx"], P["my"], cv2.INTER_LINEAR).astype(F32); b = cv2.GaussianBlur(cv2.resize(x, (SW // 4, SH // 4)), (0, 0), 5); x = x * .92 + cv2.resize(b, (SW, SH)) * .3
    f = 1 + .025 * np.sin(t * 50) + .06 * np.exp(-(((np.arange(SH) / SH - (t * .35 % 1.3)) / .05) ** 2)); return (x * 1.12 + 6) * P["linea"] * P["vin"] * f[:, None, None].astype(F32) * k
def cuadro43(n, t, cx=None, z=1.):
    a, fr, fps = Q[n]; im = muestra(a, fr, fps, t); h, w = im.shape[:2]; hh = h / z; ww = hh * SW / SH; cx = cl(cx or w / 2, ww / 2, w - ww / 2); y = (h - hh) / 2; return im[int(y):int(y + hh), int(cx - ww / 2):int(cx + ww / 2)]
VENT = None
def escena(pl, pant, cam, amb, luz=(1, 1, 1), vent=0., vx=0., polvo=0., ano=None, vidrio=.05):
    """pinta la tele con lo que sale en pantalla; la pantalla ilumina pared y mesa"""
    global VENT
    im = P[pl]; A = np.array(luz, F32) * amb; cx, cy, w = cam; s = W / w; M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H * .5 - cy * s]]); fl = cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR; war = lambda a, b=None: cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT if b is None else cv2.BORDER_CONSTANT, borderValue=b or 0)
    base = war(im); L = np.ones((H, W, 3), F32) * A
    if vent > 0:
        if VENT is None:
            v = np.zeros((PH // 4, PW // 4), F32)
            for i in range(2):
                for j in range(2): cv2.fillPoly(v, [np.int32([[60 + i * 130, 130 + j * 170 + i * 26], [175 + i * 130, 153 + j * 170 + i * 26], [175 + i * 130, 303 + j * 170 + i * 26], [60 + i * 130, 280 + j * 170 + i * 26]])], 1.)
            VENT = cv2.GaussianBlur(v, (0, 0), 5)
        L += war(cv2.resize(np.roll(VENT, int(vx * 260), 1), (PW, PH)))[..., None] * np.array(luz, F32) * vent
    if pant is not None:
        g = np.zeros((PH // 24, PW // 24, 3), F32); c = cv2.resize(pant, (SW // 24, SH // 24), interpolation=cv2.INTER_AREA); g[SY // 24:SY // 24 + c.shape[0], SX // 24:SX // 24 + c.shape[1]] = c; g = cv2.GaussianBlur(g, (0, 0), 17) * 2.1 + cv2.GaussianBlur(g, (0, 0), 6) * .5; L += war(cv2.resize(g, (PW, PH), interpolation=cv2.INTER_CUBIC)) / 255 * 3.3
    x = base * L
    if polvo > 0:
        d = P["polvo"].copy()
        if ano:
            fo = fuente(560, "GochiHand.ttf"); I = Image.new("L", (SW, SH)); ImageDraw.Draw(I).text((SW / 2, SH / 2 - 20), str(ano), font=fo, fill=255, anchor="mm", stroke_width=7, stroke_fill=255); q = cv2.GaussianBlur(np.array(I), (0, 0), 3).astype(F32) / 255; d[SY:SY + SH, SX:SX + SW] = d[SY:SY + SH, SX:SX + SW] * (1 - q * .97)
        d = war(d)[..., None] * polvo; x = x * (1 - d * .6) + d * np.array([150, 158, 165], F32) * (A * 1.5 + (L - A) * .55)
    e = np.zeros((PH, PW, 3), F32) if False else None; sc = pant if pant is not None else np.zeros((SH, SW, 3), F32); gl = np.array([26, 27, 24], F32) * (.35 + amb) + P["ref"] * np.array(luz, F32) * 255 * vidrio * (1 + 2 * vent); sc = sc + gl
    Ms = M @ np.float32([[1, 0, SX], [0, 1, SY], [0, 0, 1]]); S = cv2.warpAffine(sc.astype(F32), Ms, (W, H), flags=cv2.INTER_LINEAR); m = cv2.warpAffine(P["m"][..., 0], Ms, (W, H))[..., None]
    if polvo > 0: S = S * (1 - d * .45) + d * np.array([128, 136, 142], F32) * (A * 1.6 + .1 * vent + (0 if pant is None else .25))
    return x * (1 - m) + S * m
def flecha(d, x, y, a, c, s=30):
    dx, dy = np.cos(a), np.sin(a); d.line([(x - dx * s, y - dy * s), (x + dx * s, y + dy * s)], fill=c, width=8)
    for g in (2.5, -2.5): d.line([(x + dx * s, y + dy * s), (x + dx * s + np.cos(a + g) * 24, y + dy * s + np.sin(a + g) * 24)], fill=c, width=8)
def libreta():
    w, h = 1500, 2500; R = np.random.default_rng(1); n = cv2.GaussianBlur(R.normal(0, 1, (h, w)).astype(F32), (0, 0), 1.3)[..., None] + cv2.GaussianBlur(R.normal(0, 1, (h, w)).astype(F32), (0, 0), 60)[..., None] * 14; hoja = np.array([206, 230, 238], F32) * (1 + n * .035); I = Image.fromarray(np.clip(hoja, 0, 255).astype(np.uint8)[..., ::-1]); d = ImageDraw.Draw(I)
    for y in range(230, h, 112): d.line([(0, y), (w, y)], fill=(150, 180, 214), width=4)
    d.line([(190, 0), (190, h)], fill=(226, 130, 130), width=5)
    for y in range(120, h, 190): d.ellipse([60, y, 120, y + 60], fill=(40, 34, 30))
    az = (32, 52, 140); T_ = []; X, UP, DN, LF, RT = "X", -np.pi / 2, np.pi / 2, np.pi, 0
    L = [("t", "TRUCOS SAN ANDREAS", 132, 330, (180, 34, 34)), ("t", "vida, armadura y $250,000", 104, 545, az), ("c", ["R1", "R2", "L1", "X", LF, DN, RT, UP, LF, DN, RT, UP], 0, 670, az), ("t", "armas", 104, 885, az), ("c", ["R1", "R2", "L1", "R2", LF, DN, RT, UP, LF, DN, RT, UP], 0, 1010, az), ("t", "jetpack !!", 104, 1225, az), ("c", [LF, RT, "L1", "L2", "R1", "R2", UP, DN, LF, RT], 0, 1350, az), ("t", "NO PRESTAR", 150, 1640, (180, 34, 34))]
    capas = []
    for k, v, t, y, c in L:
        C = Image.new("RGBA", (w, 330)); q = ImageDraw.Draw(C); x = 235
        if k == "t": q.text((x, 40), v, font=fuente(t, "GochiHand.ttf"), fill=c + (235,)); x += fuente(t, "GochiHand.ttf").getlength(v)
        else:
            for e in v:
                if isinstance(e, str): q.text((x, 45), e, font=fuente(98, "GochiHand.ttf"), fill=c + (235,)); x += fuente(98, "GochiHand.ttf").getlength(e) + 26
                else: flecha(q, x + 34, 108, e, c + (235,)); x += 92
        if v in ("TRUCOS SAN ANDREAS", "NO PRESTAR"): q.line([(235, 200), (x, 188)], fill=c + (235,), width=9)
        a = np.array(C).astype(F32); capas.append((a[..., [2, 1, 0]], a[..., 3] / 255, y - 60, x))
    return np.array(I)[..., ::-1].astype(F32), capas
def toma_libreta(t):
    if P["libreta"] is None: P["libreta"] = libreta()
    hoja, capas = P["libreta"]; u = (t - B2) / (B3 - B2); x = hoja.copy(); tot = [.0, .1, .2, .42, .5, .66, .72, .86, 1.]
    for i, (c, a, y, fin) in enumerate(capas):
        k = pr(u * 1.1, tot[i], tot[i + 1]); 
        if k <= 0: continue
        b = 235 + (fin - 235) * k; m = a * (np.arange(a.shape[1]) < b); z = x[y:y + 330]; x[y:y + 330] = z * (1 - m[..., None]) + c * m[..., None] * (.75 + .25 * z.mean(axis=2, keepdims=True) / 230)
    cx, cy, w = claves([(0, 770, 900, 1400), (.45, 780, 960, 1400), (1, 780, 1220, 1330)], u); M = cv2.getRotationMatrix2D((cx, cy), 4.5 - 1.2 * u, W / w); M[0, 2] += W / 2 - cx; M[1, 2] += H * .46 - cy; o = cv2.warpAffine(x, M, (W, H), flags=cv2.INTER_AREA, borderValue=(28, 40, 58))
    lz = np.clip(1.18 - np.hypot((XX - 330) / 1050, (YY - 620) / 1300) * .75, .3, 1.15)[..., None]; return o * lz * np.array([.80, .95, 1.06], F32)
def ventana(im, t):   # cronómetro del ciber sobre el juego
    I = Image.fromarray(cv2.resize(im, (SW, SH), interpolation=cv2.INTER_CUBIC)[..., ::-1]); d = ImageDraw.Draw(I); x, y = 850, 70; d.rectangle([x, y, x + 560, y + 330], fill=(200, 198, 190), outline=(90, 90, 90), width=5); d.rectangle([x + 8, y + 8, x + 552, y + 72], fill=(20, 40, 150)); d.text((x + 24, y + 8), "CIBER  PC 07", font=fuente(62, "VT323.ttf"), fill=(255, 255, 255)); s = 42 * 60 + 17 + int((t - B1) * 4); d.text((x + 280, y + 150), f"00:{s // 60:02d}:{s % 60:02d}", font=fuente(150, "VT323.ttf"), fill=(180, 20, 20), anchor="mm"); d.text((x + 280, y + 270), "$10.00 / hora", font=fuente(88, "VT323.ttf"), fill=(20, 20, 20), anchor="mm"); return np.array(I)[..., ::-1]
def cuadro(t):
    t = min(t, D - .001); vib = lambda k: np.array([np.sin(t * 1.9) * 7 + np.sin(t * 4.7) * 3, np.sin(t * 1.5 + 1) * 8 + np.sin(t * 5.1) * 3, 0]) * k
    if t < B1:
        u = t / B1; p = crt(cuadro43("cj", 22.8 + .5 * u, 1090, 1.12 + .06 * u), t); x = escena("cuarto", p, np.array(claves([(0, 1080, 1830, 1760), (1, 1080, 1790, 1290)], u)) + vib(1), .42, (1.2, .97, .85)); x = brillo(x, .55); k = pr(t, 0, .16); x = x * (.5 + .5 * k)
    elif t < B2:
        u = (t - B1) / (B2 - B1); im = cuadro43("smoke", 40.1 + 2.9 * u) if u > .5 else cuadro43("lado", 117.7 + 2.2 * u * 2 * .9); p = crt(ventana(im, t), t); x = escena("ciber", p, np.array(claves([(0, 1120, 1640, 2050), (.499, 1100, 1700, 1800), (.5, 1110, 1620, 1500), (1, 1100, 1650, 1640)], u)) + vib(1.4), .55, (1.1, 1.0, .86)); x = brillo(x, .4); x = barrido(x.astype(F32), 130 * (1 - pr(t, B1, B1 + .14)))
    elif t < B3: x = toma_libreta(t); x = barrido(x.astype(F32), 130 * (1 - pr(t, B2, B2 + .14)))
    elif t < B4:
        u = t - B3
        if u < .9: x = encuadre(muestra(*Q["ch"], .1 + u * 1.25), 560 + vib(1)[0], 1010, 900 - 160 * u, .8 * np.sin(t * 9))
        elif u < 1.5: x = encuadre(muestra(*Q["tr"], .2 + (u - .9) * 1.3), 540, 960 + vib(1)[1], 960 - 120 * (u - .9), .8 * np.sin(t * 9))
        elif u < 2.02: a, fr, fps = Q["techo"]; x = encuadre(muestra(a, fr, fps, 143.1 + (u - 1.5) * 1.3), 480, 500, 562 - 60 * (u - 1.5))
        else: x = encuadre(muestra(*Q["techo"], 144.6 + (u - 2.02) * .3), 480, 500, 530 - 60 * (u - 2.02))
        x = tono(x, "calido"); f = pr(u, 2.02, 2.1)
        if f > 0:
            x = tono(np.clip(x, 0, 255).astype(np.uint8), "gris") * (1 - .25 * f); cp = P.setdefault("fail", capa("MISIÓN FALLIDA", 158, "Anton-Regular.ttf", (214, 28, 36), 3)); so = P.setdefault("failo", np.dstack([cp[..., :3] * 0, np.clip(cv2.GaussianBlur(cp[..., 3], (0, 0), 9) * 2.4, 0, 255)])); z = 1.7 - .7 * sua(pr(u, 2.02, 2.16)); x = pega(x.astype(F32), so, W / 2, 800, f, z); x = pega(x, cp, W / 2, 800, f, z)
        x = brillo(x, .35); x = barrido(x.astype(F32), 130 * (1 - pr(t, B3, B3 + .13)))
        for c in (.9, 1.5): x = x + 120 * max(0, 1 - abs(u - c) / .05)
    elif t < B6:
        u = (t - B4) / (B5 - B4); q = pr(t, B5, B5 + .32); cam = np.array(claves([(0, 1080, 1760, 1480), (1, 1080, 1850, 1840)], min(u, 1))) + vib(1); im = crt(cuadro43("calle", 1.1 + 2.7 * min(u, 1), 640, 1.05), t)
        if q > 0:   # apagado de tele de bulbo: la imagen se aplasta a una línea y luego a un punto
            hh = max(6, int(SH * (1 - pr(q, 0, .45)) ** 2)); ww = max(10, int(SW * (1 - pr(q, .45, 1)) ** 1.5)); s = np.zeros((SH, SW, 3), F32); r = cv2.resize(im, (ww, hh), interpolation=cv2.INTER_AREA) + 200 * pr(q, .1, .5); y0, x0 = (SH - hh) // 2, (SW - ww) // 2; s[y0:y0 + hh, x0:x0 + ww] = r; s += cv2.GaussianBlur(s, (0, 0), 22) * .8; im = s * (1 - pr(t, B5 + .3, B5 + .6))
        x = escena("cuarto", im, cam, .4 - .1 * q, (1.3, .97, .78)); x = brillo(x, .5)
    elif t < B7: u = (t - B6) / (B7 - B6); x = escena("cuarto", None, np.array(claves([(0, 1080, 1850, 1840), (1, 1080, 1800, 1660)], u)) + vib(.7), .34, (1.35, .98, .76), .9 * sua(pr(u, 0, .5)), 0, .03, None, .1)
    elif t < B8:
        u = (t - B7) / (B8 - B7); q = u ** .85; ano = 2006 + int(min(20.999, q * 21)); f = (q * 4.6) % 1; dia = .5 - .5 * np.cos(f * 2 * np.pi); lz = np.array([1.35, .95, .7]) * (1 - dia) + np.array([.78, .98, 1.16]) * dia; x = escena("cuarto", None, np.array(claves([(0, 1080, 1800, 1660), (1, 1080, 1765, 1500)], u)) + vib(.5), .34 + .4 * dia, tuple(lz), .6 + .8 * dia, f * 1.1 - .2, .12 + .5 * q, ano, .06)
    else:
        u = t - B8; on = pr(t, B9, B9 + .3); k = sua(pr(t, B9 + .1, 21.0)); a, fr, fps = Q["sol"]; ts = 11.75 + 3.4 * pr(t, B9, D); w = mix(1500, 632, k ** 1.1); cam = np.array([mix(1080, 1270, k), mix(1765, 1755, k), w]) + vib(1 - .6 * k); im = None
        if t >= B9:
            im = crt(tono(cuadro43("sol", ts, 800, 1.0), "calido"), t, 1.12); r = pr(t, B9, B9 + .22)
            if r < 1: hh = max(6, int(SH * r ** 2)); s = np.zeros((SH, SW, 3), F32); s[(SH - hh) // 2:(SH - hh) // 2 + hh] = cv2.resize(im, (SW, hh), interpolation=cv2.INTER_AREA) + 230 * (1 - r); im = s
        x = escena("cuarto", im, cam, .36, (1.35, .98, .76), .7 * (1 - on), 0, .62 * (1 - .85 * sua(pr(t, B9, B9 + .8))), 2026 if t < B9 else None, .06); x = brillo(x, .3 + .3 * on); x = polvo(x, t, .9 * on)
    return subtitulo(x.astype(F32), t, SUBS)
PO = RNG.random((70, 4))
def polvo(x, t, k):
    cp = np.zeros((H // 4, W // 4), F32)
    for a, b, v, s in PO: cv2.circle(cp, (int(((a + t * (.02 + v * .06)) % 1) * W / 4), int(((b - t * (.02 + v * .05)) % 1) * H / 4)), 1 + int(s * 2), float(.3 + .6 * v) * (.6 + .4 * np.sin(t * 3 + a * 30)), -1)
    return x + cv2.resize(cv2.GaussianBlur(cp, (0, 0), 1.4), (W, H))[..., None] * np.array([150, 200, 235], F32) * k
def sonido(T, sal):
    m = Mezcla(D); v = T / "voz0.wav"; b = .75
    for a, z, t in [(0, 1.75, .25), (2.75, 5.7, 2.4), (6.15, 8.5, 5.4), (9.38, 11.1, 8.35), (11.52, 12.7, 10.15), (14.03, 15.95, 11.4), (16.65, 18.45, 14.4), (19.98, 20.75, 18.9), (21.94, 23.1, 20.2)]: m.voz(v, a, z, t)
    A = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]
    def arp(t, c, k=8, f=.55): m.nota(A[c][0], t, .8 * f / .55, 5); [m.nota(A[c][1][[0, 1, 2, 3, 2, 1, 2, 1][i % 8]], t + i * b / 2, f) for i in range(k)]
    arp(0, 2, 6); m.nota(76, 0, 1); m.nota(79, 1.5, .8); arp(B1, 3, 8); m.nota(74, B1, .9); m.nota(71, B1 + 1.5, .8); arp(B2, 0, 8); m.nota(72, B2, .9); m.nota(76, B2 + 1.5, .8); arp(B3, 1, 6, .7); m.nota(81, B3, 1); m.nota(77, B3 + .75, .9); arp(B4, 0, 6, .5); m.nota(72, B4, .9); m.nota(69, B4 + 1.5, .8)
    for i in range(6): m.tono(52, B3 + i * b / 2, .22, .3, 14)
    m.nota(45, B6, .9, 5); m.nota(76, B6 + .1, .9); m.nota(74, B6 + 1.5, .7); m.cuerdas([45, 57, 60, 64], B7, 1.3, .3, 1.2); m.cuerdas([41, 57, 60, 65, 69], B7 + 1.1, 1.3, 1.1, 2.1)
    for i in range(12): m.nota([69, 72, 76, 81][i % 4], B7 + i * b / 4, .4 + .05 * i, 2.5)
    for i in range(21): m.tono(1900, B7 + ((i / 21) ** 1.18) * 2.25, .1, .03, 90)
    m.nota(48, B9, 1.3, 5); m.cuerdas([48, 55, 60, 64, 67], B9, 2.4, .7, 1.4); [m.nota(n, B9 + i * b / 2, .8) for i, n in enumerate([67, 72, 76, 79, 84, 79])]; m.nota(43, B8, .7)
    m.ruido(3000, 9000, 0, B5, .006); m.tono(15000, 0, 2, .004); m.ruido(200, 900, B1, B2, .03, .3); m.ruido(120, 500, B6, B9, .012, .3)
    R = np.random.default_rng(3)
    for i in range(16): m.ruido(1800, 5200, B1 + .15 + i * .17 + R.random() * .06, B1 + .19 + i * .17 + R.random() * .06 + .02, .11, .006)
    for i in range(22): t = B2 + .1 + i * .125; m.ruido(2400, 7000, t, t + .05 + R.random() * .05, .05, .02)
    y = m.lee(T / "tr.mp4", 0, 2.6); m.pon(m.X, m.nivel(y, .05), B3, 1, .1) if len(y) else None
    m.sfx("whoosh", B1 - .12, .35); m.sfx("whoosh", B2 - .12, .3); m.sfx("whoosh", B3 - .12, .35); m.sfx("impact", B3 + 2.0, .6); m.sfx("camera", B5 - .02, .5); n = np.arange(int(.4 * 48000)) / 48000; m.pon(m.X, np.sin(2 * np.pi * (2600 * np.exp(-n * 9) + 60) * n) * np.exp(-n * 7), B5, .16); m.sfx("boom", B5 + .02, .4, 0, .8, .2)
    m.sfx("riser", B9 - 1.5, .3); m.sfx("camera", B9 - .03, .55); m.ruido(1500, 8000, B9, B9 + .35, .07, .05); m.sfx("boom", B9, .4, 0, 1.6, .5); m.guarda(sal, [(B5 + .05, B6 - .02)])
