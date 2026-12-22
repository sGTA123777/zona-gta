"""Imagen del canal Zona Historia: foto de perfil, banner y marca de agua, con los mismos modelos del video. OUT=carpeta python marca_zh.py"""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escena_zh as E
from escena_zh import *; from PIL import Image, ImageDraw, ImageFont
SAL = os.environ.get("MARCA", os.path.join(AQUI, "marca")); os.makedirs(SAL, exist_ok=True)
def tam(w, h):
    E.W, E.H = w, h; globals().update(W=w, H=h); escena(w, h, 24)
# ---------- objetos de distintas épocas (modelos propios, unidades libres)
def pr(tipo, c, r, m, n, g=.03, rot=(0, 0, 0), **k):
    """Pieza simple: caja (r = medias medidas), cil (r = r1, r2, alto) o esf (r = radio)."""
    R = [math.radians(a) for a in rot]
    if tipo == "caja": bpy.ops.mesh.primitive_cube_add(size=2, location=c, rotation=R); o = bpy.context.object; o.scale = r
    elif tipo == "cil": bpy.ops.mesh.primitive_cone_add(vertices=k.get("v", 40), radius1=r[0], radius2=r[1], depth=r[2], location=c, rotation=R); o = bpy.context.object
    else: bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=r, location=c, rotation=R); o = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if k.get("suave", tipo != "caja" and k.get("v", 40) > 8): bpy.ops.object.shade_smooth_by_angle(angle=.6)
    o.data.materials.append(m); linea(o, g); o.parent = n; return o
def suaviza(P, v=3):
    for _ in range(v): P = [P[0]] + [q for a, b in zip(P, P[1:]) for q in (tuple(.75 * i + .25 * j for i, j in zip(a, b)), tuple(.25 * i + .75 * j for i, j in zip(a, b)))] + [P[-1]]
    return P
def pinta(o, claro, oscuro, f, g):
    """Pinta de oscuro las caras donde f(centros) es cierto, sin costuras."""
    me = o.data; me.materials.clear(); me.materials.append(claro); me.materials.append(oscuro); c = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get("center", c); me.polygons.foreach_set("material_index", f(c.reshape(-1, 3)).astype(np.int32)); o.modifiers.clear(); linea(o, g); o.modifiers["l"].material_offset = 2; return o
def torno(P, m, n, g=.03, N_=96):
    """Sólido de revolución con perfil [(radio, z)]."""
    v = [(r * math.cos(2 * math.pi * i / N_), r * math.sin(2 * math.pi * i / N_), z) for r, z in P for i in range(N_)]; f = [(j * N_ + i, j * N_ + (i + 1) % N_, (j + 1) * N_ + (i + 1) % N_, (j + 1) * N_ + i) for j in range(len(P) - 1) for i in range(N_)]
    me = bpy.data.meshes.new("t"); me.from_pydata(v, [], f); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o); [setattr(q, "use_smooth", True) for q in me.polygons]; me.materials.append(m); linea(o, g); o.parent = n; return o
ARE, PIE, ORO_, ROJ, NEG, BLA, MAD = [lambda c=c: tono(*c) for c in (("f2c069", "cf9440", "8a5a2c"), ("ece2cc", "c2b7a6", "7f7a8a"), ("ffce4a", "e09a2c", "965a1e"), ("d8443a", "a52e30", "641e2a"), ("3a4058", "272b40", "161828"), ("f6f2ea", "c4c8d8", "8088a8"), ("b57a44", "8a5830", "553420"))]
def piramides(n):
    for x, y, h in ((0, 0, 2.5), (-2.3, 1.2, 1.7), (2.2, 1.0, 1.45)): pr("cil", (x, y, h / 2), (h * .92, .001, h), ARE(), n, .05, (0, 0, 20), v=4)
def templo(n):
    p = PIE()
    for i in range(3): pr("caja", (0, 0, .08 + .16 * i), (2.1 - .13 * i, 1.0 - .1 * i, .08), p, n, .035)
    for y in (-.66, -.22, .22, .66):
        for i in range(6) if abs(y) > .5 else (0, 5): x = -1.55 + .62 * i; pr("cil", (x, y, 1.28), (.19, .155, 1.6), p, n, .03); pr("caja", (x, y, 2.11), (.23, .23, .05), p, n, .025); pr("caja", (x, y, .5), (.22, .22, .04), p, n, .025)
    pr("caja", (0, 0, 2.30), (1.85, .92, .14), p, n, .035); malla([(-2.0, 1.05, 2.46), (-2.0, -1.05, 2.46), (-2.0, 0, 3.12), (2.0, 1.05, 2.46), (2.0, -1.05, 2.46), (2.0, 0, 3.12)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 3, 5, 2)], p, .035, n)
