# Revisor de choques: mide cuántos milímetros se mete una cosa en otra, cuadro por cuadro.
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
CACHE = {}
def _sol(o, dg):
    e = o.evaluated_get(dg); me = o.data if not [m for m in o.modifiers if m.type != 'SOLIDIFY'] else e.to_mesh(); n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", P); M = np.array(o.matrix_world); P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; return P, [list(p.vertices) for p in me.polygons]
class Cuerpo:
    def __init__(s, nombre, P, F): s.n, s.P = nombre, P; s.F = F; s.b = BVHTree.FromPolygons(P.tolist(), [list(dict.fromkeys(f)) for f in (F.tolist() if hasattr(F, "tolist") else F)]); s.lo, s.hi = P.min(0), P.max(0)
def hondo(A, B):
    if (A.lo > B.hi).any() or (B.lo > A.hi).any(): return 0., None
    ov = A.b.overlap(B.b)
    if not ov: return 0., None
    m, w = 0., None; vis = set()
    for X, Y, k in ((A, B, 0), (B, A, 1)):
        for i in {o[k] for o in ov}:
            for v in X.F[i]:
                if (k, v) in vis: continue
                vis.add((k, v)); p = V(X.P[v]); q, n, _, d = Y.b.find_nearest(p, .25)
                if q is not None and (p - q).dot(n) < 0 and d > m: m, w = d, p
    return m, w
def revisa(personas, otros, permitido=None, minimo=.016):
    """personas = {nombre: Persona}; otros = {nombre: [objetos]}. permitido = {(a, b): tolerancia en m}."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); C = []; R = []
    for n, p in personas.items():
        C.append((n, "p", Cuerpo(n, *p.solido())))
        for L in "lr":   # sus propias manos contra su cuerpo
            h = Cuerpo(n + " mano", *p.solido(("mano" + L,))); t = [x for x in ("saco", "vest", "piel", "falda", "mandil", "pantalon") if any(q["t"] == x and not q["o"].get("no") for q in p.p)]
            for x in t:
                d, w = hondo(h, Cuerpo(n, *p.solido((x,)))); tol = (permitido or {}).get((n, "mano-" + x), minimo)
                if d > tol: R.append((round(d * 1000), n + ".mano" + L, n + "." + x, tuple(round(c, 2) for c in w)))
        hay = {q["t"] for q in p.p if not q["o"].get("no")}   # piezas del mismo personaje entre sí: lentes, audífonos y gorra contra cara, pelo y ropa
        for a_, contra, tol in (("lentes", ("piel", "mechon", "ceja", "saco", "cuello"), .0035), ("gorro", ("saco", "cuello"), .003), ("medalla", ("galon",), .003)):
            if a_ in hay:
                A_ = Cuerpo(n + "." + a_, *p.solido((a_,)))
                for b_ in contra:
                    if b_ in hay:
                        d, w = hondo(A_, Cuerpo(n + "." + b_, *p.solido((b_,))))
                        if d > tol: R.append((round(d * 1000), n + "." + a_, n + "." + b_, tuple(round(c, 2) for c in w)))
        for f, (c, e) in p.fin.items():
            if e > .035: R.append((round(e * 1000), n + ".alcance-" + f, "no llega", tuple(round(x, 2) for x in c)))
    for n, L in otros.items():
        if not L: continue
        k = (n, tuple(round(x, 4) for o in L[:1] for r in o.matrix_world for x in r), len(L))
        if k not in CACHE:
            P, F, m = [], [], 0
            for o in L: a, b = _sol(o, dg); P.append(a); F += [[v + m for v in f] for f in b]; m += len(a)
            CACHE.clear() if len(CACHE) > 60 else None; CACHE[k] = Cuerpo(n, np.concatenate(P), F)
        C.append((n, "o", CACHE[k]))
    for i, (a, ta, A) in enumerate(C):
        for b, tb, B in C[i + 1:]:
            if ta == tb == "o": continue
            d, w = hondo(A, B); tol = (permitido or {}).get((a, b), (permitido or {}).get((b, a), minimo))
            if d > tol: R.append((round(d * 1000), a, b, tuple(round(c, 2) for c in w)))
    return sorted(R, reverse=True)
