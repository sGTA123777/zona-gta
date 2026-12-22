"""Imagen del canal Zona Historia: foto de perfil, banner y marca de agua, con los mismos modelos del video. OUT=carpeta python marca_zh.py"""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escena_zh as E
from escena_zh import *; from PIL import Image, ImageDraw, ImageFont
SAL = os.environ.get("MARCA", os.path.join(AQUI, "marca")); os.makedirs(SAL, exist_ok=True)
def tam(w, h):
    E.W, E.H = w, h; globals().update(W=w, H=h); escena(w, h, 24)
def barco(w, h, ang, yaw, lente, pos=(-7, -30, 1.4), mira=(0, 0, 1.0)):
    tam(w, h); n = nodo(); titanic(n); m = nodo(); n.parent = m; giro(n, (0, ang, 0)); giro(m, (0, 0, yaw)); cel((52, 0, -32)); camara(bpy.context.scene, pos, mira, lente); return ren(m)
def sincables(p, q=7):
    """Quita cables y mástiles más delgados que q píxeles (a este tamaño solo ensucian)."""
    a = cv2.morphologyEx(np.uint8(p[..., 3] > 127) * 255, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q))); n, l, st, _ = cv2.connectedComponentsWithStats(a); a = np.uint8(l == 1 + st[1:, 4].argmax()) * 255; k = cv2.dilate(a, np.ones((3, 3), np.uint8)); p = p.copy(); p[..., 3] = np.where(k > 0, p[..., 3], 0); return p
