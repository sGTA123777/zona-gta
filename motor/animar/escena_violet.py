# Zona Historia: Violet Jessop, la que iba en los tres gemelos (Olympic, Titanic, Britannic). 16 tomas. Motor: escena_zh.py / escena_genio.py (mismos modos A/B, PRUEBA, REVISA).
import escena_genio as G, escena_zh as Z
from escena_zh import *
import humano
from humano import tubito, bola, IB, material, suave
from escena_genio import marinero, iceberg, reloj, CI, VE, DO, MAR
from estilo_zh import *
NEGRO, GRIS = ("33323f", "23222d", "12121a"), ("8d9bb0", "66748c", "3a445a"); PELV = ("5a3626", "3a2119", "1c0f0c"); BLA = ("fbf8f0", "dfe1ea", "a3a9c4")
RV = {"d-head-oval": .6, "d-head-scale-horiz-decr": .35, "d-l-cheek-volume-incr": .1, "d-r-cheek-volume-incr": .1, "d-l-cheek-bones-incr": .3, "d-r-cheek-bones-incr": .3, "d-chin-width-decr": .55, "d-l-eye-scale-incr": 3.5, "d-r-eye-scale-incr": 3.5, "d-nose-volume-decr": .35, "d-nose-width3-decr": .2, "d-mouth-scale-horiz-decr": .35}
def violet(enf=False, **k):
    """Según su foto de 1916: pelo castaño oscuro partido en medio, cejas rectas y pobladas, cara ovalada y llena. enf = uniforme de enfermera; si no, camarera."""
    return Persona(**{**dict(sexo="female", bigote=False, edad=.12, piel=("f7cda9", "dba07c", "9c614e"), pelo=PELV, estilo="vestido", falda=True, mandil=True, peto="cruz" if enf else "blanco", manguito=enf, gorro="cofia", saco=GRIS if enf else NEGRO, pan=GRIS if enf else NEGRO, rasgos=RV, ceja=.95), **k})
