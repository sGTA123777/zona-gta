# Titanic en estilo cómic: casco con forma real (secciones), franja, cubiertas, ventanas encendidas, 4 chimeneas, mástiles y botes. Proa hacia +X, eslora 20.
from comic3d import *
import bmesh
def cil(a, b, ra, rb=None):
    L = cap(a, b, ra, rb)
    for o in L[1:]: bpy.data.objects.remove(o)
    return L[0]
def barco(padre=None):
    neg, bla, buf, roj = tono("343a52", "20243a", "10121f"), tono("f3ecd9", "b9bcd0", "6a719a"), tono("e3a04a", "b87432", "6e3f2c"), tono("a83a32", "7c2830", "431a26"); luz = plano("ffd98a")
    def malla(n, V_, F, m, g):
        me = bpy.data.meshes.new(n); me.from_pydata(V_, [], F); me.update(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        me.materials.append(m); linea(o, g); o.parent = padre; return o
    N = 40; X = [-10 + 20 * i / N for i in range(N + 1)]
    def an(x): u = (x + 10) / 20; return 1.08 * min(1, (u / .16) ** .5 if u < .16 else 1) * (1 if u < .66 else max(0.02, 1 - ((u - .66) / .34) ** 1.9))
    def al(x): return 1.0 + .3 * max(0, (x - 3) / 7) ** 2 + .2 * max(0, (-x - 5) / 5) ** 2
    def casco(z0, z1, m, g, inf=.0):
        P = []; F = []
        for x in X:
            a = an(x); zt = al(x) * z1 if z1 > 0 else z1; cur = .55 if z0 < -.9 else .93
            for y, z in ((-a, zt), (-a * .98, (z0 + zt) / 2), (-a * cur, z0), (a * cur, z0), (a * .98, (z0 + zt) / 2), (a, zt)): P.append((x, y + inf * (1 if y > 0 else -1), z))
        for i in range(N):
            for j in range(6): F.append((i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j))
        F += [tuple(range(6)), tuple(N * 6 + j for j in range(6))]; return malla("casco", P, F, m, g)
    casco(-.3, 1.0, neg, .035); casco(-1.25, -.3, roj, .035); casco(.9, 1.03, plano("e8c06a"), 0, .012)
    def caja(c, r, m, g=.025):
        x, y, z = c; a, b, h = r; P = [(x + i * a, y + j * b, z + k * h) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        return malla("c", P, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, g)
    for (x, l, b, z) in ((-.2, 6.6, .92, 1.17), (0, 6.1, .86, 1.47), (.2, 5.6, .78, 1.75)):
        caja((x, 0, z), (l, b, .13), bla)
        for i in range(int(l * 5)):
            for s in (-1, 1): caja((x - l + .22 + i * .39, s * (b + .012), z), (.085, .012, .05), luz, 0)
    caja((-8.4, 0, 1.3), (1.0, .55, .16), bla); caja((5.2, 0, 2.0), (.45, .72, .14), bla)
    for i in range(46):
        for s in (-1, 1):
            for zz in (.62, .22): x = -8.8 + i * .37; caja((x, s * (an(x) + .012), zz), (.045, .012, .045), luz, 0) if x < 6.6 else None
    for x in (-3.9, -1.35, 1.2, 3.75):
        for (z0, z1, m) in ((1.85, 3.75, buf), (3.72, 4.25, neg)):
            o = solo([cil((x - z0 * .13, 0, z0), (x - z1 * .13, 0, z1), .36)], m, .03, padre)[0]; o.scale = (1.25, .85, 1)
    for x, h in ((7.6, 5.2), (-7.4, 4.9)): solo([cil((x, 0, 1), (x - h * .1, 0, h), .05, .03)], tono("b98a52"), .02, padre)
    for i in range(8):
        for s in (-1, 1): solo(eli(((-4.6 if i < 4 else 1.9) + (i % 4) * .85, s * .84, 2.0), (.33, .11, .1)), bla, .02, padre)