def capa(f, p, cx, cy, w, borde=8, mask=None, corte=None):
    """Pega un dibujo recortado, centrado en (cx, cy) y con ancho w."""
    a = p[..., 3]; y, x = np.where(a > 20); p = p[y.min():y.max() + 1, x.min():x.max() + 1]; k = w / p.shape[1]; p = cv2.resize(p, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    g = np.zeros((*f.shape[:2], 4), np.uint8); h_, w_ = p.shape[:2]; x0, y0 = int(cx - w_ / 2), int(cy - h_ / 2); a0, b0 = max(0, x0), max(0, y0); a1, b1 = min(g.shape[1], x0 + w_), min(g.shape[0], y0 + h_); g[b0:b1, a0:a1] = p[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
    if corte: g[corte:] = 0
    q = f.copy(); pegar(q, g, borde)
    if mask is None: f[:] = q
    else: m = mask[..., None] / 255.; f[:] = f * (1 - m) + q * m
    return f
def poli(S, P, col=None, f=None):
    m = np.zeros((S, S), np.uint8); cv2.fillPoly(m, [np.int32(np.array(P) * 16)], 255, cv2.LINE_AA, 4)
    if f is not None: a = m[..., None] / 255.; f[:] = f * (1 - a) + np.float32(col[::-1]) * a
    return m
def vidrio(S, cx, y0, y1, R, r, e=0):
    """Contorno del reloj: dos bulbos con cuello."""
    P = []; n = 160
    for i in range(n + 1):
        u = i / n; d = abs(2 * u - 1); w = r + (R - r) * (1 - (1 - min(1, d / .80)) ** 2.0) ** 1.35 if d < .80 else R * (1 - .10 * ((d - .80) / .20) ** 2); P.append((cx + w + e, y0 + (y1 - y0) * u))
    return P + [(2 * cx - x, y) for x, y in P[::-1]]
def reloj(S=1600, fondo=True):
    """Reloj de arena con el Titanic hundiéndose adentro. Devuelve imagen BGR flotante y máscara del reloj."""
    p = barco(1600, 1600, 19, -32, 52); p = sincables(p, 17); oro, hue = (255, 200, 66), (12, 8, 14); f = np.zeros((S, S, 3), np.float32); cx = S / 2; k = S / 1600
    if fondo:
        y, x = np.mgrid[0:S, 0:S].astype(np.float32); d = np.hypot(x - cx, y - S / 2) / (S * .5); an = np.arctan2(y - S / 2, x - cx); ray = (np.sin(an * 14) > 0).astype(np.float32); ray = cv2.GaussianBlur(ray, (0, 0), 2 * k)
        q = np.clip(d / 1.05, 0, 1)[..., None] ** 1.3; c = np.float32([70, 214, 255]) * (1 - q) + np.float32([22, 106, 240]) * q; f[:] = c * (1 + .10 * (ray - .5))[..., None]
    Y0, Y1, R, r = 300 * k, 1300 * k, 412 * k, 36 * k; sil = np.zeros((S, S), np.uint8)
    G = vidrio(S, cx, Y0, Y1, R, r); tapa = lambda y, w, h: [(cx - w, y), (cx + w, y), (cx + w, y + h), (cx - w, y + h)]
    T = [(190, 420, 126), (1284, 420, 126)]; piezas = [(tapa(a * k, b * k, c * k)) for a, b, c in T]; postes = []
    for P in piezas + postes + [G]: sil = np.maximum(sil, poli(S, P))
    eli_ = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 * q * k) + 1,) * 2); b = cv2.dilate(sil, eli_(34))[..., None] / 255.; sh = cv2.GaussianBlur(cv2.warpAffine(cv2.dilate(sil, eli_(34)), np.float32([[1, 0, 14 * k], [0, 1, 26 * k]]), (S, S)), (0, 0), 14 * k)[..., None] / 255.
    if fondo: f *= 1 - .45 * sh
    f[:] = f * (1 - b) + 255 * b; b = cv2.dilate(sil, eli_(14))[..., None] / 255.; f[:] = f * (1 - b) + np.float32(hue[::-1]) * b
    # vidrio
    m = poli(S, G); cie = degradado(S, S, [(0, (10, 14, 44)), (.33, (30, 44, 104)), (.5, (62, 92, 172)), (1, (20, 28, 72))]); estrellas(cie, 260, .5, 4); g = f * (1 - m[..., None] / 255.) + cie * (m[..., None] / 255.); f[:] = g
    ag = 600 * k; capa(f, p, cx + 6 * k, ag - 84 * k, 750 * k, int(7 * k), m, int(ag + 24 * k))
    xs = np.linspace(cx - R - 20, cx + R + 20, 160); on = lambda y, a, l, q=0: [(x, y + a * k * math.sin((x - cx) / (l * k) + q)) for x in xs]
    for y, c, a, l, q in ((ag, (70, 160, 226), 13, 34, .3), (ag + 44 * k, (38, 112, 190), 12, 42, 1.7), (ag + 104 * k, (24, 74, 146), 11, 50, .6)):
        mm = cv2.min(poli(S, on(y, a, l, q) + [(cx + R + 20, S / 2 + 4 * k), (cx - R - 20, S / 2 + 4 * k)]), m)[..., None] / 255.; f[:] = f * (1 - mm) + np.float32(c[::-1]) * mm
        if y == ag: L_ = np.zeros((S, S), np.uint8); cv2.polylines(L_, [np.int32(on(y, a, l, q))], False, 255, int(9 * k), cv2.LINE_AA); mm = cv2.min(L_, m)[..., None] / 255.; f[:] = f * (1 - mm) + np.float32((255, 246, 225)) * mm
    # arena de abajo y el chorro
    def ar(c, dy=0): return np.float32(c[::-1])
    mon = lambda dy, w: [(cx + x * k, (1010 + dy + 210 * (abs(x) / w) ** 1.5) * k) for x in np.linspace(-w, w, 80)] + [(cx + w * k, Y1 + 20 * k), (cx - w * k, Y1 + 20 * k)]
    A_ = mon(0, 460); D_ = [(x, y + (10 + 150 * max(0, 1 - (x / k - 880) / 380) ** 2 if x > cx + 80 * k else 400) * k) for x, y in A_[:80]]
    for P, c in ((A_, (255, 200, 66)), ([(cx + 24 * k, 1000 * k), (cx + 460 * k, 1000 * k), (cx + 460 * k, 1400 * k), (cx - 60 * k, 1400 * k), (cx + 150 * k, 1230 * k), (cx + 110 * k, 1100 * k)], (232, 150, 40))): mm = cv2.min(cv2.min(poli(S, P), poli(S, A_)), m)[..., None] / 255.; f[:] = f * (1 - mm) + ar(c) * mm
    poli(S, [(cx - 15 * k, 800 * k), (cx + 15 * k, 800 * k), (cx + 10 * k, 1030 * k), (cx - 10 * k, 1030 * k)], (255, 200, 66), f)
    for s, y0, y1 in ((-1, 500, 640), (-1, 1010, 1190)):   # brillo del vidrio
        P = [(q[0] - 46 * k * 0, q[1]) for q in vidrio(S, cx, Y0, Y1, R - 44 * k, r) if y0 * k < q[1] < y1 * k and q[0] < cx]; cv2.polylines(f, [np.int32(np.array(P) * 16)], False, (255, 255, 255), int(20 * k), cv2.LINE_AA, 4)
    cv2.polylines(f, [np.int32(np.array(G) * 16)], True, hue[::-1], int(15 * k), cv2.LINE_AA, 4)
    for (a, b_, c), P in zip(T, piezas):
        poli(S, P, (176, 100, 50), f); h = c * k; y = a * k; w = b_ * k; poli(S, [(cx - w, y), (cx + w, y), (cx + w, y + h * .34), (cx - w, y + h * .34)], (236, 150, 76), f); poli(S, [(cx + w * .62, y), (cx + w, y), (cx + w, y + h), (cx + w * .54, y + h)], (112, 60, 36), f); cv2.polylines(f, [np.int32(P)], True, hue[::-1], int(15 * k), cv2.LINE_AA)
    return f, cv2.dilate(sil, eli_(34))
def guarda(f, n, w=None):
    f = np.clip(f, 0, 255).astype(np.uint8); f = f if w is None else cv2.resize(f, (w, int(f.shape[0] * w / f.shape[1])), interpolation=cv2.INTER_AREA); cv2.imwrite(os.path.join(SAL, n), f); return f