from barco_real import crucero, HEL
MD1, MD2 = (74, 138, 176), (18, 58, 104); BRD = (214, 236, 246); ALBA2 = [(0, (70, 92, 150)), (.62, (232, 172, 142)), (1, (246, 206, 160))]
# ---------- ayudas
def dia(hz, s=2, cielo=((58, 128, 196), (170, 212, 232))):
    f = degradado(W, H, [(0, cielo[0]), (max(.05, hz / H), cielo[1]), (1, cielo[1])]); r = np.random.default_rng(s); g = np.zeros((H, W), np.float32)
    for _ in range(7):
        x, y, e = r.integers(0, W), r.uniform(.30, .92) * hz, r.uniform(.5, 1.2)
        for k in range(6): cv2.ellipse(g, (int(x + (k - 2.5) * 62 * e), int(y - 16 * e * math.sin(k / 5 * math.pi))), (int(74 * e), int((20 + 26 * math.sin(k / 5 * math.pi)) * e)), 0, 0, 360, 1, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(g, (0, 0), 3)[..., None] * .75; return f * (1 - g) + np.float32((250, 246, 240)) * g
def fijo_capa(fn, cada):
    """Guarda el dibujo de lo que casi no se mueve y lo repite unos cuadros: la multitud no se vuelve a calcular 24 veces por segundo."""
    m = {}
    def g(t, *a):
        k = int(t * FPS / cada + 1e-6)
        if m.get("k") != k: m["k"], m["v"] = k, fn(k * cada / FPS, *a)
        return m["v"]
    return g
def pende(o, p, P, eje=(0, 0, 1), giro_=0.):
    """Cuelga un objeto de la persona, en sus propias coordenadas, con su eje largo (Z) hacia 'eje'."""
    o.parent = p.n; o.matrix_basis = Mx.Translation(V(P)) @ V(eje).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Mx.Rotation(math.radians(giro_), 4, 'Z')
def cepillo():
    """Cepillo de dientes de la época: mango de hueso y cerdas."""
    n = nodo(); hu = tono("f3e7c8", "cdb98f", "8a744f"); fundir([tubo([(0, 0, -.085), (0, 0, -.03), (0, 0, .045), (0, 0, .105)], [.0085, .0075, .006, .0078])], hu, .0035, 2, .0022, n); J.bloque((0, -.012, .082), (.0065, .010, .021), tono("fdfaf0", "dcd8cc", "a39f98"), n, .0018, bis=.002); return n
def bebe():
    """Bebé envuelto en su cobija, acostado sobre el eje X (cabeza hacia +X)."""
    n = nodo(); co = tono("f4e6c4", "d2bd92", "94805c"); pi = tono("f9cfae", "dda27e", "a06a54"); fundir([eli((-.10, 0, 0), (.20, .092, .088)), eli((.075, 0, .004), (.105, .088, .086))], co, .010, 5, .0035, n); solo(eli((.135, 0, .012), (.074, .072, .074)), co, .003, n); solo(eli((.150, -.016, .020), (.060, .064, .062)), pi, .0022, n)
    for y, x in ((.0, .172), (.0, .128)): solo(eli((x, -.078, .030), (.0085, .003, .0026)), plano("2a1712"), 0, n)
    solo(eli((.150, -.082, .014), (.0075, .006, .006)), pi, 0, n); solo(eli((.150, -.077, -.004), (.009, .003, .0032)), plano("a8453f"), 0, n)
    for x in (.118, .182): solo(eli((x, -.070, .008), (.010, .0045, .007)), plano("f0a08c"), 0, n)
    n["bebe"] = 1
    return n
def maleta():
    n = nodo(); cu = tono("9a5f34", "744325", "40231a"); J.bloque((0, 0, -.22), (.075, .24, .155), cu, n, .005, bis=.03)
    for y in (-.13, .13): J.bloque((0, y, -.22), (.079, .016, .158), tono("5f3a22", "442818", "26140f"), n, .002, bis=.004)
    fundir([tubo([(0, -.07, -.07), (0, -.06, -.012), (0, .06, -.012), (0, .07, -.07)], [.010] * 4)], tono("4a2d1c", "332015", "1c100c"), .005, 2, .002, n); return n
AB = dict(ci=(-.9, .15, -.6), cd=(.9, .15, -.6))
def abraza(p, z=1.06, **k):
    """Brazos cerrados sobre el bebé, que queda en (0, -.225, z)."""
    a, da = agarre("i", (.03, -.335, z - .045), (1, -.10, .10), (0, .1, 1), .012); b, db = agarre("d", (-.06, -.345, z - .005), (-1, -.10, .16), (0, .1, 1), .012); return dict(mi=a, di=da, md=b, dd=db, puno=(.22, .22), **AB, **k)
def tarjeta_real(f, c, an, g, u): return tarjeta(f, FOTO[60:470, 60:400], c, an, g, u)
FOTO = cv2.imread(os.path.join(AQUI, "refs_zh/violet.jpg")) if os.path.exists(os.path.join(AQUI, "refs_zh/violet.jpg")) else np.zeros((500, 420, 3), np.uint8)
def sello(f, c, r, u, col=(60, 70, 235)):
    """Tache rojo que cae de golpe."""
    if u <= 0: return f
    k = 1 + 1.2 * (1 - ss(u)); r = r * k; x, y = c
    for co, g in (((20, 14, 16), 58), (tuple(float(q) for q in col), 38)):
        for s in (-1, 1): cv2.line(f, (int(x - r), int(y - s * r)), (int(x + r), int(y + s * r)), co, int(g * k), cv2.LINE_AA)
    return f
# ---------- tomas
def mar_dia(pos, mira, lente, giro_=0):
    camara(bpy.context.scene, pos, mira, lente, giro_); wl = horizonte(); return wl, mar(dia(wl), wl, MD1, MD2)
def retrato(modo):
    fin = modo == "fin"; n = nodo(); titanic(n); limpia(); cel((50, 0, -40)); camara(bpy.context.scene, (0, -30, 3.6), (0, 0, 1.4), 38); giro(n, (0, 0, -22)); n.location = (1.2, 0, -.15); wl = horizonte(); wa = int(px((0, -3, 0))[1]); BA = ren(n); base = mar(dia(wl), wl, MD1, MD2); escena(W, H, MU); p = violet(); c = cepillo(); limpia(); cel((54, 0, 38)); camara(bpy.context.scene, (.08, -1.85, 1.48), (0, 0, 1.50), 56); vigila(dict(violet=p))
    def cuadro(u, t, D):
        f = base.copy(); brillos(f, wa, 90, 4, BRD, t); q = cv2.warpAffine(BA, np.float32([[1, 0, -40 + 26 * t], [0, 1, 0]]), (W, H)); reflejo(f, q, wa, .4, t); q[wa:, :, 3] = 0; pegar(f, q, 2)
        h = ss(u, .0, .22) if fin else 0; a, d_ = agarre("d", (.125, -.31, 1.325 + .012 * math.sin(t * 9)), (-.35, .25, .75), (.25, -.05, 1)); kw = dict(md=tuple(V((.27, -.06, .88)) * (1 - h) + V(a) * h), dd=d_ if h > .5 else None, cd=(.8, .2, -.8), puno=(.35, .85)) if fin else {}
        p.pose(yaw=5, cab=(1, 0, -6 + 3 * math.sin(t * 1.5)), ojos=(0, 0), cejas=.12 if fin else .25, boca=.10 if fin else .03, parp=parpadea(t, 2.6, .9), expr={"mouth-corner-puller": .65 if fin else .45, **({"eyebrows-left-up": .7, "eyebrows-left-extern-up": .5} if fin else {})}, **kw)
        if h > .02: pende(c, p, p_mano(p, "l"), V(d_[1]) - V(d_[0]) * V(d_[0]).dot(V(d_[1])), 200)
        else: c.parent = None; c.location = (0, 90, 0)
        pegar(f, ren(p.n), 5); f = cam2d(f, 1.0 + .07 * u); vineta(f, .36)
        if fin: return letra(letra(f, "¿TE SUBIRÍAS", 120, 118, BL, u * 9 + .2), "CON ELLA?", 254, 136, AM, (u - .2) * 8)
        return letra(letra(f, "SE SUBIÓ A", 120, 112, BL, u * 14 + .6), "3 BARCOS GEMELOS", 252, 104, AM, u * 14 + .1)
    return cuadro
def p_mano(p, L):
    """Centro del puño en coordenadas de la persona."""
    M = p.M["hand_" + L]; w = p.J[f"hand_{L}.head"]; k = p.J[f"middle_01_{L}.head"]; d = (k - w).normalized(); th = (p.J[f"thumb_01_{L}.tail"] - p.J[f"pinky_01_{L}.head"]).normalized(); th = (th - d * th.dot(d)).normalized(); pal = d.cross(th) * (1 if L == "l" else -1); return M @ (w + d * PALMA + pal * .022)
def tres():
    """Los tres gemelos de perfil, uno sobre otro, y un tache por choque."""
    I_ = []
    for hos in (False, True): escena(W, H, 4); n = nodo(); titanic(n, hospital=hos); limpia(); cel((48, 0, -30)); camara(bpy.context.scene, (0, -40, 3.0), (0, 0, 1.6), 58); I_.append(ren(n)); wl0 = int(px((0, -1, 0))[1])
    vigila({}); cx = [(560, "OLYMPIC", 0), (900, "TITANIC", 0), (1240, "BRITANNIC", 1)]; fo = degradado(W, H, [(0, (44, 112, 178)), (1, (12, 44, 88))])
    def cuadro(u, t, D):
        e = (u - CORTES[0][1][0]) * D; f = fo.copy()
        for i, (y, nom, k) in enumerate(cx):
            q = cv2.warpAffine(I_[k], np.float32([[.98, 0, 11 + 10 * math.sin(t + i)], [0, .98, y - wl0 * .98]]), (W, H)); reflejo(f, q, y, .35, t); q[y:, :, 3] = 0; pegar(f, q, 3); cv2.line(f, (0, y), (W, y), (232, 214, 190), 3, cv2.LINE_AA)
        for i, (y, nom, k) in enumerate(cx): f = letra(f, nom, y + 6, 60, BL, 1)
        for i, (y, nom, k) in enumerate(cx): f = sello(f, (540, y - 104), 74, (e - .28 - .30 * i) * 9)
        s = sum(math.exp(-11 * max(0, e - .36 - .30 * i)) * (e > .36 + .30 * i) for i in range(3)); f = cam2d(f, 1.04, *temblor(t, 20 * s)); vineta(f, .35); return letra(f, "LOS 3 CHOCARON", 112, 122, RO, (e - .1) * 7)
    return cuadro
def pasillo():
    """Camina hacia la cámara con la charola del té."""
    n = nodo(); bl, ma = tono("f1ead9", "cdc4b8", "8a8494"), tono(*MAD); J.bloque((0, 4, -.03), (1.3, 9, .03), tono("a8483f", "7f3034", "481c26"), n, 0); J.bloque((-1.3, 4, 1.4), (.06, 9, 1.5), bl, n, .008); J.bloque((1.3, 4, 1.4), (.06, 9, 1.5), bl, n, .008); J.bloque((0, 12, 1.4), (1.4, .1, 1.5), bl, n, .008); J.bloque((0, 4, 2.8), (1.4, 9, .05), bl, n, .008).visible_shadow = False
    for i in range(7): solo(eli((0, -.4 + i * 1.8, 2.68), (.12, .12, .07)), plano("fff0c0"), .008, n); [(J.bloque((s * 1.23, .5 + i * 1.8, 1.02), (.02, .42, 1.0), ma, n, .008), solo(eli((s * 1.19, .2 + i * 1.8, 1.0), (.03, .03, .03)), tono("e8bd62", "b98a3a", "6f4c20"), .003, n)) for s in (-1, 1)]
    p = violet(); b = nodo(); pl = tono("d7dbe4", "a9b0c0", "6c7388"); po = tono("fbf8f0", "dfe1ea", "a3a9c4"); J.bloque((0, 0, 0), (.24, .155, .008), pl, b, .003, bis=.02); fundir([eli((-.06, 0, .075), (.062, .062, .058)), tubo([(-.115, 0, .07), (-.155, 0, .10), (-.165, 0, .125)], [.016, .012, .010]), tubo([(-.005, 0, .10), (.03, 0, .085), (.0, 0, .045)], [.008] * 3), eli((-.06, 0, .142), (.014, .014, .014))], po, .006, 3, .003, b); solo([cap((.12, -.02, .012), (.12, -.02, .055), .026, .036)[0]], po, .003, b); limpia(); cel((45, 0, -25)); camara(bpy.context.scene, (.30, -3.3, 1.42), (0, 0, 1.18), 36, -3); fijo = ren(n); vigila(dict(violet=p), dict(pasillo=n, charola=b), {("violet", "charola"): .03})
    def cuadro(u, t, D):
        f = np.full((H, W, 3), 90, np.float32); pegar(f, fijo, 0); y = 2.6 - t * 1.12; Q_ = MR.cuerpo(p, 'caminar2', t, 0, 1.12 / MR.vel('caminar2', p)); C = V((Q_['cad'][0], -.46, 1.03 + .5 * Q_['cad'][2])); kw = {}
        for L, s_ in (("i", -1), ("d", 1)): w, d_ = agarre(L, C + V((s_ * .19, .03, -.012)), (0, -1, 0), (s_, 0, 0), -.004); kw["m" + L], kw["d" + L] = w, d_
        p.pose(**{**Q_, **dict(pos=(.1, y, 0), cad=(Q_['cad'][0], 0, Q_['cad'][2]), tr=(0, Q_['tr'][1] * .4, 0), cejas=.15, cab=(2, 0, 5 * math.sin(t * 2)), parp=parpadea(t, 2.2, .5), ci=(-.5, .7, -.7), cd=(.5, .7, -.7), puno=(.18, .18), expr={"mouth-corner-puller": .7}), **kw}); b.location = V((.1, y, 0)) + C
        pegar(f, ren(p.n, b), 4); f = cam2d(f, 1.05 + .04 * u, 0, 5 * math.sin(t * 8), g=-1.2); vineta(f, .4); f = tarjeta_real(f, (825, 640), 250, 6, (u - .30) * 7); f = letra(f, "FOTO REAL", 846, 50, BL, (u - .42) * 7, 825) if u > .42 else f; return letra(letra(f, "VIOLET JESSOP", 112, 118, AM, (u - .04) * 9), "CAMARERA", 246, 88, BL, (u - .5) * 8)
    return cuadro
def olympic(modo):
    """El crucero Hawke embiste al Olympic por el costado de atrás; luego, los dos hoyos de cerca."""
    n = nodo(); titanic(n, luces=False); limpia(); cel((48, 0, -34)); a = nodo(); n.parent = a; giro(a, (0, 0, 14)); a.location = (0, 0, -.15)
    if modo == "hoyos":
        for x, z, r in ((-5.75, .66, .30), (-5.35, .28, .22)):
            pts = []; R_ = random.Random(3 + int(r * 100))
            for k in range(14): an_ = k / 14 * 2 * math.pi; q = r * (1.15 if k % 2 else .72) * R_.uniform(.85, 1.15); pts.append((x + q * math.cos(an_) * .8, -1.075, z + q * math.sin(an_)))
            malla(pts, [tuple(range(14))], plano("07070d"), 0, n); malla([(x + (p_[0] - x) * 1.22, -1.068, z + (p_[2] - z) * 1.22) for p_ in pts], [tuple(range(14))], tono("8b929e", "636b7c", "343a4c"), 0, n)
        limpia(); camara(bpy.context.scene, (-7.4, -13.5, 2.0), (-5.45, 0, .05), 88)
    else: h = nodo(); crucero(h); limpia(); camara(bpy.context.scene, (-7.5, -30, 7.0), (-6.3, 0, 1.1), 50)
    wl = horizonte(); base = mar(dia(wl, 5), wl, MD1, MD2); vigila({}); ay = int(px(a.matrix_world @ V((-5.6, -1.1, .15)))[1])
    def cuadro(u, t, D):
        f = base.copy(); brillos(f, wl, 120, 4, BRD, t); tr = 0
        if modo == "choca":
            k = min(1, u / .54); g = ss(u, .54, .68); gx = 1.0 * (1 - k * k); giro(h, (0, 0, 52 - 8 * g)); h.location = (-7.95 - 4.2 * gx - .3 * g, -5.75 - 5.4 * gx - .3 * g, -.22); giro(a, (3.5 * g * math.exp(-2 * max(0, u - .58)), 0, 14)); A, B = ren(a), ren(h)
            for q, P in ((A, a.matrix_world @ V((0, -1.1, .15))), (B, h.matrix_world @ V((0, -.7, .42)))):
                y = int(px(P)[1]); reflejo(f, q, y, .34, t); c = q.copy(); x = np.arange(W)[None]; mk = np.clip((y + 5 * np.sin(x / 40 + t * 2) - np.arange(H)[:, None]) / 5 + .5, 0, 1); c[..., 3] = (c[..., 3] * mk).astype(np.uint8); pegar(f, c, 3)
            if u > .54:
                X, Y = px((-5.2, -2.6, .5)); r = random.Random(5); e = (u - .54) * D
                for j in range(40): an_ = r.uniform(-2.9, -.25); v = r.uniform(180, 820); xx, yy = X + math.cos(an_) * v * e, Y + math.sin(an_) * v * e + 900 * e * e; s = r.uniform(16, 58) * max(0, 1 - e * .7); cv2.fillPoly(f, [np.int32([(xx + s * math.cos(b_ + e * 6), yy + s * math.sin(b_ + e * 6)) for b_ in (0, 1.9, 3.7)])], ((120, 104, 92), (238, 232, 226), (60, 48, 44))[j % 3], cv2.LINE_AA)
            tr = 26 * (u > .54) * math.exp(-5 * max(0, u - .54)); f = cam2d(f, 1.03 + .08 * u, *temblor(t, tr), c=(430, 900)); vineta(f, .36); f = letra(letra(f, "BARCO 1", 112, 96, BL, u * 14 + .2), "OLYMPIC", 226, 138, AM, (u - .24) * 10); return letra(f, "1911", 392, 80, BL, (u - .34) * 8)
        q = ren(a); reflejo(f, q, ay, .34, t); q[ay:, :, 3] = 0; pegar(f, q, 3); f = cam2d(f, 1.02 + .10 * (u - .5)); vineta(f, .4); return letra(f, "2 HOYOS", 130, 150, RO, (u - CORTES[2][1][0] - .03) * 9)
    return cuadro
def muelle(modo):
    """En el muelle, frente a la proa del barco siguiente, con su maleta."""
    n = nodo(); neg = tono("2f364e", "1d2136", "0f111d"); bla = tono("eee6d6", "b3b7cc", "656c94"); P, F = [], []; N = 26
    for i in range(N + 1):   # proa: el casco se abre hacia arriba y hacia la derecha
        u = i / N; x = -1.35 + 9.5 * u; 
        for z in (-3, 0, 2.2, 4.4): k = max(0, u) ** .62; P.append((x - .10 * z, 7.4 - (4.3 + .10 * z) * k, z))
    for i in range(N): F += [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for j in range(3)]
    malla(P, F, neg, 0, n); malla([(a - .1 * dz, b - .01, c + dz) for a, b, c in P[3::4] for dz in (0, .62)], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(N)], bla, 0, n); malla([(a, b - .03, c + dz) for a, b, c in P[3::4] for dz in (-.05, .02)], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(N)], plano("dcae5a"), 0, n)
    tablas(n, -4, 4, -2.6, 2.6); J.bloque((0, 2.7, -.10), (4.2, .12, .16), tono(*MAD), n, .010)
    for x in (-2.6, 2.7): solo([cap((x, 2.35, 0), (x, 2.35, .42), .13, .11)[0]], tono(*NEG), .008, n); solo(eli((x, 2.35, .46), (.17, .17, .08)), tono(*NEG), .008, n)
    if modo == "titanic":
        bpy.ops.object.text_add(location=(1.02, 5.12, 3.42), rotation=(math.radians(90), 0, math.radians(-25))); o = bpy.context.object; o.data.body = "TITANIC"; o.data.size = .60; o.data.align_x = 'CENTER'; o.data.extrude = .01; o.data.space_character = 1.15; o.data.materials.append(plano("e8bd62")); o.visible_shadow = False; o.parent = n
    p = violet(gorro=None if modo != "titanic" else "cofia"); m = maleta(); limpia(); cel((50, 0, -32)); camara(bpy.context.scene, (-.25, -4.6, 1.25), (.05, 0, 1.52), 33); wl = horizonte(); base = mar(dia(wl, 8), wl, MD1, MD2); fijo = ren(n); vigila(dict(violet=p), dict(muelle=n))
    U0 = CORTES[3][1][0] if modo == "titanic" else 0.
    def cuadro(u, t, D):
        e = (u - U0) * D; f = base.copy(); brillos(f, wl, 60, 4, BRD, t); pegar(f, fijo, 0); v = 1.05; Q_ = MR.cuerpo(p, 'caminar2', t, 0, v / MR.vel('caminar2', p)); an_ = 0
        if modo == "titanic": x0 = -1.35; pa = .96; x = x0 + v * min(e, pa); an_ = e >= pa; yw = K(e, (pa - .1, 86), (pa + .35, 142))
        elif modo == "vuelve": x = -1.34 + v * e; yw = 86
        else: ts = max(0, D - 2.55); x = -.52 + .74 * max(0, e - ts); yw = K(e, (ts - .22, 14), (ts + .10, 86)); duda = ss(e, .25, .55) * (1 - ss(e, ts - .35, ts - .05))
        w, d_ = agarre("d", (.27, -.02 + (0 if an_ else .05 * math.sin(t * 6)), .70), (0, 0, -1), (0, -1, 0)); kw = dict(md=w, dd=d_, puno=(.35, .88), cd=(.5, .6, -.4))
        if modo == "otra" and e < ts:   # ¿y qué hizo después? se encoge de hombros
            p.pose(pos=(x, 0, 0), yaw=yw, cab=(-3 * duda, 7 * duda, -8 * duda), cejas=.15 + .5 * duda, boca=.03, parp=parpadea(t, 2.4, .8), mi=tuple(V((-.27, -.04, .84)) * (1 - duda) + V((-.44, -.28, 1.16)) * duda), di=((-.65, -.75, .1), (-.75, .65, .2)) if duda > .5 else None, ci=(-.7, .4, -.6), expr={"mouth-corner-puller": .35 + .3 * duda}, **{**kw, "puno": (.14, .88)})
        elif an_: q = ss(e, pa, pa + .3); p.pose(pos=(x, 0, 0), yaw=yw, cab=(-16 * q, 0, 10), cejas=.5 * q, boca=.25 * q, parp=parpadea(t, 2.4), **kw)
        else: p.pose(**{**Q_, **dict(pos=(x, 0, 0), yaw=yw, cejas=.1, cab=(0, 0, K(e, (.5, -20), (1.1, -52)) if modo != "titanic" else -10), parp=parpadea(t, 2.2, .7), expr={"mouth-corner-puller": .9 if modo == "otra" else .4}), **kw})
        pende(m, p, V(p_mano(p, "l")), (0, 0, 1)); pegar(f, ren(p.n), 4); f = cam2d(f, 1.03 + .05 * (u - U0)); vineta(f, .36)
        if modo == "titanic": return letra(letra(f, "BARCO 2", 112, 96, BL, e * 7 + .1), "TITANIC", 226, 138, AM, (e - .55) * 6)
        if modo == "vuelve": return letra(f, "VUELVE AL MAR", 130, 124, AM, (e - 1.30) * 7)
        e = e - ts + .75; an2 = int(1920 + 30 * ss(e, 1.0, 2.6)); return letra(letra(f, "¡A OTRO BARCO!", 118, 116, AM, (e - .95) * 7), str(an2), 252, 110, BL, (e - 1.1) * 7)
    return cuadro
