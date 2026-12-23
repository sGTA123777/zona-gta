# Titanic a escala (eslora 20 = 269 m; flotación z=0) según fotos: casco con popa en voladizo, timón, 3 hélices, ventanas por cubierta, 4 chimeneas inclinadas, mástiles finos, 16 botes con pescantes.
from comic3d import *
import bmesh, random
def malla(P, F, m, g, padre):
    me = bpy.data.meshes.new("m"); me.from_pydata(P, [], F); me.update(); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.materials.append(m); linea(o, g); o.parent = padre; return o
def caja(c, r, m, padre, g=.012):
    x, y, z = c; a, b, h = r; P = [(x + i * a, y + j * b, z + k * h) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; return malla(P, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, g, padre)
def palo(a, b, r, m, padre, g=.008, r2=None):
    L = cap(a, b, r, r2)
    for o in L[1:]: bpy.data.objects.remove(o)
    return solo([L[0]], m, g, padre)[0]
HEL = []   # aspas de las hélices: (objeto, centro)
def titanic(padre, luces=True, hospital=False):
    """hospital=True: Britannic en 1916, casco blanco con franja verde, tres cruces rojas y chimeneas amarillas completas."""
    neg, bla, buf, roj, mad = tono("2f364e", "1d2136", "0f111d"), tono("eee6d6", "b3b7cc", "656c94"), tono("d99a4e", "ad6d33", "643a2c"), tono("99342e", "712530", "3b1724"), tono("b88a5a", "8d6440", "523829")
    tapa = buf if hospital else neg; HEL.clear()
    if hospital: neg = tono("f2efe6", "bcc3d6", "707a9c")
    N = 60; X = [-10 + 20 * i / N for i in range(N + 1)]
    def an(x):
        u = (x + 10) / 20; return 1.04 * (min(1, (u / .17)) ** .55 if u < .17 else 1) * (1 if u < .68 else max(.015, 1 - ((u - .68) / .32) ** 1.8))
    def top(x): return 1.02 + .24 * max(0, (x - 2) / 8) ** 2 + .13 * max(0, (-x - 4) / 6) ** 2
    def bot(x): return -.78 if x > -8.3 else -.78 + (1.12 * ((-x - 8.3) / 1.7) ** .7)
    def tira(f0, f1, m, g, inf=0., x0=-10):
        XX = [x for x in X if x >= x0]; P = []; F = []; n = len(XX)
        for x in XX:
            a = an(x) + inf; z0, z1 = f0(x), max(f1(x), f0(x) + .001); q = lambda z: a * (1 if z > .1 else max(.3, 1 - .5 * ((.1 - z) / .88) ** 2.2) * (1 if x > -7.4 else max(.12, 1 - ((-x - 7.4) / 2.6) * (.95 if z < .2 else .1))))
            for y, z in ((-1, z1), (-1, (z0 + z1) / 2), (-1, z0), (1, z0), (1, (z0 + z1) / 2), (1, z1)): P.append((x, y * q(z), z))
        for i in range(n - 1):
            for j in range(6): F.append((i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j))
        return malla(P, F + [tuple(range(6)), tuple((n - 1) * 6 + j for j in range(6))], m, g, padre)
    tira(lambda x: max(bot(x), .02), top, neg, .018); tira(bot, lambda x: min(.02, .02) if bot(x) < .02 else bot(x), roj, .018, x0=-9.35); tira(lambda x: top(x) - .035, lambda x: top(x) + .005, plano("dcae5a"), 0, .006)
    tira(lambda x: top(x), lambda x: top(x) + .02, mad, 0, -.03)
    # superestructura: cubiertas B, A y de botes
    Q = []; TT = {}
    def quad(x, y, z, a, h, s): Q.extend([(x - a, y + s * .004, z - h), (x + a, y + s * .004, z - h), (x + a, y + s * .004, z + h), (x - a, y + s * .004, z + h)])
    for x0, x1, b, z, h, paso in ((-5.1, 5.3, 1.0, 1.15, .13, .15), (-4.7, 5.0, .97, 1.38, .1, .19), (-4.6, 4.6, .9, 1.55, .07, .3)):
        caja(((x0 + x1) / 2, 0, z), ((x1 - x0) / 2, b, h), bla, padre); x = x0 + .12
        while x < x1 - .1:
            for s in (-1, 1): quad(x, s * b, z + .015, paso * .27, h * .42, s)
            x += paso
    caja((4.75, 0, 1.7), (.32, .96, .08), bla, padre); caja((4.6, 0, 1.66), (.5, .5, .1), bla, padre); caja((-8.7, 0, 1.24), (1.0, .62, .07), bla, padre); caja((-6.3, 0, 1.18), (.6, .5, .1), bla, padre)
    for i in range(int(18 / .17)):
        x = -9.0 + i * .17
        for zz in (.72, .5, .28):
            if (i * 7 + int(zz * 100)) % 9 != 0 and x < 8.6:
                for s in (-1, 1): quad(x, s * an(x), zz + (top(x) - 1.02), .022, .022, s)
    malla(Q, [tuple(range(i, i + 4)) for i in range(0, len(Q), 4)], plano("ffd58a" if luces else "3a4058"), 0, padre)
    for x in (-3.6, -1.2, 1.25, 3.7):
        o = palo((x, 0, 1.55), (x - .2, 0, 2.72), .27, buf, padre, .014); o.scale = (1.3, .92, 1); o = palo((x - .195, 0, 2.7), (x - .245, 0, 3.02), .272, tapa, padre, .014); o.scale = (1.3, .92, 1)
        for dy in (-.8, .8):
            for dx in (-.55, .45): palo((x - .2, dy * .3, 2.68), (x + dx, dy, 1.6), .006, neg, padre, 0)
    for x, h in ((6.7, 4.7), (-7.0, 4.5)):
        palo((x, 0, 1.1), (x - h * .07, 0, h), .042, mad, padre, .009, .016)
        for q in (-1.6, -.8, .8, 1.6): palo((x - h * .055, 0, h * .8), (x + q * .5, .55 if q > 0 else -.55, 1.15), .006, neg, padre, 0)
    palo((6.7 - .33, 0, 4.6), (-7.3, 0, 4.4), .006, neg, padre, 0)
    for s in (-1, 1):
        for x in [-4.3 + i * .42 for i in range(4)] + [2.7 + i * .42 for i in range(4)]:
            solo(eli((x, s * .93, 1.72), (.17, .055, .05)), bla, .008, padre)
            for d in (-.15, .15): palo((x + d, s * .86, 1.6), (x + d, s * .99, 1.86), .012, bla, padre, .004)
    for a, b in ((-9.75, -7.7),):
        for s in (-1, 1):
            for dz in (.06, .12): palo((a, s * an(a) * .95, top(a) + dz), (b, s * an(b) * .97, top(b) + dz), .007, bla, padre, 0)
    br = tono("c08a3e", "93612c", "4e3020")
    malla([(-8.95, -.03, -.75), (-8.95, .03, -.75), (-9.6, .03, -.6), (-9.6, -.03, -.6), (-9.0, -.03, .42), (-9.0, .03, .42), (-9.75, .03, -.05), (-9.75, -.03, -.05), (-9.35, -.03, .42), (-9.35, .03, .42)], [(0, 3, 7, 8, 4), (1, 5, 9, 6, 2), (0, 1, 2, 3), (3, 2, 6, 7), (7, 6, 9, 8), (8, 9, 5, 4), (4, 5, 1, 0)], neg, .014, padre)
    for y, x, z, r, n in ((0, -8.65, -.42, .3, 4), (-.55, -8.15, -.38, .42, 3), (.55, -8.15, -.38, .42, 3)):
        palo((x + .6, y * .85, z + .04), (x, y, z), .06, neg, padre, .008); solo(eli((x - .05, y, z), (.1, .07, .07)), br, .008, padre)
        for i in range(n): a = i * 2 * math.pi / n + .4; solo(eli((x, y + math.cos(a) * r * .55, z + math.sin(a) * r * .55), (.022, r * .5, r * .2), (a, 0, 0)), br, .008, padre); HEL.append((bpy.data.objects[-1] if 0 else bpy.context.object, (x, y, z)))
    if hospital:
        tira(lambda x: .50, lambda x: .67, tono("2f8f5a", "226b45", "123d2b"), 0, .012, x0=-9.0); Q = []
        for x0 in (-5.9, .2, 5.0):
            for s in (-1, 1):
                for a, b in ((.40, .125), (.125, .40)): Q.append([(x0 + i * a, s * (an(x0 + i * a) + .03), .585 + j * b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        malla([p for q in Q for p in q], [tuple(range(i, i + 4)) for i in range(0, len(Q) * 4, 4)], plano("d2323a"), 0, padre)
def crucero(padre):
    """HMS Hawke según su foto: casco bajo gris con espolón, dos chimeneas altas, dos palos y puente (sin armamento)."""
    gr, gc, osc, mad = tono("8b929e", "636b7c", "343a4c"), tono("a9afb8", "7c8494", "454c60"), tono("3a3f4e", "272b38", "14161f"), tono("b88a5a", "8d6440", "523829"); N = 40; P, F = [], []
    for i in range(N + 1):
        x = -4.4 + 8.8 * i / N; u = i / N; a = .66 * min(1, (u / .16)) ** .6 * (1 if u < .62 else max(.02, 1 - ((u - .62) / .38) ** 1.7)); t = .62 + .10 * max(0, (u - .7) / .3)
        for y, z in ((-1, t), (-1, .1), (-.55, -.55), (.55, -.55), (1, .1), (1, t)): P.append((x + (.16 * (1 if z < .2 else -.6) if i == N else 0), y * a, z))
    for i in range(N): F += [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for j in range(6)]
    malla(P, F + [tuple(range(6)), tuple(N * 6 + j for j in range(6))], gr, .016, padre); caja((-.1, 0, .78), (1.9, .42, .12), gc, padre); caja((2.15, 0, .92), (.38, .36, .26), gc, padre); caja((2.15, 0, 1.24), (.26, .42, .07), osc, padre); caja((-2.4, 0, .74), (.5, .3, .10), gc, padre)
    for x in (.95, -.35): palo((x, 0, .8), (x - .06, 0, 2.05), .20, gc, padre, .012); palo((x - .06, 0, 2.0), (x - .07, 0, 2.18), .205, osc, padre, .012)
    for x, h in ((1.75, 3.5), (-1.9, 3.2)): palo((x, 0, .8), (x - .1, 0, h), .035, mad, padre, .008, .014); palo((x - .08, -.45, h * .74), (x - .08, .45, h * .74), .012, mad, padre, 0)