def letrero(f, t, cx, y, tam_, col=BL, base=(196, 32, 40)):
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)[..., ::-1]); c = Image.new("RGBA", im.size); d = ImageDraw.Draw(c); ft = ImageFont.truetype(FA, tam_); w = d.textlength(t, font=ft); x = cx - w / 2; e = max(4, int(tam_ * .07)); s = max(3, int(tam_ * .045))
    d.text((x + s, y + s * 1.3), t, font=ft, fill=base, stroke_width=e, stroke_fill=(12, 8, 14)); d.text((x, y), t, font=ft, fill=col, stroke_width=max(2, e // 2), stroke_fill=(12, 8, 14)); c = c.transform(c.size, Image.AFFINE, (1, .12, -.12 * (y + tam_ / 2), 0, 1, 0), Image.BICUBIC); im.paste(c, (0, 0), c); f[:] = np.array(im)[..., ::-1]; return w
def banner():
    """2560x1440. Zona segura de YouTube: 1546x423 al centro (x 507-2053, y 508-932)."""
    global W, H
    b = sincables(barco(2200, 1300, 17, 150, 62, (-7, -30, 1.4)), 5)
    tam(1400, 1800); p = J1(); limpia(); cel((58, 0, 45)); camara(bpy.context.scene, (.55, -3.3, 1.62), (0, 0, 1.42), 60); p.pose(yaw=22, cab=(-4, 0, 14), ojos=(.5, .1), cejas=.35, boca=.12, mi=(-.34, -.10, .98), md=(.34, -.10, .98)); h = ren(p.n)
    lg, ms = reloj(1600, False); lg = np.dstack([np.clip(lg, 0, 255), ms]).astype(np.uint8)
    E.W, E.H = 2560, 1440; W, H = 2560, 1440; wl = 860; f = E.noche(wl, 9); halo(f, (2290, 800), 330, (255, 190, 100), .30); f0 = f.copy(); fm = np.zeros((H, W, 4), np.uint8)
    capa(f, b, 2302, 752, 470, 5, None, wl); E.mar(f, wl, (40, 62, 118), (8, 15, 42))
    q = np.clip(f, 0, 255).astype(np.uint8); r = q[wl - 330:wl][::-1].astype(np.float32); r = cv2.blur(r, (3, 31)); y, x = np.mgrid[0:330, 0:W].astype(np.float32); r = cv2.remap(r, x + 8 * np.sin(y / 9) * np.clip(y / 160, .2, 1.2), y, cv2.INTER_LINEAR); k = (.42 * (1 - y / 330))[..., None]; f[wl:wl + 330] = f[wl:wl + 330] * (1 - k) + r * k
    E.brillos(f, wl, 230, 4); yy, xx = np.where(h[..., 3] > 20); al = 884; g = f.copy(); w_ = 400; capa(f, h, 250, 545 + .5 * (yy.max() - yy.min()) * w_ / (xx.max() - xx.min()), w_, 6, None, al); f[al:] = g[al:]   # solo lo que queda fuera del agua
    for i in range(2): cv2.ellipse(f, (250, al), (225 + 55 * i, 13 + 8 * i), 0, 0, 180, (235, 200, 155), 5 - 2 * i, cv2.LINE_AA)
    capa(f, lg, 676, 720, 280, 0); letrero(f, "ZONA HISTORIA", 1436, 548, 204, (255, 205, 70)); letrero(f, "HISTORIAS REALES QUE PARECEN MENTIRA", 1436, 818, 68); vineta(f, .25); return f
if __name__ == "__main__" and "banner" in sys.argv:
    f = banner(); g = guarda(f, "banner.png"); cv2.imwrite(os.path.join(SAL, "banner.jpg"), g, [1, 94]); v = g.copy(); cv2.rectangle(v, (507, 508), (2053, 932), (0, 255, 0), 3); cv2.rectangle(v, (0, 508), (2560, 932), (255, 255, 0), 2); cv2.imwrite("/tmp/zh/banner.jpg", v)
if __name__ == "__main__" and "marca" in sys.argv:
    f, m = reloj(1600, False); a = np.dstack([np.clip(f, 0, 255), m]).astype(np.uint8); a = cv2.resize(a, (300, 300), interpolation=cv2.INTER_AREA); cv2.imwrite(os.path.join(SAL, "marca_de_agua.png"), a)
if __name__ == "__main__" and "logo" in sys.argv:
    f, m = reloj(); g = guarda(f, "foto_perfil.png", 1024); s = 700; y, x = np.mgrid[0:1024, 0:1024]; c = (np.hypot(x - 511.5, y - 511.5) < 511)[..., None]; v = np.where(c, g, 24).astype(np.uint8); h = np.full((1024, 1500, 3), 24, np.uint8); h[:, :1024] = v
    for q, yy in ((196, 60), (98, 330), (48, 500), (28, 620)): h[yy:yy + q, 1160:1160 + q] = cv2.resize(v, (q, q), interpolation=cv2.INTER_AREA)
    cv2.imwrite("/tmp/zh/logo.jpg", h)