def alivio():
    n = nodo(); J.bloque((0, 2.2, 1.4), (4, .05, 3), tono(*BLC), n, 0); [J.bloque((x, 2.14, 1.62), (.30, .02, .34), plano("bfe3f2"), n, .01) for x in (-1.5, -.5, .5, 1.5)]
    p = violet(); limpia(); cel((54, 0, 38)); camara(bpy.context.scene, (.08, -1.95, 1.48), (0, 0, 1.40), 54); fo = cv2.GaussianBlur(pegar(np.full((H, W, 3), 160, np.float32), ren(n), 0), (0, 0), 12); vigila(dict(violet=p))
    def cuadro(u, t, D):
        e = u * D; f = fo.copy(); h = ss(e, .10, .40); q = ss(e, .55, 1.0); a, d_ = agarre("i", (.02 - .09 * q, -.150, 1.625), (.85, .10, .35), (0, .25, 1), .012); p.pose(yaw=6, tr=(-3 * q, 0, 0), cab=(4 - 10 * q, 0, 5), cejas=.55 - .4 * q, boca=.05 + .22 * q, parp=1. if .5 < e < 1.0 else 0., mi=tuple(V((-.27, -.10, .9)) * (1 - h) + V(a) * h), di=d_ if h > .5 else None, ci=(-.9, .1, -.4), puno=(.16, .35), expr={"mouth-corner-puller": .5 * q}); pegar(f, ren(p.n), 5); f = cam2d(f, 1.02 + .06 * u); vineta(f, .4); return letra(f, "0 MUERTOS", 130, 136, VE, (e - .12) * 7)
    return cuadro