def castillo(n):
    p, r = PIE(), ROJ(); pr("caja", (0, .2, .8), (1.5, .4, .8), p, n, .035)
    for i in range(6): pr("caja", (-1.25 + .5 * i, -.1, 1.72), (.14, .1, .13), p, n, .025)
    for x, y, R, h in ((-1.6, 0, .55, 2.3), (1.6, 0, .55, 2.3), (0, .9, .7, 3.1)):
        pr("cil", (x, y, h / 2), (R, R * .94, h), p, n, .035); pr("cil", (x, y, h + .1), (R * 1.15, R * 1.15, .24), p, n, .035); pr("cil", (x, y, h + .22 + R * 1.05), (R * 1.3, .01, R * 2.1), r, n, .035); pr("caja", (x, y - R * .97, h * .68), (.09, .05, .2), NEG(), n, 0)
    pr("caja", (0, -.21, .45), (.36, .04, .45), MAD(), n, .03); pr("cil", (0, -.21, .9), (.36, .36, .08), MAD(), n, .03, (90, 0, 0))
def avion(n):
    r, m, k = ROJ(), MAD(), NEG(); pr("cil", (0, 0, 0), (.15, .36, 3.0), r, n, .03, (0, 90, 0)); pr("cil", (1.62, 0, 0), (.37, .30, .3), k, n, .03, (0, 90, 0))
    for z, x in ((-.32, .75), (.78, .95)): pr("caja", (x, 0, z), (.42, 2.5, .04), r, n, .03)
    for y in (-1.9, -.75, .75, 1.9):
        for d in (-.28, .28): pr("cil", (.85 + d, y, .23), (.035, .035, 1.08), m, n, .02)
    pr("caja", (-1.4, 0, .05), (.28, .85, .03), r, n, .03); pr("caja", (-1.48, 0, .38), (.25, .03, .36), BLA(), n, .03); pr("caja", (1.85, 0, 0), (.03, .09, .85), m, n, .02, (28, 0, 0)); pr("esf", (1.85, 0, 0), .11, ORO_(), n, .02); pr("esf", (-.05, 0, .42), .22, MAD(), n, .025)
    for y in (-.5, .5): pr("cil", (1.0, y, -.85), (.26, .26, .1), k, n, .03, (90, 0, 0)); pr("cil", (.95, y * .7, -.55), (.03, .03, .6), m, n, .02, (0, 0, 0))
def cohete(n):
    b, k, r = BLA(), NEG(), ROJ(); torno(suaviza([(.001, 4.7), (.05, 4.5), (.2, 4.0), (.36, 3.4), (.42, 2.9), (.42, .5), (.36, .3), (.001, .3)][::-1]), b, n, .035)
    for z, h in ((2.55, .16), (.95, .22)): pr("cil", (0, 0, z), (.43, .43, h), k, n, 0)
    torno([(.001, 4.72), (.055, 4.5), (.205, 4.0), (.31, 3.62), (.31, 3.60)][::-1], r, n, .035); pr("cil", (0, 0, .15), (.34, .2, .3), k, n, .03)
    for a in range(4): q = nodo(padre=n); giro(q, (0, 0, 45 + 90 * a)); malla([(.38, -.04, 1.35), (.95, -.04, .35), (.95, -.04, -.05), (.38, -.04, .4), (.38, .04, 1.35), (.95, .04, .35), (.95, .04, -.05), (.38, .04, .4)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], r, .03, q)
    pr("esf", (0, -.36, 3.15), .13, tono("7fd0ff", "3f8fd0", "24507e"), n, .03)
def copa(n):
    o = ORO_(); torno([(.001, .5), (.55, .5), (.55, .6)] + suaviza([(.55, .62), (.32, .72), (.13, .95), (.11, 1.2), (.18, 1.36), (.55, 1.55), (.76, 2.0), (.80, 2.5)]) + [(.87, 2.52), (.87, 2.62), (.79, 2.62), (.7, 2.2), (.001, 1.9)], o, n, .035); pr("cil", (0, 0, .25), (.68, .62, .5), NEG(), n, .035); pr("caja", (0, -.64, .26), (.26, .03, .1), o, n, .02)
    for sx in (-1, 1):
        P = [(sx * (.78 + .42 * math.sin(a)), 0, 2.02 + .40 * math.cos(a)) for a in np.linspace(0, math.pi * .98, 9)]; P[-1] = (sx * .6, 0, 1.62); fundir([tubo(P, [.075] * 9)], o, vox=.03, suave=3, g=.03, padre=n)
