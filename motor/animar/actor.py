"""Actor: personaje 3D cómic (salida de cara_unida.py) con esqueleto, poses, movimiento real y gestos.
   a = Actor("nino")  -> lee personajes/<n>/modelo.blend + huesos.json {"alto": m, "p": {punto: [x, z]}} (x, z en fracción de la altura, desde el centro y el piso; lado i = x<0, su derecha).
   a.pose(pos, yaw, mi=, md=, pi=, pd=, tr=, cab=, cad=, expr="triste") ; medidas en metros, de frente a -y. Mismos parámetros que humano.Persona, así sirve movreal."""
import bpy, math, json, os, numpy as np
from mathutils import Vector as V, Matrix as Mx
from mathutils.bvhtree import BVHTree
AQ = os.path.dirname(os.path.abspath(__file__)); PER = os.environ.get("PERSONAJES", os.path.join(AQ, "personajes")); RELOJ = [0.]
R_ = lambda a, k=1.: Mx.Rotation(math.radians(a[2] * k), 4, 'Z') @ Mx.Rotation(math.radians(a[0] * k), 4, 'X') @ Mx.Rotation(math.radians(a[1] * k), 4, 'Y')
en = lambda M0, p, r: M0 @ Mx.Translation(p) @ r @ Mx.Translation(-p)
def marco(d, n): d = d.normalized(); n = (n - d * n.dot(d)).normalized(); return Mx((d, n, d.cross(n))).transposed()
def ik(Mb, A, K_, C, obj, polo, pr):
    a = Mb @ A; c = V(obj); l1, l2 = (K_ - A).length, (C - K_).length; d = c - a; L = min(max(d.length, abs(l1 - l2) + .03), (l1 + l2) * .9985); d = d.normalized() if d.length > 1e-6 else V((0, 0, -1)); po = V(polo); po = po - d * po.dot(d); po = po.normalized() if po.length > 1e-5 else d.orthogonal().normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); y = max(0, l1 * l1 - x * x) ** .5; k = a + d * x + po * y; c = a + d * L; dr = (C - A).normalized(); n0 = -dr.cross(V(pr)); n1 = -d.cross(po)
    lleva = lambda p0, m0, p1, m1: Mx.Translation(p1) @ (m1 @ m0.transposed()).to_4x4() @ Mx.Translation(-p0); return lleva(A, marco(K_ - A, n0), a, marco(k - a, n1)), lleva(K_, marco(C - K_, n0), k, marco(c - k, n1)), k, c
B = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head"] + [f"{b}_{L}" for L in "rl" for b in ("clavicle", "upperarm", "lowerarm", "hand", "dedos", "thigh", "calf", "foot", "ball")]
MOV = np.load(os.path.join(AQ, "humano_datos", "movs.npz"))   # movimiento real (CMU Mocap, uso libre), ver movreal.py
MN = "LeftUpLeg LeftLeg LeftFoot LeftToeBase RightUpLeg RightLeg RightFoot RightToeBase Neck LeftArm LeftForeArm LeftHand RightArm RightForeArm RightHand Head".split()
class Actor:
    def __init__(s, nom, col=None):
        s.nom = nom; d = os.path.join(PER, nom); H = json.load(open(os.path.join(d, "huesos.json"))); s.alto = H["alto"]
        with bpy.data.libraries.load(os.path.join(d, "modelo.blend")) as (a, b): b.objects = [o for o in a.objects if o.startswith(("cuerpo", "oreja"))]
        s.n = bpy.data.objects.new(nom, None); (col or bpy.context.scene.collection).objects.link(s.n); s.p = []
        obs = sorted(b.objects, key=lambda o: -len(o.data.vertices)); me = obs[0].data; P = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); z0 = P[:, 2].min(); h = P[:, 2].max() - z0; cx = (P[:, 0].min() + P[:, 0].max()) / 2; cy = np.median(P[(P[:, 2] - z0) / h > .4][:, 1]); e = s.alto / h; s.esc = e
        c0 = np.array((cx, cy, z0), np.float32); P0 = (P - c0) * e; E = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); s.huesos(H, P0, me); fw = os.path.join(d, "pesos.npz")
        if os.path.exists(fw) and os.path.getmtime(fw) > os.path.getmtime(os.path.join(d, "huesos.json")) - 1 and len(np.load(fw)["w"]) == len(P0): W = np.load(fw)["w"].astype(np.float32)
        else: W = s.pesos(P0, E); np.savez_compressed(fw, w=W.astype(np.float16))
        s.W = W
        for i, o in enumerate(obs):
            (col or bpy.context.scene.collection).objects.link(o); o.parent = s.n; q = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); q = (q.reshape(-1, 3) - c0) * e
            if i: w = np.zeros((len(q), len(B)), np.float32); w[:, B.index("head")] = 1
            else: w = W
            for m in o.modifiers:
                if m.type == 'SOLIDIFY': m.thickness *= e
            s.p.append((o, q, w))
        for m in {x for o in obs for x in o.data.materials if x and x.name.startswith('tinta')}: m.use_backface_culling = True; m.use_backface_culling_shadow = True
        s.tx = [(m, n) for m in {x for o in obs for x in o.data.materials if x} if m.use_nodes for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.name.startswith("dibujo")]; s.exp = {}
        for f in sorted(os.listdir(d)):
            if f.startswith("cara_"): s.exp[f[5:-4]] = os.path.join(d, f)
        J = s.J; s.L = (J["lowerarm_r"] - J["upperarm_r"]).length + (J["hand_r"] - J["lowerarm_r"]).length; s.hz = J["upperarm_r"].z; s.hx = abs(J["upperarm_r"].x); s.men = J["head"].z - .012 * s.alto; hc = s.alto - s.men; s.oj = s.men + .40 * hc; s.boca = s.men + .15 * hc; ca = (np.abs(P0[:, 0]) < .06 * s.alto) & (np.abs(P0[:, 2] - s.boca) < .03 * s.alto); s.fr = float(P0[ca, 1].min()) if ca.any() else -.15 * s.alto; s.cad = J["thigh_r"].z
        s.act = None; s.fase = sum(map(ord, nom)) % 17
    def huesos(s, H, P, me):
        """puntos del dibujo -> articulaciones 3D: la profundidad sale del centro de la malla en ese punto"""
        bv = BVHTree.FromPolygons(P.tolist(), [tuple(p.vertices) for p in me.polygons]); A = s.alto; J = s.J = {}
        def pt(x, z, k=.5):
            f = bv.ray_cast(V((x * A, -9, z * A)), V((0, 1, 0)))[0]; b = bv.ray_cast(V((x * A, 9, z * A)), V((0, -1, 0)))[0]; 
            if f is None: j = int(np.argmin((P[:, 0] - x * A) ** 2 + (P[:, 2] - z * A) ** 2)); return V((x * A, float(P[j, 1]), z * A))
            return V((x * A, f.y * (1 - k) + b.y * k, z * A))
        q = H["p"]; cen = lambda z, k=.55: pt(0, z, k)
        J["pelvis"] = cen(q["cadera"]); J["head"] = cen(q["menton"] + .012, .5); J["neck_01"] = cen(q["cuello"], .5); L_ = J["neck_01"].z - J["pelvis"].z
        for i, n in enumerate(("spine_01", "spine_02", "spine_03")): J[n] = cen((J["pelvis"].z + L_ * (.18, .42, .66)[i]) / A)
        for L, l in (("r", "i"), ("l", "d")):
            for b, n, k in (("upperarm", "hombro", .5), ("lowerarm", "codo", .5), ("hand", "muneca", .5), ("dedos", "nudillo", .5), ("punta", "punta", .5), ("thigh", "ingle", .5), ("calf", "rodilla", .45), ("foot", "tobillo", .62)): x, z = q[n + "_" + l]; J[f"{b}_{L}"] = pt(x, z, k)
            J["clavicle_" + L] = J["spine_03"].lerp(J["upperarm_" + L], .25); J["clavicle_" + L].z = J["upperarm_" + L].z; f = J["foot_" + L]; m = (np.abs(P[:, 0] - f.x) < .06 * A) & (P[:, 2] < .05 * A); fr = P[m, 1].min() if m.any() else f.y - .15 * A; J["ball_" + L] = V((f.x, f.y + (fr - f.y) * .55, .02 * A)); J["dedopie_" + L] = V((f.x, fr, .02 * A))
        s.eje = {}
        for L in "rl": d = (J["hand_" + L] - J["lowerarm_" + L]).normalized(); s.eje[L] = d
    def pesos(s, P, E):
        J, A = s.J, s.alto; n = len(P); fin = dict(pelvis="spine_01", spine_01="spine_02", spine_02="spine_03", spine_03="neck_01", neck_01="head"); S = {b: (J[b], J[fin[b]]) for b in fin}; top = P[:, 2].max(); S["head"] = (J["head"], V((J["head"].x, J["head"].y, top)))
        for L in "rl":
            for a, b in (("clavicle", "upperarm"), ("upperarm", "lowerarm"), ("lowerarm", "hand"), ("hand", "dedos"), ("dedos", "punta"), ("thigh", "calf"), ("calf", "foot"), ("foot", "ball"), ("ball", "dedopie")): S[f"{a}_{L}"] = (J[f"{a}_{L}"], J[f"{b}_{L}"])
        D = np.full((n, len(B)), 9., np.float32); r = dict(pelvis=.075, spine_01=.075, spine_02=.08, spine_03=.075, neck_01=.03, head=.09, clavicle=.035, upperarm=.03, lowerarm=.025, hand=.02, dedos=.02, thigh=.045, calf=.032, foot=.02, ball=.02)
        for b, (a, c) in S.items():
            a, c = np.array(a), np.array(c); d = c - a; u = np.clip((P - a) @ d / max(1e-9, d @ d), 0, 1); D[:, B.index(b)] = np.linalg.norm(P - a - u[:, None] * d, axis=1) / A - r[b.rsplit("_", 1)[0] if b[-2:] in ("_r", "_l") else b]
        mn = {}
        for L, sg in (("r", -1), ("l", 1)):   # cada lado con lo suyo; las manos no agarran la pierna
            otro = P[:, 0] * sg < -.004 * A
            for b in B:
                if b.endswith("_" + L): D[otro, B.index(b)] = 9
            w, el, sh = (np.array(J[f"{b}_{L}"]) for b in ("hand", "lowerarm", "upperarm")); z = P[:, 2]
            for b in ("hand", "dedos"): D[(np.linalg.norm(P - w, axis=1) > .30 * A), B.index(f"{b}_{L}")] = 9
            pu = np.array(J[f"punta_{L}"]); mn[L] = (P - w) @ (pu - w) > 0
        # distancia por la superficie: el pantalón queda lejos de la mano aunque estén casi pegados
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import dijkstra
        lg_ = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); Gr = coo_matrix((np.r_[lg_, lg_], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); gb = {f"brazo_{L}": [f"{b}_{L}" for b in ("lowerarm", "hand", "dedos")] for L in "rl"}; gb.update({f"pierna_{L}": [f"{b}_{L}" for b in ("calf", "foot", "ball")] for L in "rl"}); gb["torso"] = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01"]; geo = {}
        for g_, bs in gb.items():
            sem = []
            for b in bs: a, c = map(np.array, S[b]); sem += [int(np.argmin(((P - (a + (c - a) * u_)) ** 2).sum(1))) for u_ in (.15, .5, .85)]
            geo[g_] = dijkstra(Gr, directed=False, indices=sorted(set(sem)), min_only=True) / A
        mi_ = np.min([geo[k_] for k_ in geo], 0)
        for g_ in geo:
            ex_ = np.minimum(9, 3 * np.maximum(0, geo[g_] - mi_ - .02))
            for b in gb[g_]: D[:, B.index(b)] += ex_
        for L in "rl":
            br = (geo[f"brazo_{L}"] <= mi_ + 1e-6) & mn[L]
            for b in B:
                if b not in (f"hand_{L}", f"dedos_{L}"): D[br, B.index(b)] = 9
        zm = J["head"].z; D[P[:, 2] < zm - .03 * A, B.index("head")] += .5; cab = P[:, 2] > zm + .015 * A; D[cab] = 9; D[cab, B.index("head")] = 0; bajo = P[:, 2] < J["pelvis"].z - .07 * A
        for b in ("pelvis", "spine_01", "spine_02", "spine_03"): D[bajo, B.index(b)] += .3
        W = np.zeros((n, len(B)), np.float32); W[np.arange(n), D.argmin(1)] = 1; s.dom = D.argmin(1)
        from scipy.sparse import coo_matrix, diags, identity
        from scipy.sparse.linalg import splu
        Ad = coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); de = np.asarray(Ad.sum(1)).ravel(); lon = np.median(np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)); k = (.020 * A / lon) ** 2   # difusión por la superficie: ~2 % de la altura
        X = splu((identity(n) * 1. + k * .5 * (diags(de) - Ad) / 3).tocsc()); W = np.stack([X.solve(W[:, i].astype(np.float64)) for i in range(len(B))], 1); W[W < .02] = 0; return (W / W.sum(1, keepdims=True)).astype(np.float32)
    def cara(s, e):
        e = e if e in s.exp else "normal"
        if e == s.act or e not in s.exp: return
        im = bpy.data.images.load(s.exp[e], check_existing=True); s.act = e
        for m, n in s.tx: n.image = im
    def pose(s, pos=(0, 0, 0), yaw=0, rot=None, cad=(0, 0, 0), tr=(0, 0, 0), cab=(0, 0, 0), mi=None, md=None, ci=(-.45, .75, -.35), cd=(.45, .75, -.35), gi=0., gd=0., di=None, dd=None, pi=None, pd=None, ri=(-.12, -1, 0), rd=(.12, -1, 0), pie=(0, 0), puno=(.25, .25), expr="normal", vivo=1., esc=1., **_):
        """gi/gd = giro de la mano sobre su eje (grados); di/dd = dirección de los dedos; cad = mueve la cadera; esc = estira (aplastar y estirar)."""
        t_, h_, sn = RELOJ[0], s.fase, math.sin; J = s.J; k_ = vivo; tr = (tr[0] + k_ * .8 * sn(1.9 * t_ + h_), tr[1] + k_ * 1.0 * sn(1.1 * t_ + h_ * 1.7), tr[2] + k_ * .9 * sn(.8 * t_ + h_)); cab = (cab[0] + k_ * 1.3 * sn(1.6 * t_ + h_ * 1.3), cab[1] + k_ * 1.8 * sn(1.05 * t_ + h_), cab[2] + k_ * 2. * sn(.85 * t_ + h_ * .6))
        s.n.location = pos; s.n.rotation_euler = [math.radians(a) for a in (rot or (0, 0, yaw))]; s.n.scale = (1 / esc ** .5, 1 / esc ** .5, esc); M = {}
        M["pelvis"] = en(Mx.Translation(V(cad)), J["pelvis"], R_(tr, .3)); M["spine_01"] = en(M["pelvis"], J["spine_01"], R_(tr, .25)); M["spine_02"] = en(M["spine_01"], J["spine_02"], R_(tr, .25)); M["spine_03"] = en(M["spine_02"], J["spine_03"], R_(tr, .2)); M["neck_01"] = en(M["spine_03"], J["neck_01"], R_(cab, .4)); M["head"] = en(M["neck_01"], J["head"], R_(cab, .6)); s.codo, s.fin = {}, {}
        for L, q, m, co, g, de, p, ro, pp, pu in (("r", -1, mi, ci, gi, di, pi, ri, pie[0], puno[0]), ("l", 1, md, cd, gd, dd, pd, rd, pie[1], puno[1])):
            sh, el, wr = J["upperarm_" + L], J["lowerarm_" + L], J["hand_" + L]; T3 = M["spine_03"]; la = (el - sh).length + (wr - el).length
            m = V(m) if m is not None else T3 @ (sh + V((q * .22, -.10, -.955)).normalized() * la * .985)
            v = T3.to_3x3().inverted() @ (m - T3 @ sh); el_ = math.degrees(math.atan2(v.z, math.hypot(v.x, v.y) + .05)); su = max(0, el_ + 25) * .25; M["clavicle_" + L] = en(T3, J["clavicle_" + L], Mx.Rotation(math.radians(-q * min(su, 26)), 4, 'Y'))
            A, C, k, c = ik(M["clavicle_" + L], sh, el, wr, m, co, (q * .25, 1., -.1)); M["upperarm_" + L] = A; ax = (wr - el).normalized(); M["lowerarm_" + L] = en(C, el, Mx.Rotation(math.radians(g * .45), 4, ax)); s.codo[L] = k; s.fin[L] = c; Hm = en(C, wr, Mx.Rotation(math.radians(g), 4, ax))
            if de is not None: d1 = V(de).normalized(); d0 = (Hm.to_3x3() @ (J["punta_" + L] - wr)).normalized(); Hm = Mx.Translation(c) @ d0.rotation_difference(d1).to_matrix().to_4x4() @ Mx.Translation(-c) @ Hm
            M["hand_" + L] = Hm; dm = (J["punta_" + L] - wr).normalized(); eje = V((0, -1, 0)) - dm * dm.dot(V((0, -1, 0))); M["dedos_" + L] = en(Hm, J["dedos_" + L], Mx.Rotation(math.radians(q * 85 * pu), 4, eje.normalized()))
            hip, kn, an = J["thigh_" + L], J["calf_" + L], J["foot_" + L]; p = V(p) if p is not None else V((an.x * .52, an.y, an.z)); A, C, k, c = ik(M["pelvis"], hip, kn, an, p, ro, (q * .10, -1, 0)); M["thigh_" + L] = A; M["calf_" + L] = C; M["foot_" + L] = Mx.Translation(c) @ Mx.Rotation(math.radians(pp), 4, 'X') @ Mx.Translation(-an); M["ball_" + L] = en(M["foot_" + L], J["ball_" + L], Mx.Rotation(math.radians(max(0, -pp) * -.8), 4, 'X')); s.fin["p" + L] = c
        s.M = M; T = np.stack([np.array(M[b])[:3] for b in B]).astype(np.float32)
        for o, r, w in s.p: Tb = np.tensordot(w, T, (1, 0)); v = np.einsum("nij,nj->ni", Tb[:, :, :3], r) + Tb[:, :, 3]; o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); o.data.update()
        s.cara(expr)
    def m(s, l, fuera, frente, arriba):
        """punto para la mano medido en brazos desde el hombro (l = 'i'/'d'): así sirve para cualquier proporción"""
        q = -1 if l == "i" else 1; return (q * (s.hx + fuera * s.L), -frente * s.L, s.hz + arriba * s.L)
    def mano(s, L):
        """matriz mundial de la mano (para pegarle objetos). L: 'i' su derecha, 'd' su izquierda"""
        L = dict(i="r", d="l")[L]; bpy.context.view_layer.update(); return s.n.matrix_world @ s.M["hand_" + L], s.n.matrix_world @ s.M["hand_" + L] @ s.J["dedos_" + L]
    def borra(s, si=True):
        for o, _, _ in s.p: o.hide_render = si
    def pierna(s): J = s.J; return (J["calf_l"] - J["thigh_l"]).length + (J["foot_l"] - J["calf_l"]).length
    def vel(s, c): return float(MOV["v_" + c]) * s.pierna()
    def paso(s, c, t, fase=0., ritmo=1., brazos=1.):
        """Parámetros de pose() de una persona real caminando o corriendo (caminar1-3, correr1-6)."""
        Bz = MOV[c]; n = len(Bz); x = (t * 120 * ritmo + fase * n) % n; i = int(x); f = x - i; Q = Bz[i] * (1 - f) + Bz[(i + 1) % n] * f; q = dict(zip(MN, Q)); J = s.J; k = s.pierna(); zt = (J["foot_l"].z + J["foot_r"].z) / 2
        cd = (q["LeftUpLeg"] + q["RightUpLeg"]) / 2; H0 = (J["thigh_l"] + J["thigh_r"]) / 2; cad = V((cd[0] * k, 0, zt + cd[2] * k - H0.z)); up = V(q["Neck"] - cd).normalized(); x_ = V(q["LeftArm"] - q["RightArm"]); x_ = (x_ - up * x_.dot(up)).normalized(); e = Mx((x_, up.cross(x_), up)).transposed().to_euler('YXZ'); tr = tuple(math.degrees(a) * .8 for a in e); r = {}
        for L, l, M in (("i", "r", "Right"), ("d", "l", "Left")):
            sg = -1 if L == "i" else 1; sh = J["upperarm_" + l]; lb = (J["lowerarm_" + l] - sh).length; la = (J["hand_" + l] - J["lowerarm_" + l]).length; b1 = V(q[M + "ForeArm"] - q[M + "Arm"]).normalized(); b2 = V(q[M + "Hand"] - q[M + "ForeArm"]).normalized(); w = V(cad) + sh + b1 * lb + b2 * la; w.x = sg * max(sg * w.x, abs(sh.x) * 1.15); r["m" + L] = tuple(w); r["c" + L] = (b1.x + sg * .3, b1.y + .6, b1.z)
            a = V(q[M + "Foot"]) * k; r["p" + L] = (a.x * .6 + J["foot_" + l].x * .4, J["foot_" + l].y + a.y, zt + max(0, a.z)); kn = V(q[M + "Leg"] - (q[M + "UpLeg"] + q[M + "Foot"]) / 2); r["r" + L] = (kn.x * .3 + sg * .05, kn.y - .05, kn.z * .3)
        pie = [max(-26, min(55, math.degrees(math.atan2(-(q[M + "ToeBase"] - q[M + "Foot"])[2], max(.02, -(q[M + "ToeBase"] - q[M + "Foot"])[1]))) - 17)) for M in ("Right", "Left")]
        return dict(cad=tuple(cad), tr=tr, cab=(-.6 * tr[0], 0, -.5 * tr[2]), pie=tuple(pie), puno=(.5, .5), vivo=.3, **r)
    def real(s, A, k, giro=0., ancla=None):
        """Captura completa de una persona real (A = cuadros x 16 puntos de lee(): z arriba, de frente a -y). k = cuadro (puede ser decimal). Devuelve pos, rumbo y parámetros de pose() con el cuerpo del personaje."""
        n = len(A); i = min(n - 2, max(0, int(k))); f = min(1, max(0, k - i)); Q = A[i] * (1 - f) + A[i + 1] * f; q = {m: V(p) for m, p in zip(MN, Q)}; J = s.J; h0 = (V(A[0][0]) + V(A[0][4])) / 2; pm = np.linalg.norm(A[:, 1] - A[:, 0], axis=1).mean() + np.linalg.norm(A[:, 2] - A[:, 1], axis=1).mean(); e = s.pierna() / pm; zt = min(A[:, 2, 2].min(), A[:, 6, 2].min())
        cd = (q["LeftUpLeg"] + q["RightUpLeg"]) / 2; lad = q["LeftUpLeg"] - q["RightUpLeg"]; lad.z = 0; ho = q["LeftArm"] - q["RightArm"]; ho2 = V((ho.x, ho.y, 0)); r_ = math.atan2(lad.y, lad.x); Rz = Mx.Rotation(-r_, 3, 'Z'); L = {m: Rz @ (p - cd) for m, p in q.items()}
        up = L["Neck"].normalized(); xh = Rz @ ho; xh = (xh - up * xh.dot(up)).normalized(); eu = Mx((xh, up.cross(xh), up)).transposed().to_euler('YXZ'); tr = tuple(math.degrees(a) for a in eu); cab_ = L["Head"] - L["Neck"]
        H0 = (J["thigh_l"] + J["thigh_r"]) / 2; ta = (J["foot_l"].z + J["foot_r"].z) / 2; cad = V((0, 0, ta + (cd.z - zt) * e - H0.z)); P = {}; T = en(Mx.Translation(cad), J["pelvis"], R_(tr, .3)); T3 = T
        for b, w in (("spine_01", .25), ("spine_02", .25), ("spine_03", .2)): T3 = en(T3, J[b], R_(tr, w))
        for l, c, M in (("r", "i", "Right"), ("l", "d", "Left")):
            hp = T @ J["thigh_" + l]; l1, l2 = (J["calf_" + l] - J["thigh_" + l]).length, (J["foot_" + l] - J["calf_" + l]).length; a, b = (L[M + "Leg"] - L[M + "UpLeg"]).normalized(), (L[M + "Foot"] - L[M + "Leg"]).normalized(); kn = hp + a * l1; P["p" + c] = tuple(kn + b * l2); po = kn - (hp + kn + b * l2) / 2; P["r" + c] = tuple(po if po.length > .01 else V((0, -1, 0)))
            sh = T3 @ J["upperarm_" + l]; l1, l2 = (J["lowerarm_" + l] - J["upperarm_" + l]).length, (J["hand_" + l] - J["lowerarm_" + l]).length; a, b = (L[M + "ForeArm"] - L[M + "Arm"]).normalized(), (L[M + "Hand"] - L[M + "ForeArm"]).normalized(); el = sh + a * l1; w = el + b * l2; P["m" + c] = tuple(w); po = el - (sh + w) / 2; P["c" + c] = tuple(po if po.length > .01 else V((0, 1, 0)))
        pie = [math.degrees(math.atan2(-(L[M + "ToeBase"] - L[M + "Foot"]).z, max(.001, math.hypot((L[M + "ToeBase"] - L[M + "Foot"]).x, (L[M + "ToeBase"] - L[M + "Foot"]).y)))) - 17 for M in ("Right", "Left")]
        g = math.radians(giro); an = V(ancla) if ancla else V((0, 0, 0)); d = (cd - h0) * e; d = Mx.Rotation(g, 3, 'Z') @ V((d.x, d.y, 0)); return dict(pos=tuple(an + d), yaw=math.degrees(r_) + giro, cad=tuple(cad), tr=tr, cab=(max(-30, min(30, math.degrees(math.atan2(-cab_.y, cab_.z)) - tr[0] * .6)), 0, -.5 * tr[2]), pie=tuple(max(-35, min(75, x)) for x in pie), puno=(.55, .55), vivo=0., **P)
def mezcla(a, b, k):
    if k <= 0: return a
    if k >= 1: return {**a, **b}
    r = dict(a)
    for n, y in b.items():
        x = a.get(n)
        try: r[n] = tuple(i + (j - i) * k for i, j in zip(x, y)) if isinstance(y, tuple) else x + (y - x) * k
        except TypeError: r[n] = y if k > .5 else x
        if r[n] is None: del r[n]
    return r