def pasajeros(ks, det=0, chal=True): return [extra(k, chaleco=chal, det=det) for k in ks]
def sienta(e, x, y, dz, t, f=0., **k): zt = e.J["foot_l.head"].z; e.pose(**{**dict(pos=(x, y, -.13 + dz), cad=(0, .05, -.50), pi=(-.07, -.34, zt), pd=(.07, -.34, zt), ri=(-.2, -1, .5), rd=(.2, -1, .5), mi=(-.15, -.36, .73), md=(.15, -.36, .73), cab=(0, 0, 10 * math.sin(t * .8 + f)), cejas=.9, parp=parpadea(t, 2.9, f)), **k})
def tripula(L, LX, LY, FI, XS, G, ocupado=(), salto=1):
    """Llena las bancas con copias de unas cuantas personas."""
    AN = lambda y: max(.05, 1 - abs((y - LY) / 4.55) ** 2.6) * 1.385 - .30; PL = [(x, y) for y in FI for x in XS if abs(x) <= AN(y) and (x, y) not in ocupado]; R = random.Random(4); C = []
    for e, q in zip(G, PL): e.off = q
    bpy.context.view_layer.update()
    for i, q in enumerate(PL[len(G):]):
        e = G[(i * 3 + 1) % len(G)]; c = nodo(); [(bpy.context.scene.collection.objects.link(o2), setattr(o2, "parent", c)) for o in [o for o in bpy.data.objects if o.parent == e.n] for o2 in [o.copy()]]; C.append((e, c, q[0] - e.off[0] + R.uniform(-.04, .04), q[1] - e.off[1], R.uniform(-8, 8)))
    return C
def acomoda(G, C, LX, dz, t, **k):
    for i, e in enumerate(G): sienta(e, LX + e.off[0], e.off[1], dz, t, i * 1.7, **k)
    for e, c, dx, dy, g in C: c.location = e.n.location + V((dx, dy, 0)); c.rotation_euler = (0, 0, math.radians(g))
def entrega():
    """El bote ya va bajando y el oficial le pone un bebé en los brazos."""
    LX, LY, LZ = 1.90, 2.35, -.16; n = set_botes(bx=LX); L = nodo((LX, LY, LZ)); FI = [-1.50, -.88, -.26, .36, .98, 1.60, 2.22, 2.84, 3.46]; lancha(L, 4.55, 1.385, .74, [y - LY + .10 for y in FI]); p = violet(); b = bebe(); of = marinero(0); G = pasajeros((2, 4, 6, 8)); limpia(); C = tripula(L, LX, LY, FI[4:], (-1., -.5, 0., .5, 1.), G, ocupado=((-.5, FI[4]),)); C2 = [cuerda(.016)]; cel((50, 0, -35)); camara(bpy.context.scene, (.42, -4.0, 1.86), (.72, 0, .66), 38, -2); hz = horizonte(); fijo = ren(n); base = mar(noche(hz, 4), hz, MA, MB); HX, HY = LX - .44, .42; vigila(dict(violet=p, oficial=of, **{f"dama{i}": e for i, e in enumerate(G)}), dict(cubierta=n, bote=L)); U0 = CORTES[4][1][0]
    def fondo_(t2, dz): acomoda(G, C, LX, LZ - .28 + dz, t2); L.location.z = LZ + dz; liga(C2[0], (LX, 3.4, LZ + dz + .12), (LX - .03, 3.4, 2.37)); return ren(L, C2[0], *[e.n for e in G], *[c for _, c, *_ in C])
    capa = fijo_capa(fondo_, 3)
    def cuadro(u, t, D):
        e = (u - U0) * D; T_ = (1 - U0) * D; f = base.copy(); brillos(f, hz, 50, 3, t=t); dz = -.16 * ss(e, 0, T_); dz = round(dz / .01) * .01; zb = LZ - .28 + dz - .13
        q0 = e / T_; s1, g1, g2, so = ss(q0, .36, .60), ss(q0, .42, .66), ss(q0, .75, .94), ss(q0, .82, .98); yw = 66; R = Mx.Rotation(math.radians(yw), 3, 'Z'); PO = V((.20, .46, 0)); pv = V((HX, HY, zb))
        # de mano a mano: el bebé viaja en las manos del oficial hasta M, ahí ya lo tienen los dos, y luego baja en las manos de ella
        A0 = PO + R @ V((-.02, -.34, 1.16)); M_ = V((HX - .47, HY - .22, zb + 1.13)); B = pv + V((0, -.235, 1.085 - .50)); P = (A0 * (1 - g1) + M_ * g1) if g2 <= 0 else M_ * (1 - g2) + B * g2 + V((0, -.05, .03)) * math.sin(math.pi * g2)
        ang = -24 * (1 - g2); eje = Mx.Rotation(math.radians(ang), 3, 'Z') @ V((1, 0, 0)); ho = g1 * (1 - .75 * so); lo = R.transposed() @ (P - PO); eo = R.transposed() @ eje
        def bajo(L_, c_, ej, lado, dr, k): return agarre(L_, c_ + ej * lado * .13 + V((0, 0, -.095)) + V(dr) * k, dr, tuple(ej * lado * (1 if L_ else 1) + V((0, 0, .2))), .0)
        if so <= 0: m1, d1 = bajo("i", lo, eo, 1 if eo.x < 0 else -1, (0, -1, .10), -.03); m2, d2 = bajo("d", lo, eo, -1 if eo.x < 0 else 1, (0, -1, .10), -.03); cuadro.fin = (m1, d1, m2, d2)
        else:
            if not hasattr(cuadro, "fin"): lo2 = R.transposed() @ (M_ - PO); m1, d1 = bajo("i", lo2, eo, 1 if eo.x < 0 else -1, (0, -1, .10), -.03); m2, d2 = bajo("d", lo2, eo, -1 if eo.x < 0 else 1, (0, -1, .10), -.03); cuadro.fin = (m1, d1, m2, d2)
            m1, d1, m2, d2 = cuadro.fin; m1 = tuple(V(m1) * (1 - so) + V((-.22, -.48, .98)) * so); m2 = tuple(V(m2) * (1 - so) + V((.22, -.48, .98)) * so)
        of.pose(pos=tuple(PO), yaw=yw, tr=(6 + 46 * ho, 0, 0), cad=(0, .16 * ho, -.36 * ho), cab=(4 - 14 * ho, 0, 0), cejas=.5, boca=.15 + .25 * abs(math.sin(t * 9)) * (q0 < .62), parp=parpadea(t, 2.8), mi=m1, di=d1 if so < .5 else None, md=m2, dd=d2 if so < .5 else None, ci=(-.8, .3, -.4), cd=(.8, .3, -.4), puno=(.14, .14))
        cp = (P if g2 > 0 else M_) - pv; k = ss(g2, .55, 1.0); hi, ddi = bajo("i", cp, eje, -.75, (0, -1, .25), -.02); hd, ddd = bajo("d", cp, eje, .75, (0, -1, .25), -.02); ab = abraza(p, 1.085 - .50); r_ = V((-.15, -.36, .73)); r2 = V((.15, -.36, .73))
        base_ = dict(tr=(10 * s1 * (1 - g2), 0, -14 * s1 * (1 - g2)), cab=(-16 * s1 * (1 - g2) + 9 * g2, 0, -40 * s1 * (1 - g2)), cejas=1.25, boca=.10 + .35 * s1 * (1 - .7 * g2), puno=(.14, .14), ci=(-.8, .2, -.6), cd=(.8, .2, -.6))
        base_.update(mi=tuple((r_ * (1 - s1) + V(hi) * s1) * (1 - k) + V(ab["mi"]) * k), md=tuple((r2 * (1 - s1) + V(hd) * s1) * (1 - k) + V(ab["md"]) * k), di=(ab["di"] if k > .5 else ddi if s1 > .5 else None), dd=(ab["dd"] if k > .5 else ddd if s1 > .5 else None))
        sienta(p, HX, HY, LZ - .28 + dz, t, **base_); b.parent = None; b.matrix_basis = Mx.Translation(P) @ Mx.Rotation(math.radians(ang), 4, 'Z') @ Mx.Rotation(math.radians(-10 * g2), 4, 'Y')
        pegar(f, fijo, 0); pegar(f, capa(t, dz), 4); [setattr(o, 'is_holdout', True) for o in L.children]; w = ren(p.n, of.n, b, L); [setattr(o, 'is_holdout', False) for o in L.children]; pegar(f, w, 4); f = cam2d(f, 1.02 + .10 * ss(e, .8, T_), *temblor(t, 1.5), c=(600, 900)); vineta(f, .4); return letra(letra(f, "¡LE DEJAN", 118, 112, BL, (q0 - .66) * 24), "UN BEBÉ!", 246, 146, AM, (q0 - .73) * 24)
    return cuadro
