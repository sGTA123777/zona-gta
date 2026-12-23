# Zona Historia, video 2: ¿el hombre más listo del mundo sobreviviría al Titanic? 23 tomas. Usa el motor de escena_zh.py (mismos modos: A/B, PRUEBA, REVISA).
import escena_zh as Z
from escena_zh import *
from objetos3d import Telegrafo, metal
import humano
from humano import tubito, bola, IB, material
NAR, AZP = ("e98a34", "bd5f26", "6d3022"), ("3a4a72", "28345a", "141b36"); MAR = ("323c5c", "222a45", "121728"); CAB = ("7a4c28", "553319", "2a180d") if humano.ESTILO == 3 else ("c08a4a", "8f6232", "4e3320"); VE, DO = (120, 230, 150), (255, 200, 80); CI = (120, 225, 255)

# ---------- personajes
LX_, LZ_ = .0245, .0205
def lentes(p):
    """Lentes que descansan sobre la nariz y rodean la cabeza por fuera: cada punto se apoya en la superficie real (piel, cejas y pelo), nunca la atraviesa."""
    from mathutils.bvhtree import BVHTree
    def junta(*t):
        P, F, k = [], [], 0
        for q in p.p:
            if q["t"] in t: P.append(q["r"]); F += (q["F"] + k).tolist(); k += len(q["r"])
        return BVHTree.FromPolygons(np.concatenate(P).tolist(), [list(dict.fromkeys(f)) for f in F])
    m = material(("33262a", "20171c", "0f0a0d") if humano.ESTILO == 3 else ("7a3f22", "542816", "2a130c")); c = p.ojo["l"][0]; fr, la = junta("piel", "ceja", "ojol", "ojor"), junta("piel", "mechon"); cx, cz = abs(c[0]) + .0045, c[2] - .003; R_ = .0026; hol = .0042
    def y_(x, z): return min([h.y for dx in (-.003, 0, .003) for dz in (-.003, 0, .003) for h in [fr.ray_cast(V((x + dx, -1, z + dz)), V((0, 1, 0)))[0]] if h] + [0.]) - R_ - hol
    cu = lambda v: math.copysign(abs(v) ** .45, v); A = np.linspace(0, 2 * math.pi, 49); aro = [(cx - cu(math.cos(a)) * LX_, cz + cu(math.sin(a)) * LZ_) for a in A]; Y = np.array([y_(*q) for q in aro]); pl = np.percentile(Y, 12); Y = np.minimum(Y, pl); K_ = np.array([.25, .5, .25])
    for _ in range(3): q = np.r_[Y[-2], Y, Y[1]]; Y = np.minimum(np.convolve(q, K_, "valid"), Y)
    for s_ in (1, -1):
        p._pieza("lentes", *tubito(np.array([(s_ * x, y, z) for (x, z), y in zip(aro, Y)]), np.full(len(A), R_), 8), "head", m, .0006)
        x0, z0 = cx + LX_, cz + .008; y0 = Y[int(len(A) / 2)]; ye = p.ojo["l"][0][1] + .080; pts = [(x0, y0, z0)]
        for y in np.linspace(y0 + .012, ye, 14):   # patilla: por fuera del pelo, hasta la oreja
            h = [q.x for dz in (-.005, 0, .005) for dy in (-.004, 0, .004) for q in [la.ray_cast(V((.3, y + dy, z0 + dz)), V((-1, 0, 0)))[0]] if q]; pts.append((max([x0 + .001] + h) + .0030, y, z0 - .002 * (y - y0) / .1))
        X = np.array(pts)
        for _ in range(2): X[1:-1, 0] = np.maximum(X[1:-1, 0], (X[:-2, 0] + X[2:, 0]) / 2)
        X[:, 0] *= s_; p._pieza("lentes", *tubito(X, np.full(len(X), .0022), 8), "head", m, .0006)
    xi = cx - LX_; P = [(x, y_(x, cz + .006), cz + .006 + .002 * (1 - (x / xi) ** 2)) for x in np.linspace(-xi, xi, 9)]; P = np.array(P); P[:, 1] = np.minimum(P[:, 1], np.interp(np.abs(P[:, 0]), [0, xi], [P[:, 1].min(), Y[0]])); p._pieza("lentes", *tubito(P, np.full(9, .0024), 8), "head", m, .0006)
def genio(**k): p = Persona(**{**dict(estilo="camisa", bigote=False, peso=-.3, edad=.10, pelo=CAB, saco=NAR, pan=AZP, rasgos={"d-head-oval": .5, "d-nose-scale-vert-incr": .3, "d-chin-width-decr": .3}), **{a: b for a, b in k.items() if a != "chaleco"}}); lentes(p); return p
Z.J1 = genio
def capitan():
    """Edward J. Smith según sus fotos de 1911-1912: barba blanca recortada, saco largo cruzado, cuatro galones, dos medallas, gorra con escudo."""
    p = Persona(estilo="abrigo", abrigo=True, bigote="b", gorro="gorra", saco=MAR, pan=MAR, rasgos={**RAS[4], "d-head-square": .5}, edad=.72, peso=.35, pelo=("ece9e2", "c3c2cc", "868699"), corbata=("1c1a22", "141218", "0a090c"), barba=True, galones=4, medallas=True, escudo=2); return p
def marinero(i=0, **k):
    """0 = Lightoller (babor, izquierda), 1 = Murdoch (estribor, derecha): los dos sin bigote en 1912, con dos o tres galones."""
    return Persona(**{**dict(estilo="abrigo", bigote=False, gorro="gorra", saco=MAR, pan=MAR, rasgos=[{"d-head-rectangular": .7, "d-chin-height-incr": .4}, {"d-head-square": .9, "d-chin-width-incr": .5}][i % 2], edad=.32, pelo=[("5a4030", "3c2a20", "20150f"), PELO][i % 2], corbata=("1c1a22", "141218", "0a090c"), galones=[2, 3][i % 2], escudo=1), **k})
def radista(i): 
    p = Persona(estilo="camisa", bigote=False, saco=(("eef0f2", "c4c9d8", "7a82a2"), ("6f8fbf", "4a6592", "263655"))[i], pan=MAR, edad=.05, rasgos=RAS[(1, 3)[i]], pelo=[PELO, ("8f3d22", "662a19", "371610")][i]); m = material(("3a3440", "221e28", "100d14")); e = V(p.ojo["l"][0]); x = .083; P = [(math.sin(a) * (x + .004), e.y + .085, e.z - .01 + math.cos(a) * .118) for a in np.linspace(-1.5, 1.5, 22)]; p.aur = [p._pieza("audif", *tubito(np.array(P), np.full(22, .006), 6), "head", m, .001)]
    for s_ in (-1, 1): p.aur.append(p._pieza("audif", *bola((s_ * (x + .006), e.y + .085, e.z - .015), (.014, .030, .034), 12), "head", m, .001))
    return p
