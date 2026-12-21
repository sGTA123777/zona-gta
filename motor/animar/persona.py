# Persona animable: se construye una vez (mallas fundidas) y cada cuadro solo mueve huesos. Brazos, piernas y falda se deforman; lo demás es rígido.
import comic3d, numpy as np
from comic3d import *
from mathutils import Matrix as Mx
import joughin as J
HOM, COD, MUN, CAD, ROD, TOB = [lambda s, p=p: V((s * p[0], p[1], p[2])) for p in ((.155, .025, 1.29), (.27, .05, 1.07), (.37, -.03, .855), (.075, .02, .86), (.09, -.03, .46), (.095, .02, .08))]
PEL_, CUELLO = V((0, .02, .92)), V((0, .02, 1.38))
def suave(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def marco(d, n): d = d.normalized(); n = (n - d * n.dot(d)).normalized(); return Mx((d, n, d.cross(n))).transposed()
def lleva(p0, M0, p1, M1): return Mx.Translation(p1) @ (M1 @ M0.transposed()).to_4x4() @ Mx.Translation(-p0)
class Persona:
    def __init__(s, saco=J.BLA, pan=J.PAN, piel=J.PIEL, pelo=J.PEL, bigote=True, chaleco=True, falda=False, abrigo=False, gorro=None, gesto="serio", fino=1.0, chef=False, manta=False, sombrero=("7a4a6a", "573450", "2f1d33")):
        s.n = bpy.data.objects.new("persona", None); bpy.context.scene.collection.objects.link(s.n); s.partes = []; s._v = set(); f0 = comic3d.FINO; comic3d.FINO = fino; J.PIEL_ACT = piel
        k = dict(padre=s.n); p = s.n; bla, pa, lona = tono(*saco), tono(*pan), tono(*J.LONA)
        fundir([eli((0, .02, 1.2), (.165, .1, .13)), eli((0, .012, 1.03), (.15, .102, .15)), eli((0, .02, .9), (.15, .108, .09)), eli((-.15, .025, 1.29), .06), eli((.15, .025, 1.29), .06), eli((0, .03, 1.34), (.1, .06, .04))], bla, vox=.009, suave=5, g=.0055, **k)
        fundir([tubo([(math.cos(a) * .073, .022 + math.sin(a) * .072, 1.388 + .012 * math.sin(a)) for a in [math.radians(x) for x in range(-75, 256, 30)]], [.019] * 12)], bla, vox=.0055, suave=1, g=.004, **k)
        if chef:
            for q in (-.045, .045):
                for zz in (1.27, 1.19, 1.11, 1.03): solo(eli((q, -.083 - .012 * (zz < 1.24), zz), (.011, .008, .011)), tono("6a7088", "4a506a", "2b3048"), .002, p)
            fundir([eli((0, .0, .98), (.158, .112, .03)), tubo([(-.1, -.075, .93), (-.12, -.09, .62)], [.05, .04]), tubo([(.1, -.075, .93), (.12, -.09, .62)], [.05, .04]), tubo([(0, -.095, .93), (0, -.11, .6)], [.07, .06]), eli((0, -.1, .76), (.15, .035, .19))], tono("fbf8f0", "d5d8e2", "8d93b0"), vox=.009, suave=5, g=.005, **k)
        if chaleco:
            for q in (-1, 1):
                for zc, h in ((1.255, .052), (1.14, .056), (.99, .086)): J.bloque((q * .083, -.112, zc), (.077, .034, h), lona, p, .0045, (0, 0, q * .16), .016); J.bloque((q * .083, .135, zc), (.077, .03, h), lona, p, .0045, (0, 0, -q * .16), .016)
                fundir([tubo([(q * .105, -.1, 1.3), (q * .11, -.05, 1.362), (q * .11, .05, 1.368), (q * .105, .125, 1.3)], [.03, .034, .034, .03])], lona, vox=.007, suave=2, g=.0045, **k)
            cin = tono("f3ead2", "d8c8a0", "94805f")
            for zc in (1.198, 1.08):
                fundir([tubo([(math.cos(a) * .172, .012 + math.sin(a) * .158, zc) for a in [math.radians(x) for x in range(0, 361, 20)]], [.0065] * 19)], cin, vox=.004, suave=1, g=.003, **k)
                if fino < 1.5:
                    for q in (-1, 1): fundir([tubo([(0, -.153, zc), (q * .03, -.162, zc + .018), (q * .042, -.158, zc - .002), (0, -.153, zc)], [.005] * 4), tubo([(0, -.153, zc), (q * .017, -.158, zc - .045), (q * .026, -.152, zc - .085)], [.005, .005, .004])], cin, vox=.0035, suave=1, g=.0025, **k)
        if not chaleco and not chef and not falda and not abrigo and not manta:
            for q in (-1, 1): fundir([tubo([(q * .07, -.112, .93), (q * .085, -.142, 1.05), (q * .09, -.106, 1.2), (q * .1, -.07, 1.31), (q * .1, .02, 1.352), (q * .08, .12, 1.25), (q * .05, .125, .95)], [.013] * 7)], tono('5a3b30', '402a26', '221618'), vox=.0055, suave=1, g=.0035, **k)
            for zz in (1.29, 1.2, 1.1): solo(eli((0, -.082 - .02 * (zz < 1.25) - .012 * (zz < 1.15), zz), (.009, .007, .009)), tono('b9b2a4', '8f8a86', '5b5964'), .0015, p)
        if manta:
            m = tono("a8483a", "7c3131", "46202a"); fundir([eli((0, .03, 1.27), (.225, .15, .11)), eli((0, .02, 1.1), (.245, .19, .24)), eli((0, .02, .85), (.25, .2, .2)), tubo([(-.13, -.06, 1.34), (0, -.13, 1.27), (.13, -.06, 1.34)], [.05, .05, .05]), tubo([(.05, -.17, 1.2), (.07, -.2, .7)], [.03, .035])], m, vox=.011, suave=8, g=.006, **k)
        s._marca("tronco")
        if falda or abrigo:
            z1 = .1 if falda else .5; r1 = .27 if falda else .2
            _c = cap((0, .02, .95), (0, .03, z1), .135, r1); bpy.data.objects.remove(_c.pop()); fundir([_c, eli((0, .03, z1 + .015), (r1, r1 * .97, .025))], bla if abrigo else pa, vox=.012, suave=6, g=.006, **k); s._marca("falda")
        for q, L in ((-1, "i"), (1, "d")):
            fundir([tubo([HOM(q), COD(q), MUN(q)], [.056, .047, .037])], bla, vox=.0075, suave=4, g=.005, **k); s._marca("brazo" + L)
            d = (MUN(q) - COD(q)).normalized(); fundir([cap(tuple(MUN(q) - d * .015), tuple(MUN(q) + d * .012), .041, .041)], bla, vox=.0055, suave=1, g=.004, **k); s._marca("ante" + L)
            J.mano(MUN(q) + d * .045, tuple(d), (0, -1, 0), k, False); s._marca("mano" + L)
            fundir([tubo([CAD(q), ROD(q), TOB(q)], [.088, .062, .05])], pa, vox=.009, suave=4, g=.0055, **k); s._marca("pierna" + L)
            t = TOB(q); fundir([cap(tuple(t + V((0, .02, -.04))), tuple(t + V((q * .02, -.13, -.055))), .04, .034)], tono("3b2a26", "271b1a", "140d0f"), vox=.007, suave=2, g=.005, **k); s._marca("pie" + L)
        J.cabeza(1.535, k, gesto, 0, pelo, bigote)
        g = {"gorra": lambda: fundir([eli((0, .03, 1.62), (.108, .118, .05)), eli((0, -.085, 1.605), (.07, .055, .012))], tono("3a4159", "272c42", "14172a"), vox=.007, suave=3, g=.005, **k),
             "bombin": lambda: fundir([eli((0, .03, 1.64), (.1, .108, .075)), eli((0, .02, 1.61), (.145, .155, .013))], tono("3a3338", "262026", "120e13"), vox=.007, suave=2, g=.005, **k),
             "dama": lambda: (fundir([eli((0, .03, 1.65), (.11, .115, .06)), eli((0, .02, 1.62), (.215, .21, .018))], tono(*sombrero), vox=.009, suave=3, g=.005, **k), fundir([eli((0, .1, 1.53), (.075, .06, .07))], tono(*pelo), vox=.008, suave=2, g=.004, **k)),
             "chef": lambda: fundir([eli((0, .03, 1.62), (.099, .108, .045)), cap((0, .015, 1.64), (0, .03, 1.71), .112, .114), eli((0, .03, 1.75), (.14, .14, .06))], tono("fbf8f0", "d5d8e2", "8d93b0"), vox=.007, suave=3, g=.005, **k)}
        if gorro: g[gorro]()
        s._marca("cabeza"); comic3d.FINO = f0; s.pose()
    def _marca(s, hueso):
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); nu = [o for o in bpy.data.objects if o.parent == s.n and o.name not in s._v]; E = []
        for o in nu:
            g = 0
            for m in [m for m in o.modifiers if m.type == 'SOLIDIFY']: g = m.thickness * max(1e-6, o.scale.x if o.type == 'MESH' and len(o.modifiers) == 1 else 1); o.modifiers.remove(m)
            E.append((o, g))
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for o, g in E:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_basis); n = bpy.data.objects.new("p", me); bpy.context.scene.collection.objects.link(n); n.parent = s.n
            if g: d = n.modifiers.new("l", 'SOLIDIFY'); d.thickness = g; d.offset = 1; d.use_flip_normals = True; d.use_rim = False; d.material_offset = 1
            bpy.data.objects.remove(o); s._v.add(n.name); r = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", r); r = r.reshape(-1, 3); q = dict(o=n, h=hueso, r=r); c = r.mean(0); q["c"] = V(c)
            mt = me.materials[0].name if me.materials else ""; e = (r.max(0) - r.min(0)).max()
            q["t"] = "ojo" if hueso == "cabeza" and mt[:7] in ("pf6f2ea", "p4a3426", "pffffff") else "parp" if hueso == "cabeza" and mt[:6] == J.PIEL_ACT[0] and e < .06 else "ceja" if hueso == "cabeza" and c[2] > 1.56 and e < .08 and c[1] < -.05 else "boca" if mt == "p5b2422" else ""
            L = hueso[-1]; sg = -1 if L == "i" else 1
            if hueso.startswith(("brazo", "pierna")):
                A, B, C = (HOM(sg), COD(sg), MUN(sg)) if hueso[0] == "b" else (CAD(sg), ROD(sg), TOB(sg)); du, df = np.array((B - A).normalized()), np.array((C - B).normalized())
                bi = du + df; bi /= np.linalg.norm(bi); wf = suave((r - np.array(B)) @ bi, -.055, .055); wt = 1 - (suave((r - np.array(A)) @ du, -.02, .08) if hueso[0] == "b" else suave((r - np.array(A)) @ du, -.06, .09)); q["w"] = [("tronco", wt * (1 - wf)), ("a" + hueso, (1 - wt) * (1 - wf)), ("b" + hueso, wf)]
            if hueso == "falda": w = suave(r[:, 2], .92, .62); q["w"] = None; w = suave(-r[:, 2], -.9, -.55); q["w"] = [("tronco", 1 - w), ("apiernai", w * (.5 - .5 * np.tanh(r[:, 0] * 8))), ("apiernad", w * (.5 + .5 * np.tanh(r[:, 0] * 8)))]
            s.partes.append(q)
    def pose(s, pos=(0, 0, 0), yaw=0, rot=None, cad=(0, 0, 0), tr=(0, 0, 0), cab=(0, 0, 0), mi=None, md=None, ci=(-.5, .7, -.5), cd=(.5, .7, -.5), di=None, dd=None, pi=None, pd=None, ri=(-.1, -1, 0), rd=(.1, -1, 0), pie=(0, 0), ojos=(0, 0), parp=0., cejas=0., boca=1.):
        """Ángulos en grados. mi/md = muñecas y pi/pd = tobillos en el espacio del personaje; di/dd = (dirección de dedos, pulgar)."""
        s.n.location = pos; s.n.rotation_euler = [math.radians(a) for a in (rot or (0, 0, yaw))]; R = lambda a: (Mx.Rotation(math.radians(a[2]), 4, 'Z') @ Mx.Rotation(math.radians(a[0]), 4, 'X') @ Mx.Rotation(math.radians(a[1]), 4, 'Y'))
        B = {}; T = B["tronco"] = Mx.Translation(PEL_ + V(cad)) @ R(tr) @ Mx.Translation(-PEL_); B["cabeza"] = T @ Mx.Translation(CUELLO) @ R(cab) @ Mx.Translation(-CUELLO)
        def ik(n, A, K, C, obj, polo):
            a, c = T @ A, V(obj); l1, l2 = (K - A).length, (C - K).length; d = c - a; L = min(max(d.length, abs(l1 - l2) + .02), l1 + l2 - .0015); d = d.normalized() if d.length > 1e-6 else V((0, 0, -1)); po = V(polo); po = (po - d * po.dot(d)).normalized()
            x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); y = max(0, l1 * l1 - x * x) ** .5; k = a + d * x + po * y; c = a + d * L; n0 = (K - A).cross(C - K); n1 = -d.cross(po); M0, M1 = marco(K - A, n0), marco(k - a, n1); B["a" + n] = lleva(A, M0, a, M1); M0, M1 = marco(C - K, n0), marco(c - k, n1); B["b" + n] = lleva(K, M0, k, M1); return c
        for q, L, m, co, de, p, ro in ((-1, "i", mi, ci, di, pi, ri), (1, "d", md, cd, dd, pd, rd)):
            m = m if m else tuple(T @ V((q * .24, .0, .83))); c = ik("brazo" + L, HOM(q), COD(q), MUN(q), m, co); B["ante" + L] = B["bbrazo" + L]
            if de: d0 = (MUN(q) - COD(q)).normalized(); B["mano" + L] = lleva(MUN(q), marco(d0, V((0, -1, 0))), c, marco(V(de[0]), V(de[1])))
            else: B["mano" + L] = B["bbrazo" + L]
            p = p if p else tuple(TOB(q)); c = ik("pierna" + L, CAD(q), ROD(q), TOB(q), p, ro); B["pie" + L] = Mx.Translation(c) @ Mx.Rotation(math.radians(pie[0 if q < 0 else 1]), 4, 'X') @ Mx.Translation(-TOB(q))
        s.B = B; H = B["cabeza"]
        for q in s.partes:
            if "w" in q and q["w"]:
                r1 = np.c_[q["r"], np.ones(len(q["r"]), np.float32)]; o = np.zeros((len(r1), 3), np.float32)
                for h, w in q["w"]: o += (r1 @ np.array(B[h])[:3].T) * w[:, None]
                q["o"].data.vertices.foreach_set("co", o.astype(np.float32).ravel()); q["o"].data.update()
            else:
                M = B[q["h"]]; c = q["c"]; t = q["t"]
                if t == "ojo": M = M @ Mx.Translation((ojos[0] * .006 if abs(c.x) < .05 and "f6f2ea" not in q["o"].data.materials[0].name else 0, 0, ojos[1] * .004 if "f6f2ea" not in q["o"].data.materials[0].name else 0)) @ Mx.Translation(c) @ Mx.Diagonal((1, 1, max(.06, 1 - parp), 1)) @ Mx.Translation(-c)
                elif t == "ceja": M = M @ Mx.Translation(c + V((0, -.002, .012 * cejas))) @ Mx.Rotation(math.radians((-13 if c.x < 0 else 13) * cejas), 4, 'Y') @ Mx.Translation(-c)
                elif t == "boca": M = M @ Mx.Translation(c) @ Mx.Diagonal((1, 1, boca, 1)) @ Mx.Translation(-c)
                q["o"].matrix_basis = M
    def mano(s, L):
        """Matriz (espacio del personaje) del centro del puño."""
        q = -1 if L == "i" else 1; d = (MUN(q) - COD(q)).normalized(); return s.B["mano" + L] @ Mx.Translation(MUN(q) + d * .075)