def hielo_t():
    fn = G.mundo("choque"); U1 = CORTES[4][1][0]
    def cuadro(u, t, D): Z.letra = G.letra = lambda f, *a, **k: f; f = fn(min(1, .5 + .5 * u / U1), t, D); Z.letra = G.letra = L0_; return letra(f, "1912", 130, 130, BL, u * 20)
    return cuadro
L0_ = Z.letra
def noche_bote():
    """Toda la noche con el bebé en brazos; atrás se hunde el Titanic."""
    n = nodo(); titanic(n); m = nodo(); n.parent = m; limpia(); cel((52, 0, -32)); camara(bpy.context.scene, (0, -34, 2.6), (0, 0, 2.2), 46); hz = horizonte(); base = noche(hz, 6); giro(m, (0, 0, -32)); B_ = []
    for a, z in ((11, -1.0), (14, -1.35), (17, -1.75), (20, -2.2)): n.matrix_basis = Mx.Translation((1.2, 0, z)) @ Mx.Rotation(math.radians(a), 4, 'Y'); B_.append(ren(m))
    wa0 = int(px((0, -2, 0))[1]); wa = wa_ = 700; base = noche(wa, 6); escena(W, H, MU); LX, LY = 0., 1.9; L = nodo((LX, LY, 0)); FI = [.36, .98, 1.60, 2.22, 2.84, 3.46]; lancha(L, 4.55, 1.385, .74, [y - LY + .10 for y in FI]); p = violet(); b = bebe(); G_ = pasajeros((2, 4, 1, 8)); limpia(); C = tripula(L, LX, LY, FI[1:3], (-1., -.5, .5, 1.), G_); cel((52, 0, -36)); camara(bpy.context.scene, (.06, -2.95, .92), (.02, 0, .40), 38); vigila(dict(violet=p, **{f"pasajero{i}": e for i, e in enumerate(G_)}), dict(bote=L)); Aw = int(yz(1500))
    capa = fijo_capa(lambda t2: (acomoda(G_, C, LX, -.28, t2), ren(L, *[e.n for e in G_], *[c for _, c, *_ in C]))[1], 4)
    def cuadro(u, t, D):
        f = base.copy(); k = min(3, u * 3.999); i = int(k); q = cam2d(B_[i].astype(np.float32), 1.0, 0, 7 * (k - i)); q = np.clip(q, 0, 255).astype(np.uint8); q = cv2.warpAffine(q, np.float32([[.92, 0, 34], [0, .92, wa_ - wa0 * .92]]), (W, H)); mar(f, wa, MA, MB); reflejo(f, q, wa, .4, t); q[wa:, :, 3] = 0; halo(f, (500, wa - 130), 210, (255, 190, 100), .13); pegar(f, q, 2); brillos(f, wa, 90, 6, t=t); f = cv2.GaussianBlur(f, (0, 0), 1.6); g = 6 * math.sin(t * 1.3)
        a = math.sin(t * 2.2); sienta(p, 0, .36, -.28, t, **{**abraza(p, .615), **dict(cab=(11, 0, 9 + 3 * a), tr=(5 + 1.5 * a, 3 * a, 0), ojos=(.1, -.6), cejas=1.15, boca=.03, parp=parpadea(t, 2.7, 1.2), expr={"mouth-corner-puller": .35})}); pende(b, p, p.M["spine_03"] @ V((.045, -.245, 1.115)), (0, 0, 1)); b.matrix_basis = p.M["spine_03"] @ Mx.Translation((.045, -.245, 1.115)) @ Mx.Rotation(math.radians(-10), 4, 'Y') 
        w = cv2.warpAffine(capa(t), np.float32([[1, 0, 0], [0, 1, g]]), (W, H)); pegar(f, w, 4, tinte=(1.0, .90, .82)); v = cv2.warpAffine(ren(p.n), np.float32([[1, 0, 0], [0, 1, g]]), (W, H)); pegar(f, v, 5); f = cam2d(f, 1.0 + .13 * u, c=(540, 980)); vineta(f, .45); f = letra(f, "LO CUENTA EN SUS MEMORIAS", 392, 46, BL, (u - .55) * 7); return letra(letra(f, "NO ES SUYO", 118, 122, BL, (u - .02) * 8), "Y NO LO SUELTA", 256, 100, AM, (u - .34) * 7)
    return cuadro
def arrebata():
    """En la cubierta del barco de rescate, al amanecer."""
    n = nodo(); bl = tono(*BLC); tablas(n, -4, 4, -2.6, 3.2); [J.bloque((i * 1.05, 2.9, .55), (.022, .022, .55), bl, n, .005) for i in range(-4, 5)]; [solo([cap((-4.6, 2.9, z), (4.6, 2.9, z), .016)[0]], bl, .004, n) for z in (.32, .62, .9)]; solo([cap((-4.6, 2.9, 1.12), (4.6, 2.9, 1.12), .036)[0]], tono(*MAD), .005, n)
    p = violet(); b = bebe(); m = extra(4, det=1, saco=("8a5a78", "68405c", "3a2236"), pan=("8a5a78", "68405c", "3a2236")); limpia(); cel((48, 0, 40)); camara(bpy.context.scene, (.15, -4.1, 1.42), (.22, 0, 1.16), 36, 2); hz = horizonte(); fijo = ren(n); base = mar(degradado(W, H, [(0, ALBA2[0][1]), (hz / H * .7, ALBA2[1][1]), (hz / H, ALBA2[2][1]), (1, ALBA2[2][1])]), hz, (150, 128, 146), (40, 52, 96)); vigila(dict(violet=p, mujer=m), dict(cubierta=n), {("violet", "mujer"): .05})
    def cuadro(u, t, D):
        e = u * D - .92; f = base.copy(); brillos(f, hz, 60, 5, (250, 205, 180), t); pegar(f, fijo, 0); s = ss(e, .95, 1.30); co = e > 1.42; xv = -.42; q = ss(e, -.05, .85)
        B0 = V((xv, 0, 0)) + Mx.Rotation(math.radians(40), 3, 'Z') @ V((0, -.235, 1.05))
        if not co:
            xm = 2.15 - 1.37 * q; ym = -.12; yw = -78; R = Mx.Rotation(math.radians(yw), 3, 'Z'); Mb = V((xm, ym, 0)) + R @ V((0, -.30, 1.06)); P = B0 * (1 - s) + Mb * s + V((0, 0, .05 * math.sin(math.pi * s))); loc = R.transposed() @ (P - V((xm, ym, 0))); r_ = ss(e, .55, .92); kw = {}
            for L_, s_ in (("i", -1), ("d", 1)): w, d_ = agarre(L_, loc + V((s_ * .10, -.02, -.085)), (s_ * -.15, -1, .1), (s_, 0, .3), .004); r0 = V((s_ * .22, -.26, 1.0)); kw["m" + L_] = tuple(r0 * (1 - r_) + V(w) * r_); kw["d" + L_] = d_ if r_ > .5 else None
            if q < 1 and e < .8: Q_ = MR.cuerpo(m, 'caminar1', t, 0, 1.5 / MR.vel('caminar1', m)); kw = {**{k: Q_[k] for k in ("pi", "pd", "ri", "rd", "pie") if k in Q_}, **kw}
            m.pose(pos=(xm, ym, 0), yaw=yw, tr=(8 * r_, 0, 0), cejas=1., boca=.35, cab=(4, 0, 0), puno=(.16, .16), ci=(-.8, .3, -.5), cd=(.8, .3, -.5), parp=parpadea(t, 3), **kw); b.parent = None; b.matrix_basis = Mx.Translation(P) @ Mx.Rotation(math.radians(40 - 118 * s), 4, 'Z')
        else:
            e2 = e - 1.42; v = 2.5; x = .78 + v * max(0, e2 - .12) ; yw = K(e2, (0, -78), (.26, 86)); MR.aplica(m, 'correr2', t, .3, v / MR.vel('correr2', m), pos=(x, -.12, 0), yaw=yw, cejas=1., boca=.4, **{k: z for k, z in abraza(m, 1.06).items()}); pende(b, m, (0, 0, 0)); b.matrix_basis = m.M["spine_03"] @ Mx.Translation((0, -.245, 1.06))
        g = ss(e, 1.25, 1.55); h = ss(e, 1.9, 2.5)
        if s < .15: p.pose(pos=(xv, 0, 0), yaw=40, cejas=.5 + .4 * q, boca=.1 + .2 * q, cab=(6 * (1 - q), 0, 10 * q), parp=parpadea(t, 2.6), **abraza(p, 1.05))
        else: p.pose(pos=(xv, 0, 0), yaw=40 + 14 * h, tr=(6 * (1 - h), 0, 0), cejas=1.1, boca=.55 - .3 * h, cab=(-2, 0, 14 + 8 * h), parp=parpadea(t, 1.7), mi=(-.20, -.44 + .10 * h, 1.12 - .06 * h), md=(.20, -.46 + .10 * h, 1.12 - .06 * h), di=((-.2, -1, .15), (-1, 0, .3)), dd=((.2, -1, .15), (1, 0, .3)), ci=(-.8, .2, -.6), cd=(.8, .2, -.6), puno=(.10, .10))
        pegar(f, ren(p.n, m.n, b), 4); f = cam2d(f, 1.03 + .05 * u, *temblor(t, 10 * (e > 1.0) * math.exp(-6 * max(0, e - 1.0)))); vineta(f, .36); f = letra(f, "¡SE LO QUITA!", 122, 124, RO, (e - 1.05) * 7); return letra(f, "Y SE VA CORRIENDO", 262, 82, BL, (e - 1.9) * 7)
    return cuadro