# ---------- ayudas
def num(f, t, x, y, tam, a, col=CI):
    """Número flotante de sus cálculos: letra fina con brillo."""
    if a <= 0: return f
    g = np.zeros((H, W, 3), np.uint8); e = tam / 30; (w, h), _ = cv2.getTextSize(t, cv2.FONT_HERSHEY_DUPLEX, e, max(2, int(tam / 14))); cv2.putText(g, t, (int(x - w / 2), int(y)), cv2.FONT_HERSHEY_DUPLEX, e, col[::-1], max(2, int(tam / 14)), cv2.LINE_AA); b = cv2.resize(cv2.GaussianBlur(cv2.resize(g, (W // 4, H // 4)), (0, 0), 4), (W, H)); f += (g.astype(np.float32) + b * 1.1) * min(1, a); return f
CUENTAS = ["2,200", "1,178", "2 h 40 min", "-2 C", "65 x 16", "x = v t", "47%", "23:40", "a = F/m", "28 / 65", "= ?", "52,310 t"]
def cuentas(f, t, a, R=((210, 470), (870, 450), (190, 720), (890, 710), (180, 1010), (900, 1000), (230, 590), (850, 580), (190, 860), (890, 850)), v=1.):
    for i, (x, y) in enumerate(R): q = (t * v * .55 + i * .37) % 1.6; num(f, CUENTAS[(i + int((t * v * .55 + i * .37) / 1.6) * 5) % len(CUENTAS)], x, y - 40 * q, 46 + 10 * (i % 3), a * math.sin(math.pi * min(1, q / 1.6)) * .95)
    return f
def reloj(f, c, r, h, m, u, seg=None):
    """Reloj de bolsillo de latón, dibujado encima. h, m = hora; u = entrada 0-1."""
    if u <= 0: return f
    k = 1 + .25 * (1 - ss(u)) if u < 1 else 1; r = int(r * k); x, y = int(c[0]), int(c[1]); L = cv2.LINE_AA; s = np.zeros((H, W), np.float32); cv2.circle(s, (x + 8, y + 16), r + 14, 1, -1); f *= (1 - .55 * cv2.GaussianBlur(s, (0, 0), 22))[..., None]
    cv2.circle(f, (x, y - r - 34), 26, (30, 70, 120), 14, L); cv2.circle(f, (x, y - r - 34), 26, (90, 180, 235), 8, L)
    for q, co in ((r + 18, (22, 14, 16)), (r + 13, (52, 118, 182)), (r + 4, (110, 200, 250)), (r - 6, (40, 90, 140)), (r - 12, (214, 232, 242))): cv2.circle(f, (x, y), int(q), co, -1, L)
    for i in range(60): a = math.radians(i * 6); q = r - 22; w = 20 if i % 5 == 0 else 8; cv2.line(f, (int(x + math.sin(a) * q), int(y - math.cos(a) * q)), (int(x + math.sin(a) * (q - w)), int(y - math.cos(a) * (q - w))), (40, 26, 26), 7 if i % 5 == 0 else 2, L)
    f8 = np.clip(f, 0, 255).astype(np.uint8)
    for i in range(1, 13):
        a = math.radians(i * 30); q = r - 66; e = r / 190; (w, hh), _ = cv2.getTextSize(str(i), cv2.FONT_HERSHEY_DUPLEX, e, 3); cv2.putText(f8, str(i), (int(x + math.sin(a) * q - w / 2), int(y - math.cos(a) * q + hh / 2)), cv2.FONT_HERSHEY_DUPLEX, e, (40, 26, 26), max(2, int(r / 60)), L)
    f[:] = f8
    for a, q, w in ((math.radians((h % 12 + m / 60) * 30), .46, 14), (math.radians(m * 6), .70, 9)): cv2.line(f, (x, y), (int(x + math.sin(a) * r * q), int(y - math.cos(a) * r * q)), (34, 20, 22), max(4, int(w * r / 230)), L)
    if seg is not None: a = math.radians(seg * 6); cv2.line(f, (int(x - math.sin(a) * r * .16), int(y + math.cos(a) * r * .16)), (int(x + math.sin(a) * r * .76), int(y - math.cos(a) * r * .76)), (52, 48, 210), 4, L)
    cv2.circle(f, (x, y), int(r * .055), (34, 20, 22), -1, L); return f
U_ = [1.]; Z_letra = Z.letra; CAMBIA = {}
def letra2(f, t, *a, **k): n_ = CAMBIA.get(t, t); a = (*a[:3], max(a[3], 0) + .9 * U_[0]) if n_ != t and n_ == '2:20 A. M.' and len(a) > 3 else a; return Z_letra(f, n_, *a, **k) if n_ else f
Z.letra = letra2
def con(cambia, fn):
    """Reusa una toma del motor con otros letreros."""
    CAMBIA.clear(); CAMBIA.update(cambia); return fn()
def con_letra(fn, tx, y, tam, col):
    CAMBIA.clear(); return lambda u, t, D: letra(fn(u, t, D), tx, y, tam, col, (u - .30) * 9)
def mudo(hace):
    fn = hace(); CAMBIA.clear()
    def g(u, t, D): CAMBIA["2:20 A. M."] = None; return fn(min(1, u * 1.5), t, D)
    return g
def tiembla(f, t, k, z=1.03): return cam2d(f, z, *temblor(t, k))
# ---------- escenarios
def iceberg(c=(0, 0, 0), e=1.):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1); o = bpy.context.object; me = o.data; P = np.array([v.co for v in me.vertices]); from humano import ruido
    d = 1 + .34 * ruido(P, 1.3, 5) + .20 * np.abs(ruido(P, 2.6, 6)) + .07 * ruido(P, 6, 7); P = P * d[:, None] * (1.5, 1.1, 1.75); P[:, 2] = np.where(P[:, 2] > 0, P[:, 2] * (1 + .55 * np.exp(-((P[:, 0] + .35) / .5) ** 2)), P[:, 2]); me.vertices.foreach_set("co", (P * e).astype(np.float32).ravel()); me.materials.append(tono("eef7fb", "a9cbe2", "4a6f9e")); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(24)); n = nodo(c); o.parent = n; linea(o, .02); return n
def mundo(modo):
    U0 = .5 if modo == "choque" else 0.
    """El barco por fuera: 'va' (hacia el hielo) y 'pega'."""
    n = nodo(); titanic(n); limpia(); m = nodo(); n.parent = m; giro(m, (0, 0, -34)); m.location = (0, 0, -.55); ic = iceberg((11.6, -3.4, -.7) if modo == "va" else (10.9, -5.0, -.6), 2.2); limpia(); cel((50, 0, -40)); camara(bpy.context.scene, (9.5, -30, 2.4) if modo == "va" else (13.5, -30, 3.4) if modo == "choque" else (12.0, -24, 1.9), (5.0, -4, 2.3) if modo == "va" else (7.6, -4, 2.2), 35 if modo == "va" else 40 if modo == "choque" else 46); wl = horizonte(); base = noche(wl, 3); fondo = mar(base.copy(), wl, (34, 48, 98), (8, 14, 40)); agua_y = lambda q: px(q)[1]
    def cuadro(u, t, D):
        uu = u; u = (u - U0) / (1 - U0)
        av = -3.2 + 2.2 * u if modo == "va" else -.55 + .55 * ss(u, 0, .2); R = Mx.Rotation(math.radians(-34), 3, 'Z'); m.location = R @ V((av, 0, 0)) + V((0, 0, -.55)); giro(m, (0 if modo == "va" else -2.2 * ss(u, .16, .3) * math.exp(-2.2 * max(0, u - .3)), 0, -34)); f = fondo.copy(); brillos(f, wl, 120, 4, t=t); a, b = ren(m), ren(ic); hielo_atras = False
        for q, y in ((a, agua_y(R @ V((4 + av, 0, 0)))), (b, agua_y(ic.location + V((0, -2.2, .7))))):
            c = q.copy(); y = int(y); x = np.arange(W)[None]; mk = np.clip((y + 5 * np.sin(x / 40 + t * 2) - np.arange(H)[:, None]) / 5 + .5, 0, 1); c[..., 3] = (c[..., 3] * mk).astype(np.uint8); reflejo(f, q, y, .34, t); pegar(f, c, 2)
        if modo != "va" and u > .16:
            X, Y = px(ic.location + V((-2.4, -1.2, 1.4))); r = random.Random(5); e = (u - .16) * D * (1 - U0)
            for k in range(46): an = r.uniform(-2.9, -.25); v = r.uniform(180, 900); xx, yy = X + math.cos(an) * v * e, Y + math.sin(an) * v * e + 900 * e * e; s = r.uniform(12, 44) * max(0, 1 - e * .7); cv2.fillPoly(f, [np.int32([(xx + s * math.cos(b_ + e * 6), yy + s * math.sin(b_ + e * 6)) for b_ in (0, 1.9, 3.7)])], (250, 236, 218), cv2.LINE_AA)
        f = cam2d(f, 1.03 + .07 * u, *temblor(t, 0 if modo == "va" else 26 * (u > .16) * math.exp(-3 * max(0, u - .16)))); vineta(f, .4)
        if modo == "choque": return letra(f, "¿SOBREVIVE?", 130, 130, AM, (u - .22) * 9)
        f = reloj(f, (815, 400), 165, 11, 40, (u - .1) * 9, t * 6 % 60); return letra(f, "¡TARDE!", 640, 130, RO, (u - .5) * 9, 815) if u > .5 else f
    return cuadro
def retrato(modo):
    """Primer plano del genio con sus cuentas alrededor."""
    if modo == "gancho":   # el barco y el hielo, detrás de él desde el primer cuadro
        n = nodo(); titanic(n); limpia(); ic = iceberg((60, 0, -.7), 2.2); limpia(); cel((50, 0, -40)); camara(bpy.context.scene, (0, -30, 3.6), (0, 0, 1.4), 40); giro(n, (0, 0, -24)); n.location = (0, 0, -.55); wl = horizonte(); BA = ren(n); ic.location.x = 0; BH = ren(ic); wa = int(px((0, -3, 0))[1]); base0 = mar(noche(wl, 3), wl, (34, 48, 98), (8, 14, 40)); escena(W, H, Z.MU)
        def corta(q, dx, e, t, f):
            M = np.float32([[e, 0, W / 2 * (1 - e) + dx], [0, e, wa * (1 - e)]]); q = cv2.warpAffine(q, M, (W, H)); reflejo(f, q, wa, .4, t); q[wa:, :, 3] = 0; return pegar(f, q, 2)
    n = nodo(); J.bloque((0, 2.2, 1.4), (4, .05, 3), tono(*BLC), n, 0)
    for x in (-1.5, -.5, .5, 1.5): J.bloque((x, 2.14, 1.62), (.30, .02, .34), plano(CAL), n, .01); J.bloque((x, 2.12, 1.62), (.012, .012, .34), tono(*MAD), n, 0)
    p = genio(); limpia(); cel((54, 0, 38)); camara(bpy.context.scene, *(((.10, -1.9, 1.56), (0, 0, 1.63), 56) if modo == "gancho" else ((.10, -1.9, 1.62), (0, 0, 1.50), 70))); fijo = ren(n); vigila(dict(genio=p), {}); fo = np.zeros((H, W, 3), np.float32) if modo == "gancho" else cv2.GaussianBlur(pegar(np.full((H, W, 3), 60, np.float32), fijo, 0), (0, 0), 14) * np.float32((.62, .50, .46))
    def cuadro(u, t, D):
        f = fo.copy() if modo != "gancho" else corta(BA, -300 + 45 * t, 1.0, t, corta(BH, 375, 1.05, t, base0.copy())); pr = parpadea(t, 2.2, .7) if modo != "gancho" else 0.; k = K(u, (0, 0.), (.4, 1.), (1, 1.))
        if modo == "gancho": p.pose(yaw=6, cab=(2, 0, -8 + 3 * math.sin(t * 1.6)), ojos=(.15, 0), cejas=.18, boca=.05, parp=pr, expr={"mouth-corner-puller": .75, "eyebrows-left-up": .8, "eyebrows-left-extern-up": .6})
        else:
            h = ss(u, .05, .25); g, d_ = agarre("d", (.062, -.150, 1.462), (-.55, .10, 1), (.3, -1, .3), .0); p.pose(yaw=6, cab=(5, 0, 9 + 4 * math.sin(t * .9)), ojos=(math.sin(t * 5) * .8, .5 + .3 * math.sin(t * 3)), cejas=-.25 + .5 * k, boca=.04, parp=pr, md=tuple(V((.27, -.08, .95)) * (1 - h) + V(g) * h), dd=d_ if h > .5 else None, cd=(.5, .2, -.9), puno=(.35, .75))
        cuentas(f, t + 3, .0 if modo == "gancho" else .5 + .6 * k, v=1. if modo == "gancho" else 1.9); pegar(f, ren(p.n), 5); f = cam2d(f, 1.0 + .08 * u); vineta(f, .42)
        if modo == "gancho": return letra(letra(f, "EL MÁS LISTO", 120, 112, BL, u * 14 + .6), "DEL MUNDO", 252, 112, AM, u * 14 + .2)
        s = int(9600 - t * 60); return letra(f, f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}", 130, 140, RO, (u - .08) * 10)
    return cuadro
def despierta():
    n = set_cabina(); p = genio(); cel((48, 0, -38)); camara(bpy.context.scene, (.1, -2.7, 1.55), (0, 0, 1.42), 42); fijo = ren(n); vigila(dict(genio=p), dict(cuarto=n))
    def cuadro(u, t, D):
        f = np.full((H, W, 3), (70, 62, 60), np.float32); pegar(f, fijo, 0); k = ss(u, .02, .12); s = ss(u, .30, .42)
        p.pose(yaw=6 - 14 * s, tr=(16 * (1 - k), 0, 0), cab=(22 * (1 - k) - 3 * s, 0, K(u, (0, -18), (.14, 26), (.28, -30), (.42, -16))), ojos=(K(u, (.1, .9), (.28, -.9), (.42, -.4)), .1), cejas=.3 + .8 * s, boca=.15 + .5 * s, parp=1. if u < .04 else parpadea(t, 2.3), mi=(-.30, -.30 - .1 * s, 1.0 + .22 * s), md=(.30, -.30 - .1 * s, 1.0 + .22 * s), ci=(-.8, .3, -.5), cd=(.8, .3, -.5), puno=(.12, .12), pi=(-.12, -.1, p.J["foot_l.head"].z))
        if u > .90: MR.aplica(p, 'correr2', t, .0, 2.6 / MR.vel('correr2', p), pos=(-2.6 * (u - .90) * D, 0, 0), yaw=-80, cejas=.7, boca=.3)
        pegar(f, ren(p.n), 5); f *= np.float32((.88, .95, 1.0)); f = cam2d(f, 1.03 + .06 * u, g=1.5 * math.sin(t)); vineta(f, .48); f = reloj(f, (255, 500), 170, 11, 30 + 1.5 * u, u * 9 + .2, t * 6 % 60); return letra(f, "CHOCAN EN 10 MIN", 130, 104, RO, (u - .62) * 8)
    return cuadro
def puente(modo):
    no_ = modo == 'no'
    n = nodo(); g = nodo(); T = Telegrafo(g, True); tablas(n, -2.6, 2.6, -2.2, 1.3); B, Md = tono("f4efe2", "c8cbd8", "7f86a4"), tono(*MAD); from barco_real import caja
    caja((0, 1.25, .52), (3, .04, .52), B, n, .006); [caja((i * .62, 1.20, .52), (.24, .012, .36), tono("e6e0d4", "b9bccc", "767d9c"), n, .004) for i in range(-4, 5)]; caja((0, 1.22, 1.08), (3, .09, .035), Md, n, .006); [caja((i * .93 + .31, 1.25, 1.7), (.045, .045, .62), Md, n, .005) for i in range(-3, 4)]; caja((0, 1.25, 2.36), (3, .06, .06), Md, n, .005)
    p, c = genio(), capitan(); limpia(); cel((50, 0, -30)); T.mueve(-120); ce = modo == "cerca"; camara(bpy.context.scene, (.30, -1.15, 1.22) if ce else (.10, -3.55, 1.50), (.0, -.1, .92) if ce else (.02, 0, 1.18), 46 if ce else 40); fo = pegar(noche(int(H * .45), 5), ren(n), 0); vigila({} if ce else dict(genio=p, capitan=c), dict(telegrafo=g)); r = random.Random(8); PA = [(r.uniform(-9, 9), r.uniform(-60, 60), r.uniform(-70, 70)) for _ in range(6)]
    def papel(f, i, u):
        if u <= 0: return f
        w, h = 470, 250; q = np.zeros((h, w, 4), np.uint8); q[...] = (206, 230, 240, 255); cv2.rectangle(q, (0, 0), (w - 1, h - 1), (120, 160, 180, 255), 5); cv2.rectangle(q, (0, 0), (w, 52), (96, 62, 44, 255), -1); cv2.putText(q, "MARCONI", (150, 38), cv2.FONT_HERSHEY_DUPLEX, 1.1, (230, 240, 245, 255), 2, cv2.LINE_AA); cv2.putText(q, "HIELO", (118, 160), cv2.FONT_HERSHEY_DUPLEX, 2.6, (40, 36, 196, 255), 7, cv2.LINE_AA); cv2.putText(q, "14 ABRIL 1912", (112, 222), cv2.FONT_HERSHEY_DUPLEX, 1., (60, 44, 40, 255), 2, cv2.LINE_AA)
        a, dx, dy = PA[i]; k = 1 + .9 * (1 - ss(u)); M = cv2.getRotationMatrix2D((w / 2, h / 2), a, k); M[:, 2] += (540 + dx - w / 2, 560 + dy + 26 * i - h / 2); q = cv2.warpAffine(q, M, (W, H)); s = cv2.GaussianBlur(cv2.resize(q[..., 3], (W // 4, H // 4)), (0, 0), 5); f *= 1 - .5 * cv2.resize(s, (W, H))[..., None].astype(np.float32) / 255 * ss(u); q[..., 3] = (q[..., 3] * min(1, u * 3)).astype(np.uint8); return pegar(f, q, 0)
    def cuadro(u, t, D):
        f = fo.copy(); pr = parpadea(t, 2.6)
        if ce:
            T.mueve(-120 + 1.2 * math.sin(t * 31)); f = fo.copy(); pegar(f, ren(g), 5); f = tiembla(f, t, 3, 1.04 + .05 * u); vineta(f, .42)
            for i in range(6): f = papel(f, i, (u - .32 - i * .045) * 12) if u < .74 else f
            c_ = max(0, min(6, int((u - .30) / .045)))
            if u >= .74: return letra(f, "A 22 NUDOS", 130, 130, RO, (u - .74) * 14)
            return letra(f, f"{c_} AVISO" + "S" * (c_ > 1), 130, 130, AM, 1) if c_ else f
        k = ss(u, .0, .22); w = math.sin(t * 11); no = math.sin(t * 9) * (1 if no_ else ss(u, .5, .6))
        p.pose(pos=(-.60, -.42, 0), yaw=62, tr=(9, 0, 0), cab=(-2, 0, 6), cejas=.8, boca=.25 + .4 * abs(math.sin(t * 9)), parp=pr, mi=(-.30, -.36 - .05 * w, 1.18 + .06 * w), md=(.26, -.44, 1.30 + .05 * math.sin(t * 11 + 1)), dd=((.1, -1, .3), (-.5, 0, 1)), ci=(-.8, .3, -.5), cd=(.8, .3, -.5), puno=(.15, .15))
        c.pose(pos=(.60, .05, 0), yaw=-38, cab=(-4, 0, -14 + 16 * no), cejas=-.35, boca=.05, parp=parpadea(t, 3.1, 1), mi=(-.10, .20, 1.0), md=(.10, .23, .99), ci=(-1, .2, -.1), cd=(1, .2, -.1), puno=(.5, .5)); q = ren(p.n, c.n, g); pegar(f, q, 5); f = cam2d(f, 1.02 + .06 * u); vineta(f, .42); return letra(f, "NO SIRVE", 130, 130, RO, (u - .02) * 14) if no_ else letra(letra(f, "PLAN 1", 120, 100, BL, u * 12), "EL CAPITÁN", 240, 116, AM, (u - .35) * 9)
    return cuadro
def cuarto_radio(quien, encendido):
    n, m = nodo(), nodo(); pa = tono("e6dfd0", "c0b9b4", "7f7c92") if quien == 0 else tono("8fa39a", "687d78", "3a4a52"); J.bloque((0, 1.35, 1.5), (3, .05, 1.7), pa, n, .008); J.bloque((0, 1.29, .55), (3, .02, .6), tono(*MAD), n, .006); L = metal(); md, ng = tono("8a5232", "65371f", "35191a"), tono("3a3a48", "26262f", "121218")
    for i in range(8): J.bloque((-1.75 + i * .5, 1.27, .55), (.008, .012, .55), tono("6b4028", "4c2a1a", "2a1613"), n, 0)
    J.bloque((-.62, 1.12, 1.52), (.34, .16, .26), md, n, .008); J.bloque((-.62, .955, 1.52), (.29, .012, .21), ng, n, .003)
    for i in range(3): solo(eli((-.80 + i * .18, .935, 1.60), (.055, .02, .055)), L, .002, n)
    for i in range(3): solo([cap((-.80 + i * .18, .955, 1.42), (-.80 + i * .18, .925, 1.42), .028)[0]], L, .002, n)
    for i in range(4): solo([cap((.50 + i * .16, 1.1, 1.30), (.50 + i * .16, 1.1, 1.62), .052)[0]], tono("b4632e", "7f3f20", "421f16"), .003, n); solo(eli((.50 + i * .16, 1.1, 1.65), (.028, .028, .028)), L, .002, n)
    J.bloque((.74, 1.1, 1.27), (.36, .13, .03), md, n, .006); solo(eli((0, 1.28, 2.15), (.15, .03, .15)), L, .006, n); solo(eli((0, 1.255, 2.15), (.12, .02, .12)), plano("0d1638"), .003, n)
    J.bloque((0, -.42, .80), (.95, .30, .028), md, m, .008, bis=.01); J.bloque((0, -.66, .40), (.90, .02, .37), md, m, .008); J.bloque((-.36, -.50, .838), (.10, .055, .010), ng, m, .002); solo([cap((-.36, -.55, .868), (-.36, -.46, .862), .006)[0]], L, .001, m); solo(eli((-.36, -.555, .885), (.022, .022, .010)), ng, .001, m)
    J.bloque((.42, -.50, .834), (.12, .09, .006), tono("f6f0e0", "d8d2cc", "8d8ca4"), m, .002); solo([cap((.72, -.40, .83), (.72, -.40, 1.02), .012)[0]], L, .002, m); fundir([eli((.72, -.40, 1.06), (.075, .075, .05))], plano("ffe6a0") if encendido else tono("4a5a50", "34423c", "1c2624"), vox=.01, g=.003, padre=m); limpia(); return n, m
def radio(modo):
    """'pide' = llega con el operador del Titanic; 'calla' = el operador grita; 'duerme' = el otro barco."""
    qu = 1 if modo == "duerme" else 0; n, m = cuarto_radio(qu, modo != "duerme"); o = radista(qu); p = genio() if modo == "pide" else None; limpia(); cel((52, 0, -28)); camara(bpy.context.scene, *{"pide": ((.15, -3.1, 1.50), (.10, 0, 1.18), 41), "calla": ((.10, -2.2, 1.35), (0, 0, 1.18), 48), "duerme": ((-.25, -2.5, 1.55), (0, -.1, 1.02), 42)}[modo]); fo = pegar(np.full((H, W, 3), 60, np.float32), ren(n), 0); vigila({"operador": o, **({"genio": p} if p else {})}, dict(mesa=m, cuarto=n)); zt = o.J["foot_l.head"].z
    if modo == "duerme": [x.__setitem__("no", 1) for x in o.aur]; au = nodo(); solo([cap((.0, 0, 0), (0, 0, .03), .036)[0], cap((.13, 0, 0), (.13, 0, .03), .036)[0]], tono("3a3440", "221e28", "100d14"), .002, au); fundir([tubo([(.13 * i / 10, .10 * math.sin(math.pi * i / 10), .015) for i in range(11)], [.006] * 11)], tono("3a3440", "221e28", "100d14"), vox=.004, suave=1, g=.001, padre=au); limpia(); au.location = (.40, -.52, .835)
    def cuadro(u, t, D):
        f = fo.copy(); pr = parpadea(t, 2.4); ky = .5 + .5 * math.sin(t * 24); se = dict(pos=(0, .10, 0), cad=(0, .02, -.40), pi=(-.10, -.34, zt), pd=(.10, -.34, zt), ri=(-.1, -1, .4), rd=(.1, -1, .4)); tk, dk = agarre("i", (-.36, -.655, .905 + .012 * ky), (.1, -1, -.25), (1, 0, 0), 0.); vis = [o.n, m]
        if modo == "duerme":
            r_ = math.sin(t * 2.2) * .006; o.pose(**{**se, "cad": (0, .03, -.39 + r_), "tr": (47, 0, 0), "cab": (-14, 62, 18), "parp": 1., "boca": .30 + .12 * math.sin(t * 2.2), "mi": (.10, -.60, .90), "md": (-.10, -.70, .905), "di": ((1, .05, 0), (0, -1, .1)), "dd": ((-1, .05, 0), (0, -1, .1)), "ci": (-1, .1, .1), "cd": (1, .1, .1), "puno": (.25, .25)}); vis.append(au)
        elif modo == "pide":
            k = K(u, (0, 0.), (.30, 1.)); w = math.sin(t * 10); o.pose(**{**se, "cab": (4, 0, 24 * k), "ojos": (.7 * k, .2), "cejas": .1, "boca": .05, "parp": pr, "mi": tuple(V(tk) + V((0, .02, .004))), "di": dk, "md": (.24, -.44, .87), "puno": (.45, .15)}); p.pose(pos=(.66, .30, 0), yaw=-32, tr=(16, 0, 0), cab=(6, 0, -14), cejas=.9, boca=.2 + .45 * abs(math.sin(t * 9)), parp=pr, mi=(-.26, -.30, 1.10 + .05 * w), md=(.34, -.30, 1.16 - .05 * w), di=((-.1, -1, .5), (.8, 0, .6)), ci=(-.8, .3, -.5), cd=(.8, .3, -.5), puno=(.12, .12)); vis.append(p.n)
        else:
            k = ss(u, .55, .68); b_ = abs(math.sin(t * 13)); o.pose(**{**se, "tr": (6 * k, 0, 0), "cab": (4 - 10 * k, 0, 5 * math.sin(t * 7) * k), "cejas": -.3 - .8 * k, "boca": .1 + (.45 + .6 * b_) * k, "parp": pr, "mi": tuple(V(tk) + V((0, .02, .004))), "di": dk, "md": tuple(V((.24, -.44, .87)) * (1 - k) + V((.38, -.36, 1.40 + .03 * b_)) * k), "dd": ((-.2, -.3, 1), (-1, 0, 0)) if k > .4 else None, "cd": (.8, .3, -.6), "puno": (.45, .15 + .1 * k)})
        pegar(f, ren(*vis), 5)
        if modo == "duerme":
            f *= np.float32((.72, .55, .46)); f = cam2d(f, 1.03 + .07 * u); vineta(f, .55)
            for i in range(3): e = (t * .45 + i / 3) % 1; f = letra(f, "Z", 760 - 300 * e, 60 + 60 * e, CI, min(1, e * 5) * (1 if e < .9 else 0), 640 + 70 * e + 40 * math.sin(e * 6))
            return letra(letra(f, "EN EL OTRO BARCO", 120, 88, BL, u * 12 + .2), "RADIO APAGADO", 236, 104, RO, (u - .28) * 9)
        if ky > .6 and (modo != "calla" or u < .55): X, Y = px((.74, 1.0, 1.66)); halo(f, (int(X), int(Y)), 55, (120, 190, 255), .7)
        f = tiembla(f, t, 0 if modo == "pide" else 9 * ss(u, .55, .62), 1.03 + .07 * u); vineta(f, .42)
        return letra(letra(f, "PLAN 2", 120, 100, BL, u * 12), "EL RADIO", 240, 116, AM, (u - .4) * 9) if modo == "pide" else letra(f, "¡CÁLLATE!", 140, 170, RO, (u - .60) * 14)
    return cuadro
def litera():
    """El operador del Californian, acostado en su litera junto al radio apagado."""
    n, _ = cuarto_radio(1, False); o = radista(1); [x.__setitem__("no", 1) for x in o.aur]; b = nodo(); md = tono("8a5232", "65371f", "35191a"); J.bloque((.55, .02, .50), (1.35, .50, .09), md, b, .010); J.bloque((-.80, .02, .62), (.05, .50, .34), md, b, .010, bis=.02); J.bloque((.55, .02, .64), (1.28, .45, .09), tono("f2eee6", "c4c4d2", "80839c"), b, .006, bis=.05); limpia()
    al = nodo(); fundir([eli((-.44, .02, .755), (.23, .36, .085))], tono("fbf8f2", "cfd0de", "8b8fac"), vox=.012, suave=4, g=.003, padre=al); co = nodo(); fundir([eli((.10 + .13 * i, .02, .86), (.19, .33 - .006 * i, .27 - .010 * i)) for i in range(11)], tono("9c3b3b", "6f2630", "3a141f"), vox=.014, suave=5, g=.004, padre=co); fundir([eli((-.03, -.30 + .064 * i, .86 + .235 * math.sin(math.pi * i / 10) - .08), (.055, .050, .050)) for i in range(11)], tono("f2eee6", "c4c4d2", "80839c"), vox=.010, suave=4, g=.003, padre=co); limpia()
    ac = nodo((1.30, .0, .925)); giro(ac, (0, -90, 0)); o.n.parent = ac; cel((50, 0, -30)); camara(bpy.context.scene, (-.10, -2.35, 1.72), (-.06, 0, 1.02), 46); fo = pegar(np.full((H, W, 3), 60, np.float32), ren(n), 0); vigila(dict(operador=o), {})
    def cuadro(u, t, D):
        f = fo.copy(); re = math.sin(t * 2.4); o.pose(pos=(0, 0, 0), cab=(6, 0, 0), parp=1., boca=.20 + .16 * max(0, re), cejas=.1, mi=(-.16, -.06, .86), md=(.16, -.06, .86)); co.scale = (1, 1 + .012 * re, 1 + .022 * re); co.location.z = -.019 * re
        pegar(f, ren(o.n, ac, b, al, co), 5); f *= np.float32((.80, .62, .54)); f = cam2d(f, 1.03 + .07 * u); vineta(f, .50)
        for i in range(3): e = (t * .45 + i / 3) % 1; f = letra(f, "Z", 800 - 330 * e, 60 + 60 * e, CI, min(1, e * 5) * (1 if e < .9 else 0), 470 + 90 * e + 40 * math.sin(e * 6))
        return letra(letra(f, "EN EL OTRO BARCO", 120, 88, BL, u * 12 + .2), "RADIO APAGADO", 236, 104, RO, (u - .28) * 9)
    return cuadro
def mapa():
    """Los dos barcos, 30 km y el aviso que viaja."""
    n = nodo(); titanic(n); limpia(); c = nodo(); from barco_real import malla, palo, caja
    N = 24; X = [-5 + 10 * i / N for i in range(N + 1)]; an = lambda x: .55 * max(.05, 1 - abs(x / 5.05) ** 4); P, F_ = [], []
    for x in X: P += [(x, -an(x), .75 + .02 * x * x * .3), (x, -an(x) * .8, -.35), (x, an(x) * .8, -.35), (x, an(x), .75 + .02 * x * x * .3)]
    for i in range(N): F_ += [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for j in range(3)] + [(i * 4 + 3, i * 4, i * 4 + 4, i * 4 + 7)]
    malla(P, F_ + [(0, 1, 2, 3), tuple(N * 4 + j for j in range(4))], tono("4a3a3c", "33272c", "191318"), .02, c); caja((0, 0, 1.0), (1.3, .42, .22), tono("eee6d6", "b3b7cc", "656c94"), c); caja((.6, 0, 1.35), (.5, .36, .14), tono("eee6d6", "b3b7cc", "656c94"), c); palo((-.15, 0, 1.2), (-.3, 0, 2.5), .24, tono("d9826a", "a8523f", "5a2624"), c, .012)
    for x in (-3.8, -2.0, 1.9, 3.6): palo((x, 0, .7), (x - .15, 0, 3.4), .05, tono(*MAD), c, .008)
    limpia(); cel((55, 0, -25)); camara(bpy.context.scene, (0, -30, 2.2), (0, 0, 1.2), 40); n.location = (0, 0, 0); a = ren(n); b = ren(c); vigila({}, {})
    def mete(f, q, x, y, e, esp=False):
        if REV: return f
        ys, xs = np.where(q[..., 3] > 8); r = q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; r = r[:, ::-1] if esp else r; w = int(r.shape[1] * e); h = int(r.shape[0] * e); r = cv2.resize(r, (w, h), interpolation=cv2.INTER_AREA); o_ = np.zeros((H, W, 4), np.uint8); x0, y0 = int(x - w / 2), int(y - h); sx = slice(max(0, x0), min(W, x0 + w)); sy = slice(max(0, y0), min(H, y0 + h)); o_[sy, sx] = r[sy.start - y0:sy.stop - y0, sx.start - x0:sx.stop - x0]; return pegar(f, o_, 4)
    def cuadro(u, t, D):
        f = degradado(W, H, [(0, (10, 22, 52)), (.5, (16, 40, 84)), (1, (8, 18, 44))])
        for i in range(12): cv2.line(f, (0, 160 * i + int(t * 12) % 160), (W, 160 * i + int(t * 12) % 160), (92, 60, 34), 1, cv2.LINE_AA); cv2.line(f, (160 * i, 0), (160 * i, H), (92, 60, 34), 1, cv2.LINE_AA)
        A, B = (400, 1150), (770, 560); mete(f, a, A[0], A[1] + 60, .60); mete(f, b, B[0], B[1] + 60, .55, True); q = ss(u, .10, .4)
        for i in range(int(18 * q)): k = (i + .5) / 18; x, y = A[0] + (B[0] - A[0]) * k, A[1] - 120 + (B[1] + 90 - A[1] + 120) * k; cv2.circle(f, (int(x), int(y)), 8, (90, 210, 255), -1, cv2.LINE_AA)
        for i in range(3):
            e = (t * .8 + i / 3) % 1; cv2.ellipse(f, (B[0] - 30, B[1] - 40), (int(40 + 330 * e),) * 2, 0, 95, 175, tuple(float(x) * (1 - e) + 60 * e for x in (255, 225, 120)), 7, cv2.LINE_AA)
        f = letra(f, "30 KM", 790, 120, AM, (u - .3) * 9, 700); f = letra(f, "TITANIC", 1215, 60, BL, 1, 400); f = letra(f, "CALIFORNIAN", 330, 56, BL, 1, 770); f = cam2d(f, 1.0 + .06 * u); vineta(f, .4); return f
    return cuadro
# ---------- la cuenta: 2,224 personas contra 1,178 lugares
def _icono():
    s = np.zeros((64, 48), np.uint8); cv2.circle(s, (24, 14), 11, 255, -1, cv2.LINE_AA); cv2.ellipse(s, (24, 56), (20, 28), 0, 180, 360, 255, -1, cv2.LINE_AA); return cv2.resize(s, (17, 22), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.
def cuenta(modo):
    escena(W, H, 1); ic = _icono(); CO, RE = 44, 50; r = np.random.default_rng(4); xs = 540 + (np.arange(CO) - (CO - 1) / 2) * 23.2; ys = 1292 - np.arange(RE) * 18.4; orden = r.random(CO * RE); vigila({}, {}); fo = degradado(W, H, [(0, (12, 20, 48)), (1, (6, 10, 28))])
    def cuadro(u, t, D):
        f = fo.copy(); N = CO * RE
        if modo == "lugares": tot = int(N * ss(u, 0, .22)); ve = int(1178 / 2224 * N * ss(u, .42, .72)); oro = 0; rj = u > .74
        else: tot = N; ve = int(712 / 2224 * N * 1); oro = int((1178 - 712) / 2224 * N * ss(u, .22, .62)); rj = True
        for i in range(tot):
            x, y = xs[i % CO], ys[i // CO]; c = (np.float32((150, 230, 120)) if i < ve else np.float32((80, 200, 255)) if i < ve + oro else np.float32((92, 84, 214)) * (.75 + .25 * math.sin(t * 6 + orden[i] * 6)) if rj else np.float32((236, 228, 222))); y += 0 if not (ve <= i < ve + oro) else -5 * abs(math.sin(t * 7 + orden[i] * 6))
            x0, y0 = int(x - 8), int(y - 11); R = f[y0:y0 + 22, x0:x0 + 17]; R[:] = R * (1 - ic[..., None]) + c * ic[..., None]
        vineta(f, .3)
        if modo == "lugares": f = letra(f, "2,200 PERSONAS", 110, 104, BL, (u - .02) * 12); return letra(f, "1,178 LUGARES", 226, 108, VE, (u - .44) * 9)
        f = letra(f, "SE SALVARON UNOS 700", 110, 78, VE, u * 12 + .3); return letra(f, "+400 PERSONAS", 212, 124, DO, (u - .30) * 9)
    return cuadro
# ---------- los botes
def bote(modo):
    der = modo not in ("izq",); LX, LY, LZ = 1.96, 2.35, .28; n = set_botes(bx=LX); s = bpy.context.scene; L = nodo((LX, LY, LZ)); FI = [-1.50, -.88, -.26, .36, .98, 1.60, 2.22, 2.84, 3.46, 4.08, 4.70]; lancha(L, 4.55, 1.385, .74, [y - LY + .10 for y in FI]); limpia(); p = genio(); cel((50, 0, -35)); cerca = modo in ("cuenta", "salvo")   # 9.1 x 2.77 m, como los reales
    KS = (0, 4, 6, 8, 10, 2) if modo == "izq" else (0, 3, 4, 5, 6, 7); lleno = modo in ("llenos", "fin"); XS = (-1.0, -.5, 0., .5, 1.0); AN = lambda y: max(.05, 1 - abs((y - (.62 if y < .3 else 0) - LY) / 4.55) ** 2.6) * 1.385 - .30
    pide = [(x, y) for y in FI[4:] for x in XS if abs(x) <= AN(y)][:28]   # las 28 personas, de la segunda fila hacia atrás
    libres = [(x, y) for y in FI[1:4] for x in (XS if y > .3 else (-.52, 0., .52) if y > -.5 else (-.26, .26)) if abs(x) <= AN(y) + .02]; libres = [q for q in libres if q != (-1.0, .36) and q != (-.5, .36)]
    PLZ = pide + (libres + ([(-.68, .36)] if modo == "llenos" else []) if lleno else []); PLZ.sort(key=lambda q: (abs(q[1] - (.98 if not lleno else -.6)), q[0])); G = []; COP = []
    def copia(e, x, y):
        c = nodo()
        for o in [o for o in bpy.data.objects if o.parent == e.n]: q = o.copy(); bpy.context.scene.collection.objects.link(q); q.parent = c; [q.modifiers.remove(m) for m in list(q.modifiers) if m.type == 'SOLIDIFY' and y > 1.8]
        c["dx"], c["dy"] = x - e.off[0], y - e.off[1]; return c
    for (x, y), k in zip(PLZ, KS): e = extra(k, chaleco=True, det=0 if modo not in ("salvo", "cuenta") else 1); e.off = (x, y); G.append(e)
    rq = random.Random(11); bpy.context.view_layer.update()
    for i, (x, y) in enumerate(PLZ[len(G):]): e = G[(i * 5 + i // 6 * 2 + 1) % len(G)]; COP.append((e, copia(e, x + rq.uniform(-.05, .05), y + rq.uniform(-.06, .06)), rq.uniform(-14, 14)))
    of = marinero(0 if modo == "izq" else 1) if modo in ("izq", "der", "llena") else None; dama = extra(2, chaleco=True) if modo in ("izq", "llena") else None; fan = [extra(k, chaleco=False, det=0) for k in ((2, 1, 4, 3, 6) if modo == "vacios" else ())]; C2 = [cuerda(.016), cuerda(.016)]
    v = dict(izq=((.05, -4.9, 1.85), (.42, 0, 1.12), 28), der=((.05, -4.9, 1.85), (.42, 0, 1.12), 28), primero=((1.05, -5.6, 3.7), (1.86, .9, .98), 30), salvo=((.55, -2.7, 1.75), (1.05, .5, .98), 40), cuenta=((.55, -2.7, 1.75), (1.05, .5, .98), 40), vacios=((1.05, -5.5, 3.9), (1.84, .5, .92), 30), llenos=((1.05, -5.6, 3.9), (1.86, .5, .80), 30), baja=((.0, -4.9, 1.95), (.55, 0, 1.12), 29), llena=((.0, -4.9, 1.95), (.55, 0, 1.12), 29), fin=((1.0, -4.9, 3.5), (1.66, .3, .95), 32))[modo]
    camara(s, *v, -2); hz = horizonte(); fijo = ren(n); base = mar(noche(hz, 4), hz, MA, MB); zt = p.J["foot_l.head"].z
    vigila({"genio": p, **{f"pasajero{i}": e for i, e in enumerate(G)}, **({"oficial": of} if of else {}), **({"dama": dama} if dama else {})}, {"cubierta": n, "bote": L}, {("dama", "oficial"): .03, ("dama", "genio"): .03})
    def sienta(e, x, y, dz, t, f=0., **k): e.pose(**{**dict(pos=(x, y, -.13 + dz), cad=(0, .05, -.50), pi=(-.07, -.34, zt), pd=(.07, -.34, zt), ri=(-.2, -1, .5), rd=(.2, -1, .5), mi=(-.15, -.36, .73), md=(.15, -.36, .73), cab=(0, 0, 10 * math.sin(t * .8 + f)), cejas=.9, parp=parpadea(t, 2.9, f)), **k})
    HX, HY = LX - .70, .36   # asiento del genio, el más cercano a la cámara
    FA_ = []
    def cuadro(u, t, D):
        f = base.copy(); brillos(f, hz, 50, 3, t=t); pr = parpadea(t, 2.4); dz = .012 * math.sin(t * 1.7); vis = []; w = math.sin(t * 10)
        if modo in ("izq", "der"):
            u1 = .42 if modo == "izq" else .40; x1 = -.66 if modo == "izq" else -.70; x = K(u, (0, -2.1), (u1, x1))
            if u < u1: d0 = (x1 + 2.1) / (u1 * D); MR.aplica(p, 'correr2', t, .0, d0 / MR.vel('correr2', p), pos=(x, 0, 0), yaw=88, cejas=.6, boca=.3)
            elif modo == "izq": q = ss(u, u1, u1 + .12); p.pose(pos=(x - .06 * q, 0, 0), yaw=78, tr=(-7 * q, 0, 0), cab=(-4, 0, -14), cejas=.9, boca=.3, parp=pr, mi=(-.32, -.30, 1.12), md=(.32, -.30, 1.14), ci=(-.8, .3, -.5), cd=(.8, .3, -.5), puno=(.14, .14))
            else: q = ss(u, u1, .56); p.pose(pos=(x, 0, 0), yaw=78 - 20 * q, cab=(-6 * q, 0, -10), cejas=.5, boca=.35, parp=pr, mi=(-.34, -.30, 1.10), md=(.34, -.30, 1.10), ci=(-.8, .3, -.5), cd=(.8, .3, -.5), puno=(.14, .14))
            if modo == "izq": q = ss(u, .30, .42); of.pose(pos=(.06, .50, 0), yaw=-74, cejas=-.6, boca=.2 + .4 * abs(math.sin(t * 9)) * q, parp=pr, cab=(-3, 0, 12), mi=(-.26, -.05, .92), md=tuple(V((.26, -.05, .92)) * (1 - q) + V((.16, -.56, 1.40)) * q), dd=((0, -.25, 1), (-1, 0, 0)) if q > .4 else None, cd=(.7, .2, -.7), puno=(.4, .05)); sienta(dama, LX - .70, .36, dz, t); vis += [dama.n]
            else: q = ss(u, .46, .58); of.pose(pos=(-.02, .95, 0), yaw=-38, cejas=.15, boca=.15 + .3 * abs(math.sin(t * 9)) * q, parp=pr, cab=(0, 0, -8 + 10 * w * .2), mi=(-.26, -.05, .92), md=tuple(V((.26, -.05, .92)) * (1 - q) + V((.60, -.16, 1.24 + .03 * w)) * q), dd=((1, -.1, .15), (0, -.3, 1)) if q > .4 else None, cd=(.5, .3, -.8), puno=(.4, .08))
            vis += [p.n, of.n]
        elif modo in ("primero", "llenos", "fin"):
            p.n.location = (0, 90, 0)
        elif modo == "salvo": q = ss(u, .30, .5); sienta(p, HX, HY, dz, t, cejas=.35 - .1 * q, boca=.2 + .35 * q, cab=(-10 * q, 0, -14), ojos=(0, .3 * q), mi=tuple(V((-.15, -.36, .73)) * (1 - q) + V((-.34, -.20, 1.37 + .03 * w)) * q), md=tuple(V((.15, -.36, .73)) * (1 - q) + V((.34, -.20, 1.37 - .03 * w)) * q), di=((0, -.1, 1), (1, 0, 0)) if q > .5 else None, dd=((0, -.1, 1), (-1, 0, 0)) if q > .5 else None, ci=(-1, .1, -.2), cd=(1, .1, -.2), puno=(.75, .75), expr={"mouth-corner-puller": .6 * q} if "mouth-corner-puller" in p.nx else None); vis += [p.n]
        elif modo == "cuenta": q = ss(u, .15, .5); sienta(p, HX, HY, dz, t, cejas=.1 + .5 * q, boca=.04, cab=(6 * q, 0, K(u, (0, -14), (.3, -30), (.6, 24), (1, 6))), ojos=(K(u, (0, 0), (.3, -.9), (.6, .9), (1, 0)), 0)); vis += [p.n]
        elif modo == "vacios": p.n.location = (0, 90, 0); sienta(p, HX, HY, dz, t, cejas=.9, boca=.08, cab=(10, 0, 30)); vis += [p.n]
        elif modo == "baja":
            j = K(u, (.30, 0.), (.42, .22), (.66, 1.)); a = V((HX, HY, -.13)); b = V((-.42, .02, 0)); c_ = a + (b - a) * j + V((0, 0, .62 * math.sin(math.pi * min(1, j)))) ; st = ss(u, .14, .30); ai = math.sin(math.pi * j); la = ss(u, .62, .70) * (1 - ss(u, .70, .84))
            if u < .30: sienta(p, HX, HY, dz, t, cad=(0, .05 * (1 - st), -.50 * (1 - st)), pi=(-.09, -.34 * (1 - st), zt), pd=(.09, -.34 * (1 - st), zt), mi=(-.26, -.34 * (1 - st) - .1, .78 + .15 * st), md=(.26, -.34 * (1 - st) - .1, .78 + .15 * st), cab=(0, 0, -20 * st), cejas=-.2 * st, boca=.05)
            else: yw = K(u, (.30, 0), (.42, -85), (.66, -85), (.86, 40)); p.pose(pos=tuple(c_), yaw=yw, cad=(0, 0, -.06 - .20 * la), tr=(12 * ai + 14 * la, 0, 0), pi=(-.10, -.40 * ai, zt + .20 * ai), pd=(.10, .34 * ai, zt + .30 * ai), pie=(-8 * ai, 38 * ai), mi=(-.42, -.20, 1.10 + .30 * ai), md=(.42, -.20, 1.10 + .30 * ai), ci=(-.7, .3, -.5), cd=(.7, .3, -.5), puno=(.2, .2), cejas=.1, boca=.1, cab=(0, 0, -6), parp=pr)
            vis += [p.n]
        elif modo == "llena":
            q = K(u, (0, 0.), (.34, 1.), (.40, 1.)); y_ = .10; k = ss(u, .30, .75); p.pose(pos=(-.60, .10, 0), yaw=72, cejas=-.15, boca=.25 + .5 * abs(w), parp=pr, tr=(7, 0, 0), cab=(-3, 0, -18), mi=(-.34, -.40, 1.18 + .05 * w), md=(.30, -.56, 1.30 + .04 * w), dd=((.15, -1, .15), (-.3, 0, 1)), ci=(-.8, .3, -.5), cd=(.8, .3, -.5), puno=(.14, .10))
            sienta(dama, LX - .70, .36, dz, t, cejas=.5); of.pose(pos=(-.02, 1.35, 0), yaw=55, mi=(-.30, -.42, 1.42 + .04 * w), di=((.1, -1, .4), (.6, 0, .6)), md=(.27, -.1, .93), cejas=.3, boca=.3 * abs(w), puno=(.15, .5), parp=pr); vis += [p.n, dama.n, of.n]
        bj = -2.4 * ss(u, .55, 1.25) if modo == "baja" else 0.
        for i, e in enumerate(G): sienta(e, LX + e.off[0], e.off[1], dz + bj, t, i * 1.7, **(dict(cab=(-8, 0, -34)) if modo == "baja" and u > .4 else {}))
        for e, c, gi in COP: c.location = e.n.location + V((c['dx'], c['dy'], 0)); c.rotation_euler = (0, 0, e.n.rotation_euler.z + math.radians(gi * .5))
        L.location.z = LZ + dz + bj; vis += [e.n for e in G] + [c for _, c, _ in COP] + [L]
        for q_, (y, z2) in zip(C2, ((LY - 2.35, 6.5), (3.4, 2.37))): liga(q_, (LX, y, LZ + dz + bj + .12), (LX - .03, y, z2)); vis += [q_] if y > 0 else []
        pegar(f, fijo, 0); pegar(f, ren(*vis), 4)
        if modo == "llenos": pass
        if modo in ("vacios", "fin"):   # asientos vacíos: siluetas de luz
            Q = fan if modo == "vacios" else [p]
            if modo == "vacios":
                if "fant" not in L:
                    L["fant"] = 1; FA_.clear()
                    for i, e in enumerate(Q): e.off = libres[i * 3 % len(libres)]
                    bpy.context.view_layer.update(); us = [e.off for e in Q]; FA_.extend([(Q[i % len(Q)], copia(Q[i % len(Q)], x, y)) for i, (x, y) in enumerate([q for q in libres if q not in us])])
            for i, e in enumerate(Q): x, y = e.off if modo == "vacios" else (HX - LX, HY); sienta(e, LX + x, y, dz, t, i, cejas=0, boca=0)
            for e, c in (FA_ if modo == "vacios" else []): c.location = e.n.location + V((c["dx"], c["dy"], 0))
            q0 = ren(*vis); q = ren(*vis, *[e.n for e in Q], *([c for _, c in FA_] if modo == 'vacios' else [])); q[..., 3] = cv2.blur((np.abs(q[..., :3].astype(int) - q0[..., :3]).max(-1) > 6).astype(np.uint8) * 255, (3, 3)); lu = cv2.cvtColor(q[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255.; yo_ = cv2.GaussianBlur(ren(p.n)[..., 3], (0, 0), 2)[..., None].astype(np.float32) / 255. if modo == "vacios" else 0.; al = q[..., 3:].astype(np.float32) / 255. * (1 - .85 * yo_) * ss(u, .16, .42) * ((.62 if modo == 'vacios' else .80) + .12 * math.sin(t * 5)); co = np.float32((255, 214, 130)) if modo == "vacios" else np.float32((150, 235, 255)); bo = cv2.resize(cv2.GaussianBlur(cv2.resize(q[..., 3], (W // 4, H // 4)), (0, 0), 7), (W, H)).astype(np.float32)[..., None] / 255.; f += bo * co * .28 * ss(u, .16, .42); f = f * (1 - al) + (co * (.45 + .75 * lu)) * al
        if modo == "izq": f = f[:, ::-1].copy()   # izquierda = bote a la izquierda de la pantalla
        if modo == "cuenta": f *= np.float32((.95, .86, .82)); cuentas(f, t + 2, .75 * ss(u, .2, .5), R=((240, 420), (840, 380), (230, 620), (860, 600), (250, 240), (820, 200)), v=1.7)
        f = cam2d(f, 1.03 + (.10 if cerca else .06) * u); vineta(f, .42)
        if modo == "izq": f = letra(letra(f, "PLAN 3 · IZQUIERDA", 120, 88, BL, u * 12), "SOLO MUJERES Y NIÑOS", 232, 84, RO, (u - .45) * 9)
        elif modo == "der": f = letra(letra(f, "DERECHA", 120, 100, BL, u * 12), "SÍ SUBEN HOMBRES", 240, 96, VE, (u - .50) * 9)
        elif modo == "primero": f = letra(letra(f, "CABEN 65", 120, 112, BL, (u - .20) * 9), "VAN 28", 250, 136, RO, (u - .62) * 9)
        elif modo == "salvo": f = letra(f, "¡SE SALVÓ!", 140, 150, VE, (u - .34) * 10)
        elif modo == "vacios": f = letra(letra(f, "CASI 40", 120, 126, CI, (u - .28) * 9), "LUGARES VACÍOS", 258, 96, BL, (u - .5) * 9)
        elif modo == "baja": f = letra(f, "SE BAJA", 140, 150, AM, (u - .66) * 11)
        elif modo == "llena": f = letra(f, "¡SUBAN!", 140, 150, AM, (u - .12) * 11)
        elif modo == "fin": f = letra(letra(f, "¿TÚ TE HABRÍAS", 130, 104, BL, u * 10), "BAJADO?", 256, 136, AM, (u - .3) * 9)
        return f
    return cuadro
def caras():
    """¡Tú! ¡Tú! ¡Y tú!: tres pasajeros, un corte cada uno."""
    k = min(2, max(0, KC[0] - 1)); n = nodo(); J.bloque((0, 2.2, 1.4), (4, .05, 3), tono(*BLC), n, 0)
    for x in (-1.2, -.2, .8): J.bloque((x, 2.14, 1.62), (.30, .02, .34), plano(CAL), n, .01)
    p = [lambda: extra(4, det=1, chaleco=True), lambda: extra(3, det=1, chaleco=True, edad=.8, pelo=("d8d6d2", "a9a8b2", "6e6d80")), lambda: extra(6, det=1, chaleco=True, edad=.05, gorro=None, pelo=("c98a45", "95602f", "4f3020"), piel=("f6c6a4", "d99f7e", "9a6250"), saco=("3f7a5a", "2a563f", "163024"), pan=("3f7a5a", "2a563f", "163024"), rasgos=RAS[1])][k](); limpia(); cel((54, 0, (38, -30, 34)[k])); camara(bpy.context.scene, (.1, -1.9, 1.60), (0, 0, 1.44), 56); fo = cv2.GaussianBlur(pegar(np.full((H, W, 3), 60, np.float32), ren(n), 0), (0, 0), 14) * np.float32((.62, .50, .46)); vigila(dict(pasajero=p), {}); U0 = CORTES[17][KC[0]][0] if 17 in CORTES and KC[0] else 0.
    def cuadro(u, t, D):
        e = max(0., (u - U0) * D); q = ss(e, 0, .16); p.pose(yaw=(-10, 12, -6)[k], cab=(-5 * q, 0, (14, -16, 8)[k] * (1 - q)), cejas=.4 + .8 * q, boca=.10 + .35 * q, ojos=(0, 0), mi=(-.10, -.30, 1.10 + .12 * q), di=((.5, -.1, 1), (.3, -1, 0)), md=(.29, -.08, .95), ci=(-.8, .2, -.5), puno=(.12, .4)); f = fo.copy(); pegar(f, ren(p.n), 5); f = cam2d(f, 1.22 - .12 * q); vineta(f, .45); return letra(f, ("¡TÚ!", "¡TÚ!", "¡Y TÚ!")[k], 140, 180, AM, e * 9 + .3)
    return cuadro
def llenar(): return bote("llena") if KC[0] == 0 else caras()
# ---------- orden de las tomas y cortes de cámara
Z.TOMAS[:] = [lambda: retrato("gancho") if KC[0] == 0 else mundo("choque"), despierta, lambda: puente("lejos"), lambda: puente("no") if KC[0] == 0 else puente("cerca"), lambda: radio("pide"), lambda: mapa() if KC[0] == 0 else radio("calla"), litera, lambda: mundo("pega"), lambda: retrato("piensa"), lambda: cuenta("lugares"), lambda: bote("izq"), lambda: bote("der"), lambda: bote("primero"), lambda: bote("salvo"), lambda: bote("cuenta"), lambda: bote("vacios"), lambda: bote("baja"), llenar, lambda: cuenta("mas"), lambda: con({"SE PARTE EN DOS": "2:20 A. M."}, Z.rompe), lambda: con_letra(Z.popa("loop"), "YA NO HAY LUGAR", 130, 104, AM), lambda: mudo(lambda: Z.popa("hunde")) if KC[0] == 0 else bote("llenos"), lambda: bote("fin")]
CORTES = {0: [(0, 1, .5, .5), (.52, 1, .5, .5)], 1: [(0, 1, .5, .5), (.42, 1.45, .5, .38), (.72, 1, .5, .5)], 2: [(0, 1, .5, .5), (.50, 1.14, .5, .42)], 3: [(0, 1.5, .66, .40), (.30, 1, .5, .5), (.74, 1.7, .30, .56)], 4: [(0, 1, .5, .5), (.5, 1.4, .60, .42)], 5: [(0, 1, .5, .5), (.44, 1, .5, .5), (.72, 1.4, .5, .42)], 6: [(0, 1, .5, .5), (.5, 1.45, .40, .50)], 8: [(0, 1, .5, .5), (.5, 1.3, .5, .42)], 10: [(0, 1, .5, .5), (.44, 1.5, .42, .42), (.78, 1, .5, .5)], 11: [(0, 1, .5, .5), (.46, 1.4, .42, .42)], 12: [(0, 1, .5, .5), (.55, 1.35, .5, .55)], 14: [(0, 1, .5, .5), (.5, 1.5, .5, .42)], 15: [(0, 1, .5, .5), (.5, 1.25, .5, .5)], 16: [(0, 1.5, .62, .48), (.28, 1, .5, .5)], 17: [(0, 1, .5, .5), (.46, 1, .5, .5), (.61, 1, .5, .5), (.76, 1, .5, .5)], 20: [(0, 1, .5, .5), (.5, 1.6, .5, .37)], 21: [(0, 1.25, .5, .42), (.48, 1, .5, .5)]}
Z.CORTES.clear(); Z.CORTES.update(CORTES)
if __name__ == "__main__": Z.principal()