def balon(n):
    """Balón clásico de 32 gajos (icosaedro truncado)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); V0 = [v.co.normalized() for v in bpy.context.object.data.vertices]; bpy.data.objects.remove(bpy.context.object)
    C = [sum((V0[i] for i in t), V((0, 0, 0))).normalized() for t in __import__("itertools").combinations(range(12), 3) if all((V0[a] - V0[b]).length < 1.1 for a, b in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2])))]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=400, ring_count=260, radius=1); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.parent = n; A, B = np.array([tuple(v) for v in V0]), np.array([tuple(c) for c in C])
    def f(c): c = c / np.linalg.norm(c, axis=1)[:, None]; a = (c @ A.T).max(1); b = np.sort(c @ B.T, 1); return (a > b[:, -1]) | (b[:, -1] - b[:, -2] < .02)
    pinta(o, BLA(), NEG(), f, .035)
def casco(n):
    """Casco griego de bronce con penacho rojo."""
    m = ORO_(); P = suaviza([(.80, -.42), (.82, .0), (.80, .3), (.84, .7), (.78, 1.1), (.52, 1.48), (.001, 1.62)]); P = [q for a, b in zip(P, P[1:]) for q in (a, tuple((i + j) / 2 for i, j in zip(a, b)))] + [P[-1]]; P = [q for a, b in zip(P, P[1:]) for q in (a, tuple((i + j) / 2 for i, j in zip(a, b)))] + [P[-1]]; o = torno(P, m, n, .035, 480)
    def f(c):
        x, z = c[:, 0], c[:, 2]; d = c[:, 1] < 0; ojo = (((np.abs(x) - .36) / .25) ** 2 + ((z - .62 - .18 * (np.abs(x) - .36)) / .13) ** 2 < 1); boca = (np.abs(x) < .10 + .10 * np.clip(.1 - z, 0, .6)) & (z < .22); lado = (np.abs(x) < .2) & (np.abs(x) > .095) & (z < .60) & (z > .1); return d & (ojo | boca | lado)
    pinta(o, m, NEG(), f, .035)
    A = np.linspace(-.80, 2.0, 18); c0 = V((0, .02, .62)); fundir([tubo([tuple(c0 + V((0, math.sin(a), math.cos(a))) * R) for a in A], [w * (.55 + .45 * math.sin(math.pi * min(1, .12 +   .88 * i / 17)) ** .5) for i in range(18)]) for R, w in ((1.04, .10), (1.18, .12), (1.32, .12))], ROJ(), vox=.025, suave=5, g=.035, padre=n)
def obj(fn, yaw=0, rot=(0, 0, 0), alto=1.6, lado=6., res=1100, sol_=(52, 0, -32)):
    """Dibuja un objeto solo, con cámara de frente un poco arriba."""
    tam(res, res); n = nodo(); q = nodo(padre=None); fn(n); limpia(); n.parent = q; giro(n, rot); giro(q, (0, 0, yaw)); cel(sol_); camara(bpy.context.scene, (0, -lado * 3.4, alto + lado * .42), (0, 0, alto), 105); return ren(q)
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
    O = todos(); oro, hue = (255, 200, 66), (12, 8, 14); f = np.zeros((S, S, 3), np.float32); cx = S / 2; k = S / 1600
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
    luna = (int(cx + 215 * k), int(410 * k)); cv2.circle(f, luna, int(46 * k), (200, 240, 255), -1, cv2.LINE_AA)
    capa(f, O[0], cx - 8 * k, 500 * k, 640 * k, int(7 * k), m); xs = np.linspace(cx - R - 20, cx + R + 20, 160)
    for y0, am, c, q in ((580, 12, (255, 200, 66), .9), (640, 20, (232, 150, 40), 2.2)): mm = cv2.min(poli(S, [(x, (y0 + am * math.sin((x - cx) / (120 * k) + q)) * k) for x in xs] + [(cx + R + 20, S / 2 + 6 * k), (cx - R - 20, S / 2 + 6 * k)]), m)[..., None] / 255.; f[:] = f * (1 - mm) + np.float32(c[::-1]) * mm
    # arena de abajo y el chorro
    def ar(c, dy=0): return np.float32(c[::-1])
    mon = lambda dy, w: [(cx + x * k, (1128 + dy + 96 * (abs(x) / w) ** 1.5) * k) for x in np.linspace(-w, w, 80)] + [(cx + w * k, Y1 + 20 * k), (cx - w * k, Y1 + 20 * k)]
    poli(S, [(cx - 15 * k, 800 * k), (cx + 15 * k, 800 * k), (cx + 11 * k, 960 * k), (cx - 11 * k, 960 * k)], (255, 200, 66), f)   # la arena cae dentro de la copa
    capa(f, O[7], cx - 222 * k, 1122 * k, 196 * k, int(7 * k), m); capa(f, O[6], cx + 226 * k, 1122 * k, 204 * k, int(7 * k), m); capa(f, O[5], cx, 1052 * k, 250 * k, int(7 * k), m); cv2.ellipse(f, (int(cx), int(928 * k)), (int(74 * k), int(9 * k)), 0, 180, 360, (66, 200, 255), -1, cv2.LINE_AA)
    A_ = mon(52, 460)
    for P, c in ((A_, (255, 200, 66)), ([(x, y + 62 * k) for x, y in A_[:80]] + A_[80:], (232, 150, 40))): mm = cv2.min(poli(S, P), m)[..., None] / 255.; f[:] = f * (1 - mm) + ar(c) * mm
    for s, y0, y1 in ((-1, 500, 640),):   # brillo del vidrio
        P = [(q[0] - 46 * k * 0, q[1]) for q in vidrio(S, cx, Y0, Y1, R - 44 * k, r) if y0 * k < q[1] < y1 * k and q[0] < cx]; cv2.polylines(f, [np.int32(np.array(P) * 16)], False, (255, 255, 255), int(20 * k), cv2.LINE_AA, 4)
    cv2.polylines(f, [np.int32(np.array(G) * 16)], True, hue[::-1], int(15 * k), cv2.LINE_AA, 4)
    for (a, b_, c), P in zip(T, piezas):
        poli(S, P, (176, 100, 50), f); h = c * k; y = a * k; w = b_ * k; poli(S, [(cx - w, y), (cx + w, y), (cx + w, y + h * .34), (cx - w, y + h * .34)], (236, 150, 76), f); poli(S, [(cx + w * .62, y), (cx + w, y), (cx + w, y + h), (cx + w * .54, y + h)], (112, 60, 36), f); cv2.polylines(f, [np.int32(P)], True, hue[::-1], int(15 * k), cv2.LINE_AA)
    return f, cv2.dilate(sil, eli_(34)), O
def guarda(f, n, w=None):
    f = np.clip(f, 0, 255).astype(np.uint8); f = f if w is None else cv2.resize(f, (w, int(f.shape[0] * w / f.shape[1])), interpolation=cv2.INTER_AREA); cv2.imwrite(os.path.join(SAL, n), f); return f
def letrero(f, t, cx, y, tam_, col=BL, base=(196, 32, 40)):
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)[..., ::-1]); c = Image.new("RGBA", im.size); d = ImageDraw.Draw(c); ft = ImageFont.truetype(FA, tam_); w = d.textlength(t, font=ft); x = cx - w / 2; e = max(4, int(tam_ * .07)); s = max(3, int(tam_ * .045))
    d.text((x + s, y + s * 1.3), t, font=ft, fill=base, stroke_width=e, stroke_fill=(12, 8, 14)); d.text((x, y), t, font=ft, fill=col, stroke_width=max(2, e // 2), stroke_fill=(12, 8, 14)); c = c.transform(c.size, Image.AFFINE, (1, .12, -.12 * (y + tam_ / 2), 0, 1, 0), Image.BICUBIC); im.paste(c, (0, 0), c); f[:] = np.array(im)[..., ::-1]; return w
def banner():
    """2560x1440. Zona segura de YouTube: 1546x423 al centro (x 507-2053, y 508-932)."""
    global W, H
    global E; lg, ms, O = reloj(1600, False); lg = np.dstack([np.clip(lg, 0, 255), ms]).astype(np.uint8); E.W, E.H = 2560, 1440; W, H = 2560, 1440
    f = degradado(W, H, [(0, (8, 10, 34)), (.34, (24, 32, 84)), (.50, (72, 62, 128)), (.58, (196, 104, 96)), (.63, (255, 176, 96)), (1, (255, 176, 96))]); estrellas(f, 260, .40, 9); xs = np.linspace(-20, 2580, 300)
    def duna(y, a, l, q, c): m_ = np.zeros((H, W), np.uint8); cv2.fillPoly(m_, [np.int32([(x, y + a * math.sin(x / l + q) + a * .4 * math.sin(x / l * 2.3 + q)) for x in xs] + [(2580, H), (-20, H)])], 255, cv2.LINE_AA); a_ = m_[..., None] / 255.; f[:] = f * (1 - a_) + np.float32(c[::-1]) * a_
    duna(868, 9, 210, 1.0, (214, 134, 84)); capa(f, O[0], 180, 770, 330, 5); capa(f, O[2], 2352, 756, 226, 5); duna(884, 8, 260, .3, (196, 112, 70)); capa(f, O[1], 372, 795, 230, 5); capa(f, O[4], 2494, 650, 104, 5); capa(f, O[3], 398, 588, 184, 5)
    capa(f, O[5], 2136, 806, 138, 5); capa(f, O[6], 2222, 860, 100, 5); capa(f, O[7], 60, 846, 104, 5); duna(908, 6, 300, 2.0, (166, 88, 60)); duna(1010, 16, 330, .8, (134, 66, 54)); duna(1150, 22, 420, 2.6, (100, 48, 50)); duna(1300, 24, 380, .2, (70, 34, 44))
    capa(f, lg, 676, 720, 280, 0); letrero(f, "ZONA HISTORIA", 1436, 548, 204, (255, 205, 70)); letrero(f, "HISTORIAS REALES QUE PARECEN MENTIRA", 1436, 818, 68); vineta(f, .25); return f
def todos():
    R = []
    for q in (('piramides', 0, lambda: obj(piramides, 0, alto=1.2, lado=7)), ('templo', 0, lambda: obj(templo, -58, alto=1.6, lado=5.4)), ('castillo', 0, lambda: obj(castillo, 18, alto=2.2, lado=6.4)), ('avion', 0, lambda: obj(avion, -35, (0, -14, 0), alto=0, lado=6)), ('cohete', 0, lambda: obj(cohete, 20, (0, 14, 0), 2.2, 6)), ('copa', 0, lambda: obj(copa, 14, alto=1.35, lado=3.6)), ('balon', 0, lambda: obj(balon, 20, (15, 10, 0), 0, 2.8)), ('casco', 0, lambda: obj(casco, 28, (0, 0, 0), .7, 3.6))):
        c = f'/tmp/zh_obj_{q[0]}.npy'; import time; t0 = time.time()
        if not os.path.exists(c): np.save(c, q[2]()); print(q[0], round(time.time() - t0), 's', flush=True)
        R.append(np.load(c))
    return R
if __name__ == "__main__" and "objetos" in sys.argv:
    L = todos(); h = np.full((1100, 2200, 3), 90, np.float32)
    for i, p in enumerate(L): pegar(h[550 * (i // 4):550 * (i // 4) + 550, 550 * (i % 4):550 * (i % 4) + 550], cv2.resize(p, (550, 550), interpolation=cv2.INTER_AREA), 4)
    cv2.imwrite("/tmp/zh/obj.jpg", h)
if __name__ == "__main__" and "banner" in sys.argv:
    f = banner(); g = guarda(f, "banner.png"); cv2.imwrite(os.path.join(SAL, "banner.jpg"), g, [1, 94]); v = g.copy(); cv2.rectangle(v, (507, 508), (2053, 932), (0, 255, 0), 3); cv2.rectangle(v, (0, 508), (2560, 932), (255, 255, 0), 2); cv2.imwrite("/tmp/zh/banner.jpg", v)
if __name__ == "__main__" and "marca" in sys.argv:
    f, m, _ = reloj(1600, False); a = np.dstack([np.clip(f, 0, 255), m]).astype(np.uint8); a = cv2.resize(a, (300, 300), interpolation=cv2.INTER_AREA); cv2.imwrite(os.path.join(SAL, "marca_de_agua.png"), a)
if __name__ == "__main__" and "logo" in sys.argv:
    f, m, _ = reloj(); g = guarda(f, "foto_perfil.png", 1024); s = 700; y, x = np.mgrid[0:1024, 0:1024]; c = (np.hypot(x - 511.5, y - 511.5) < 511)[..., None]; v = np.where(c, g, 24).astype(np.uint8); h = np.full((1024, 1500, 3), 24, np.uint8); h[:, :1024] = v
    for q, yy in ((196, 60), (98, 330), (48, 500), (28, 620)): h[yy:yy + q, 1160:1160 + q] = cv2.resize(v, (q, q), interpolation=cv2.INTER_AREA)
    cv2.imwrite("/tmp/zh/logo.jpg", h)