def britannic(modo):
    n = nodo(); titanic(n, luces=False, hospital=True); limpia(); cel((48, 0, -34)); a = nodo(); n.parent = a; giro(a, (0, 0, -20)); a.location = (0, 0, -.15); camara(bpy.context.scene, (2.0, -34, 4.6), (.6, 0, .9), 33); wl = horizonte(); base = mar(dia(wl, 11, ((44, 122, 200), (190, 224, 236))), wl, (52, 140, 178), (12, 66, 118)); vigila({})
    def cuadro(u, t, D):
        f = base.copy(); brillos(f, wl, 120, 4, BRD, t); X0 = 0
        if modo == "llega": a.location = (-1.2 + 1.4 * u, 0, -.15)
        else: k = ss(u, .34, 1.0); n.matrix_basis = Mx.Translation((0, 0, -.95 * k)) @ Mx.Rotation(math.radians(11 * k), 4, 'Y'); giro(a, (4 * k, 0, -20))
        q = ren(a); y = int(px(a.matrix_world @ V((0, -1.1, .15)))[1]) if modo == "llega" else int(px((0, -1.2, 0))[1]); reflejo(f, q, y, .34, t); c = q.copy(); x = np.arange(W)[None]; mk = np.clip((y + 5 * np.sin(x / 40 + t * 2) - np.arange(H)[:, None]) / 5 + .5, 0, 1); c[..., 3] = (c[..., 3] * mk).astype(np.uint8); pegar(f, c, 3)
        if modo == "llega": f = cam2d(f, 1.04 + .05 * u); vineta(f, .36); return letra(letra(f, "BARCO 3", 112, 96, BL, u * 14 + .2), "BRITANNIC", 226, 128, AM, (u - .10) * 10)
        e = u * D - .50
        if e > 0:   # columna de agua de la explosión
            X, Y = px((5.8, -3.0, 0)); r = random.Random(7); Y = y + 6
            g_ = np.zeros((H, W), np.uint8); som = np.zeros((H, W), np.uint8)
            h_ = 900 * (1 - math.exp(-4.2 * (e + .05))); al_ = 1 - ss(e, .95, 1.65); an2 = 30 + 34 * min(1.6, e); rr = random.Random(int(t * 12))
            for j in range(420):
                q_ = r.random() ** .8; s = r.uniform(12, 42) * (1.15 - .5 * q_); xx = X + r.gauss(0, 1) * an2 * (.55 + 1.1 * q_ ** 1.6 + (.9 if q_ < .08 else 0)) + rr.uniform(-5, 5); yy = Y - h_ * q_ + rr.uniform(-5, 5)
                if h_ > 20: cv2.circle(g_, (int(xx), int(yy)), int(s), 255, -1, cv2.LINE_AA); j % 3 == 0 and cv2.circle(som, (int(xx + s * .5), int(yy + s * .4)), int(s * .8), 255, -1, cv2.LINE_AA)
            g_[int(Y) + 8:] = 0
            a_ = g_[..., None].astype(np.float32) / 255. * al_; bo_ = cv2.dilate(g_, np.ones((7, 7), np.uint8))[..., None].astype(np.float32) / 255. * al_; so_ = cv2.GaussianBlur(som, (0, 0), 3)[..., None].astype(np.float32) / 255. * a_; f = f * (1 - bo_) + np.float32((150, 104, 62)) * bo_; f = f * (1 - a_) + (np.float32((254, 248, 240)) * (1 - .55 * so_) + np.float32((214, 180, 146)) * .55 * so_) * a_
            for j in range(26): an_ = r.uniform(-2.7, -.4); v = r.uniform(300, 950); xx, yy = X + math.cos(an_) * v * e, Y + math.sin(an_) * v * e + 900 * e * e; s = r.uniform(10, 26); yy < Y and cv2.fillPoly(f, [np.int32([(xx + s * math.cos(b_ + e * 7), yy + s * math.sin(b_ + e * 7)) for b_ in (0, 1.9, 3.7)])], (62, 54, 58), cv2.LINE_AA)
            e < .5 and halo(f, (int(X), int(Y - 40)), 150, (255, 170, 70), 1.1 * (1 - e / .5))
        f = cam2d(f, 1.05 + .06 * u, *temblor(t, 30 * (e > 0) * math.exp(-3 * max(0, e))), c=(700, 1000)); 
        if 0 < e < .07: f = f * .4 + 150
        vineta(f, .36); return letra(letra(f, "SE HUNDE EN", 118, 104, BL, (e - .95) * 6), "55 MINUTOS", 244, 132, RO, (e - 1.2) * 6)
    return cuadro
def enfermera():
    n = nodo(); J.bloque((0, 2.4, 1.4), (4, .05, 3), tono("eef1f0", "c4ccd8", "8790ac"), n, 0); re_ = plano("d2323a"); J.bloque((-.95, 2.3, 2.0), (.10, .03, .32), re_, n, 0); J.bloque((-.95, 2.3, 2.0), (.32, .03, .10), re_, n, 0); [J.bloque((x, 2.3, 1.75), (.30, .02, .34), plano("bfe3f2"), n, .01) for x in (.2, 1.2)]
    p = violet(True); limpia(); cel((54, 0, 38)); camara(bpy.context.scene, (.10, -2.35, 1.42), (0, 0, 1.33), 52); fo = cv2.GaussianBlur(pegar(np.full((H, W, 3), 190, np.float32), ren(n), 0), (0, 0), 9); vigila(dict(enfermera=p)); U0 = CORTES[8][1][0]
    def cuadro(u, t, D):
        e = (u - U0) * D; f = fo.copy(); a, da = agarre("i", (.05, -.215, .99), (1, -.05, .05), (0, .1, 1), .004); b, db = agarre("d", (-.02, -.250, 1.02), (-1, -.05, .05), (0, .1, 1), .004); p.pose(yaw=-24 + 8 * ss(e, 0, .5), cab=(1, 0, 12), cejas=.1, boca=.03, parp=parpadea(t, 2.3, .4), mi=a, di=da, md=b, dd=db, puno=(.3, .3), ci=(-.9, .3, -.5), cd=(.9, .3, -.5), expr={"mouth-corner-puller": .4}); pegar(f, ren(p.n), 5); f = cam2d(f, 1.10 - .08 * ss(e, 0, .5)); vineta(f, .34); return letra(letra(f, "AHORA ES", 118, 100, BL, e * 7), "ENFERMERA", 238, 130, AM, (e - .2) * 7)
    return cuadro
def camarote(modo):
    n = set_cabina(); p = violet(True, chaleco=modo == "x"); c = cepillo(); limpia(); cel((48, 0, -38)); U0 = CORTES[10][1][0]
    if modo == "corre": camara(bpy.context.scene, (.15, -3.7, 1.35), (.0, 0, 1.18), 38, 7)
    else: camara(bpy.context.scene, (.05, -1.75, 1.50), (.03, 0, 1.47), 50, 5)
    fijo = ren(n); vigila(dict(enfermera=p), dict(cuarto=n))
    def cuadro(u, t, D):
        f = np.full((H, W, 3), (70, 62, 60), np.float32); pegar(f, fijo, 0); al = .5 + .5 * math.sin(t * 9)
        if modo == "corre":
            e = u * D; v = 2.7; T1 = .66; T2 = .95; T3 = 2.68
            if e < T1: p.n.location = (0, 0, 0); MR.aplica(p, 'correr2', t, 0, v / MR.vel('correr2', p), pos=(-1.5 + v * e, -.12, 0), yaw=86, cejas=1, boca=.35)
            elif e < T2: q = ss(e, T1, T2); p.pose(pos=(-1.5 + v * T1 + .10 * q, -.12, 0), yaw=86 - 86 * q, tr=(-6 * math.sin(math.pi * q), 0, 0), cejas=1.2, boca=.5, cab=(-4, 0, -30 * (1 - q)), mi=(-.40, -.22, 1.12), md=(.40, -.22, 1.12), ci=(-.8, .3, -.5), cd=(.8, .3, -.5), puno=(.12, .12))
            elif e < T3: p.pose(pos=(-1.5 + v * T1 + .10, -.12, 0), yaw=0, cejas=1.2, boca=.6, cab=(-4, 0, 0), mi=(-.40, -.22, 1.12), md=(.40, -.22, 1.12), ci=(-.8, .3, -.5), cd=(.8, .3, -.5), puno=(.12, .12))
            else: MR.aplica(p, 'correr2', t, 0, v / MR.vel('correr2', p), pos=(-1.5 + v * T1 + .10 - v * (e - T3), -.12, 0), yaw=-86, cejas=.8, boca=.3)
            pegar(f, ren(p.n), 4); f *= np.float32((1 - .18 * al, 1 - .16 * al, 1.04)); f = cam2d(f, 1.10, *temblor(t, 5)); vineta(f, .45)
            if T2 - .1 < e < T3 + .1: f = letra(f, "¡!", 330, 170, AM, (e - T2 + .1) * 9, min(900, int(px((p.n.location.x, 0, 1.6))[0]) + 190))
            return letra(f, "¡ESPERA!", 122, 96, BL, (e - T1) * 7)
        e = (u - U0) * D; h = ss(e, 0, .28); a, d_ = agarre("d", (.165, -.33, 1.42 + .02 * (1 - h)), (-.35, .25, .75), (.10, -.05, 1)); p.pose(yaw=4, tr=(-3, 0, 0), cab=(-5, 0, -8), ojos=(-.5, .25), cejas=.45, boca=.40, parp=0., md=tuple(V((.28, -.20, 1.0)) * (1 - h) + V(a) * h), dd=d_, cd=(.8, .1, -.8), puno=(.35, .85), expr={"mouth-corner-puller": 1.}); pende(c, p, p_mano(p, "l"), V(d_[1]) - V(d_[0]) * V(d_[0]).dot(V(d_[1])), 200); pegar(f, ren(p.n), 5); bpy.context.view_layer.update(); X, Y = px(c.matrix_world @ V((0, 0, .09)))
        for k in range(8): a_ = k / 8 * 2 * math.pi + t * .8; r0, r1 = 74 + 8 * math.sin(t * 9), 128 + 26 * (k % 2); cv2.line(f, (int(X + math.cos(a_) * r0), int(Y + math.sin(a_) * r0)), (int(X + math.cos(a_) * r1), int(Y + math.sin(a_) * r1)), (110, 225, 255), 9, cv2.LINE_AA) if h > .8 else None
        f = cam2d(f, 1.12 - .06 * h, *temblor(t, 2)); vineta(f, .4); return letra(letra(f, "¡SU CEPILLO", 112, 110, AM, (e - .08) * 8), "DE DIENTES!", 240, 110, AM, (e - .2) * 8)
    return cuadro
def helices(modo):
    """La popa levantada con las hélices girando, a tamaño real, y el bote que se acerca."""
    s_ = 13.45; n = nodo(); titanic(n, luces=False, hospital=True); limpia(); [o.modifiers.remove(m) for o in bpy.data.objects if o.type == 'MESH' for m in list(o.modifiers) if m.type == 'SOLIDIFY']; H0 = [(o, V(c), o.matrix_basis.copy()) for o, c in HEL]; a = nodo(); n.parent = a; n.scale = (s_,) * 3; [setattr(o, 'visible_shadow', False) for o in n.children_recursive]
    salta = modo == "salta"; LX, LY = 0., 0.; L = nodo(); FI = [-3.2, -2.55, -1.9, -1.25, -.6, .05, .7, 1.35, 2.0, 2.65]; lancha(L, 4.55, 1.385, .74, [y + .10 for y in FI]); p = violet(True, chaleco=True); G_ = pasajeros((4, 1, 8, 3)); limpia(); C = tripula(L, 0, 0, FI[2:] if not salta else FI[4:], (-1., -.5, 0., .5, 1.), G_); T_ = nodo(); L.parent = T_
    for x in [e.n for e in G_] + [c for _, c, *_ in C]: x.parent = T_
    cel((68, 0, -22)); a.matrix_basis = Mx.Translation((1.5, 26, 9.4)) @ Mx.Rotation(math.radians(62), 4, 'Z') @ Mx.Rotation(math.radians(7), 4, 'Y') @ Mx.Translation((8.4 * s_, 0, 0)); 
    if salta: T_.location = (-.75, 1.2, .30); giro(T_, (0, 0, -28)); camara(bpy.context.scene, (.35, -6.4, 2.0), (.45, 0, 1.55), 34)
    else: T_.location = (-1.9, 6, .30); giro(T_, (0, 0, -150)); camara(bpy.context.scene, (-1.0, -9.5, 4.2), (.4, 10, 3.9), 30)
    bpy.context.view_layer.update(); hz = horizonte(); base = mar(dia(hz, 11, ((44, 122, 200), (190, 224, 236))), hz, (52, 140, 178), (12, 66, 118)); vigila(dict(enfermera=p) if salta else {}, dict(bote=L)); Uc = 0
    def casco(t2):
        for i, (o, c, M0) in enumerate(H0): o.matrix_basis = Mx.Translation(c) @ Mx.Rotation(t2 * 7.0 * (1 if c.y >= 0 else -1), 4, 'X') @ Mx.Translation(-c) @ M0
        return ren(a)
    capa = fijo_capa(lambda t2, z: (acomoda(G_, C, 0, -.28, t2, cejas=1.2, boca=.5), ren(T_))[1], 4); HC = [a.matrix_basis @ V((c.x * s_, c.y * s_, c.z * s_)) for c in dict.fromkeys(tuple(c) for _, c in HEL) for c in [V(c)]]
    def cuadro(u, t, D):
        e = u * D; f = base.copy(); brillos(f, hz, 120, 4, BRD, t); q = casco(t); y = int(px((HC[1].x, HC[1].y - 4, 0))[1]); reflejo(f, q, y, .32, t); c = q.copy(); c[y:, :, 3] = 0; pegar(f, c, 3); R = random.Random(int(t * 12))
        for h in HC:
            X, Y = px((h.x, h.y - 1, 0)); k = abs(px((h.x + 3, h.y, 0))[0] - X)
            for j in range(34): an_ = R.uniform(-math.pi + .1, -.1); d = R.uniform(.1, 1.7) * k; s = R.uniform(.03, .11) * k; cv2.circle(f, (int(X + math.cos(an_) * d * 1.3), int(Y + math.sin(an_) * d * .34)), max(2, int(s)), ((252, 248, 240), (240, 228, 208))[j % 2], -1, cv2.LINE_AA)
        if not salta:
            T_.location = (-2.4 + 1.1 * u, 1.9 + 4.7 * u, .30 + .06 * math.sin(t * 3)); T_.rotation_euler = (math.radians(2 * math.sin(t * 3)), math.radians(3 * math.sin(t * 2.3)), math.radians(-150)); w = capa(t * 1.6, 0) if REV else (acomoda(G_, C, 0, -.28, t, cejas=1.2, boca=.5), ren(T_))[1]; A = int(px(T_.matrix_world @ V((0, 4.2, -.05)))[1]); f = flota(f, w, A, t, hz, MD1, MD2, borde=4, ondas=False); f = cam2d(f, 1.04 + .12 * u, *temblor(t, 5)); vineta(f, .4); return letra(f, "¡LAS HÉLICES!", 122, 128, RO, (e - 1.35) * 6)
        w = capa(t, 0); A = int(px(T_.matrix_world @ V((0, -3.4, -.05)))[1]); f = flota(f, w, A, t, hz, MD1, MD2, borde=4, ondas=False); j = max(0, min(1, (e - 1.14) / .85)); st = ss(e, .0, .40); x = -.30 + 1.05 * j; z = .28 + 2.0 * j - 3.5 * j * j; ai = math.sin(math.pi * min(1, j * 1.1)); w_ = t * 16; p.pose(pos=(x, -1.15 - .6 * j, z - .22 * (1 - st)), rot=(8 * ai, 14 * ai, 50), tr=(8 + 8 * ai, 0, 0), cab=(-6, 0, -10), cejas=1.2, boca=.3 + .5 * ai, mi=(-.42, -.22, 1.05 + .45 * ai + .08 * math.sin(w_) * ai), md=(.42, -.22, 1.05 + .45 * ai - .08 * math.sin(w_) * ai), ci=(-.8, .2, -.5), cd=(.8, .2, -.5), puno=(.12, .12), pi=(-.10, -.22 * ai, p.J["foot_l.head"].z + .22 * ai), pd=(.10, .24 * ai, p.J["foot_l.head"].z + .12 * ai), pie=(20 * ai, 30 * ai)); q = ren(p.n); yw_ = int(px((x, -1.75, 0))[1]); (j > .5) and q.__setitem__((slice(yw_, None), slice(None), 3), 0); pegar(f, q, 5)
        if j > .72:
            X, Y = px((x, -1.75, 0)); r = random.Random(3); e2 = (e - 1.14 - .85 * .72)
            for k in range(40): an_ = r.uniform(-2.7, -.45); v = r.uniform(300, 1000); xx, yy = X + math.cos(an_) * v * e2 * .8, Y + math.sin(an_) * v * e2 + 1200 * e2 * e2; cv2.circle(f, (int(xx), int(yy)), int(r.uniform(8, 30)), (252, 246, 236), -1, cv2.LINE_AA)
        f = cam2d(f, 1.05 + .05 * u, *temblor(t, 5)); vineta(f, .4); return letra(f, "NO SABE NADAR", 122, 116, RO, e * 8) if e < 1.36 else letra(f, "¡SALTA!", 122, 160, AM, (e - 1.36) * 9)
    return cuadro
def golpe():
    """Bajo el agua: sube y la quilla le pega en la cabeza."""
    p = violet(True, chaleco=True); k = nodo(); bl, rj = tono("e4ebee", "a9bccb", "5f7d98"), tono("99342e", "712530", "3b1724"); solo(eli((0, .3, 3.35), (6.5, 2.2, 1.35)), plano("7d2b2a"), .02, k); J.bloque((0, .1, 2.0), (6.5, .16, .10), plano("a63c36"), k, .012, bis=.04); [J.bloque((0, -1.0 - .22 * i, 2.16 + .20 * i), (6.5, .012, .010), plano("4c1819"), k, 0) for i in range(5)]; limpia(); cel((35, 0, 25)); camara(bpy.context.scene, (0, -4.2, 1.45), (0, 0, 1.42), 36); vigila(dict(enfermera=p), dict(quilla=k)); fo = degradado(W, H, [(0, (70, 168, 196)), (.45, (22, 96, 146)), (1, (6, 30, 70))]); yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32); L_ = golpe.U if hasattr(golpe, "U") else .5
    def cuadro(u, t, D):
        e = u * D; f = fo.copy(); ra = np.clip(np.sin((xx_ + yy_ * .35) / 95 + t * .6) * np.sin((xx_ + yy_ * .3) / 41 - t * .4), 0, 1) * np.clip(1 - yy_ / (H * .75), 0, 1) * 46; f += ra[..., None] * np.float32((1, .95, .75)); T0 = .84; q = min(1, e / T0); po = e - T0; z = -.02 + .275 * q * q if po < 0 else .255 - .55 * (1 - math.exp(-2.2 * po)); g = math.exp(-5 * max(0, po)) * (po > 0); w = t * 7; zt = p.J["foot_l.head"].z
        p.pose(pos=(0, 0, z), rot=(0, 6 * math.sin(t * 3), 14), cab=(-8 + 26 * g, 10 * g, 0), cejas=1.0, boca=.12 + .5 * g, parp=1. if 0 < po < .5 else 0., mi=(-.46, -.16, 1.10 + .10 * math.sin(w)), md=(.46, -.16, 1.10 - .10 * math.sin(w)), ci=(-.8, .3, -.4), cd=(.8, .3, -.4), puno=(.12, .12), pi=(-.10, -.10 * math.sin(w), zt + .10), pd=(.10, .10 * math.sin(w), zt + .10), pie=(-35, -35)); pegar(f, ren(k), 3); pegar(f, ren(p.n), 5); r = np.random.default_rng(2)
        for _ in range(46): x, y0, s, v = r.uniform(0, W), r.uniform(0, H), r.uniform(4, 17), r.uniform(120, 330); y = (y0 - v * t) % H; cv2.circle(f, (int(x + 10 * math.sin(t * 4 + y0)), int(y)), int(s), (250, 236, 206), 2, cv2.LINE_AA)
        f = f * np.float32((1.04, .98, .84))
        if 0 < po < .55:
            X, Y = px((.02, -.2, 2.08)); pts = [(int(X + math.cos(a) * r_), int(Y + math.sin(a) * r_ * .8)) for i in range(20) for a, r_ in [(i / 20 * 2 * math.pi, (215 if i % 2 else 125) * (1 + .3 * math.exp(-14 * po)))]]; cv2.fillPoly(f, [np.int32(pts)], (20, 14, 18), cv2.LINE_AA); cv2.fillPoly(f, [np.int32([(X + (a - X) * .90, Y + (b - Y) * .88) for a, b in pts])], (80, 215, 255), cv2.LINE_AA); f = letra(f, "¡PUM!", int(Y - 62), 98, RO, 1, X)
        f = cam2d(f, 1.05, *temblor(t, 34 * g)); vineta(f, .45); return f
    return cuadro
def sale():
    p = violet(True, chaleco=True); c = cepillo(); limpia(); cel((54, 0, 34)); camara(bpy.context.scene, (0, -3.1, 1.52), (0, 0, 1.40), 46); vigila(dict(enfermera=p)); wl = int(yz(840)); base = dia(wl, 11, ((44, 122, 200), (190, 224, 236))); U0 = CORTES[13][1][0]
    def cuadro(u, t, D):
        e = (u - U0) * D; f = mar(base.copy(), wl, (52, 140, 178), (12, 66, 118)); brillos(f, wl, 110, 6, BRD, t); s = ss(e, 0, .30); bob = -.85 * (1 - s) + .03 * math.sin(t * 3); a, d_ = agarre("d", (.27, -.18, 1.66), (-.35, .25, .75), (.10, -.05, 1)); w, dw = (-.44, -.30, 1.18 + .03 * math.sin(t * 6)), ((-.55, -.85, 0), (.85, -.55, 0)); p.pose(pos=(0, 0, bob), yaw=6, cab=(-6, 0, -6), cejas=.8, boca=.55 - .2 * ss(e, .5, 1.), parp=parpadea(t, 1.3), mi=w, di=dw, md=a, dd=d_, ci=(-.8, .4, -.4), cd=(.9, .1, -.6), puno=(.12, .85), expr={"mouth-corner-puller": .6}); pende(c, p, p_mano(p, "l"), V(d_[1]) - V(d_[0]) * V(d_[0]).dot(V(d_[1])), 200); A = px((0, 0, 1.17))[1]; f = flota(f, ren(p.n), A, t, wl, (52, 140, 178), (12, 66, 118), cola=BRD)
        if e < .5:
            r = random.Random(3)
            for k in range(44): an_ = r.uniform(-2.8, -.35); v = r.uniform(300, 1100); xx, yy = 540 + math.cos(an_) * (120 + v * e), A + math.sin(an_) * v * e + 1300 * e * e; yy < A + 30 and cv2.circle(f, (int(xx), int(yy)), int(r.uniform(7, 24)), (252, 246, 236), -1, cv2.LINE_AA)
        f = cam2d(f, 1.10 - .06 * s); vineta(f, .36); return letra(letra(f, "¡SOBREVIVE", 112, 118, VE, (e - .2) * 8), "OTRA VEZ!", 246, 130, VE, (e - .35) * 8)
    return cuadro
# ---------- orden y cortes
CORTES = {0: [(0, 1, .5, .5), (.60, 1, .5, .5)], 2: [(0, 1, .5, .5), (.72, 1, .5, .5)], 3: [(0, 1, .5, .5), (.23, 1, .5, .5)], 4: [(0, 1, .5, .5), (.17, 1, .5, .5)], 5: [(0, 1, .5, .5), (.50, 1.55, .5, .47)], 6: [(0, 1, .5, .5), (.72, 1.8, .32, .42)], 8: [(0, 1, .5, .5), (.38, 1.7, .48, .48), (.77, 1, .5, .5)], 10: [(0, 1, .5, .5), (.71, 1, .5, .5)], 13: [(0, 1, .5, .5), (.60, 1, .5, .5)]}
Z.CORTES.clear(); Z.CORTES.update(CORTES); C0 = lambda a, b: a() if Z.KC[0] == 0 else b()
Z.TOMAS[:] = [lambda: C0(lambda: retrato("gancho"), tres), pasillo, lambda: C0(lambda: olympic("choca"), lambda: olympic("hoyos")), lambda: C0(alivio, lambda: muelle("titanic")), lambda: C0(hielo_t, entrega), noche_bote, arrebata, lambda: muelle("vuelve"), lambda: enfermera() if Z.KC[0] == 2 else britannic("llega"), lambda: britannic("mina"), lambda: C0(lambda: camarote("corre"), lambda: camarote("cepillo")), lambda: helices("lejos"), lambda: helices("salta"), lambda: C0(golpe, sale), lambda: muelle("otra"), lambda: retrato("fin")]
if __name__ == "__main__": Z.principal()
