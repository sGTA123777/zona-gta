"""Movimiento de personas reales (CMU Mocap, mocap.cs.cmu.edu: uso libre, también comercial) para Persona.
   python3 movreal.py arma  -> lee los .bvh de MC y guarda humano_datos/movs.npz (solo puntos ya limpios de un ciclo).
   aplica(p, "correr1", t, fase, **extra) -> como corre(), pero con el cuerpo de un corredor real. vel("correr1", p) = m/s para que no patinen los pies."""
import os, sys, math, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); RUTA = os.path.join(AQ, "humano_datos", "movs.npz")
CLIPS = dict(correr1="16_35", correr2="35_20", correr3="09_01", correr4="35_23", correr5="16_45", correr6="02_03", caminar1="07_01", caminar2="08_01", caminar3="35_01")
N = "LeftUpLeg LeftLeg LeftFoot LeftToeBase RightUpLeg RightLeg RightFoot RightToeBase Neck LeftArm LeftForeArm LeftHand RightArm RightForeArm RightHand Head".split()
def lee(f):
    T = open(f, errors="ignore").read().split("MOTION"); J = []; pila = []; ult = None; nc = 0
    for l in T[0].splitlines():
        w = l.split()
        if not w: continue
        if w[0] in ("ROOT", "JOINT"): ult = dict(n=w[1], p=pila[-1] if pila else None, c=nc); J.append(ult)
        elif w[0] == "End": ult = dict(n="fin", p=pila[-1], c=None)
        elif w[0] == "{": pila.append(J.index(ult) if ult["n"] != "fin" else -1)
        elif w[0] == "}": pila.pop()
        elif w[0] == "OFFSET": ult["o"] = np.array([float(x) for x in w[1:4]])
        elif w[0] == "CHANNELS": nc += int(w[1])
    L = T[1].strip().splitlines(); M = np.array([[float(x) for x in l.split()] for l in L[2:] if l.strip()]); M = M[1:]   # el primer cuadro es la pose T
    def R(a, e):
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); r = np.zeros((len(a), 3, 3)); i, j = [(1, 2), (2, 0), (0, 1)][e]; r[:, e, e] = 1; r[:, i, i] = r[:, j, j] = c; r[:, i, j] = -s; r[:, j, i] = s; return r
    P, G = {}, {}
    for i, j in enumerate(J):
        k = j["c"] + (3 if j["p"] is None else 0); r = R(M[:, k], 2) @ R(M[:, k + 1], 1) @ R(M[:, k + 2], 0)
        if j["p"] is None: P[i] = M[:, :3] + 0.; G[i] = r
        else: q = j["p"]; P[i] = P[q] + G[q] @ j["o"]; G[i] = G[q] @ r
    ix = {j["n"]: i for i, j in enumerate(J)}; A = np.stack([P[ix[n]] for n in N], 1); return np.stack([A[..., 0], -A[..., 2], A[..., 1]], -1)   # z arriba, de frente a -y
def ciclo(A, lo, hi):
    h = (A[:, 0] + A[:, 4]) / 2; d = h[-1] - h[0]; ang = math.atan2(d[1], d[0]) + math.pi / 2; c, s = math.cos(-ang), math.sin(-ang); A = A @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T; h = (A[:, 0] + A[:, 4]) / 2
    C = A - h[:, None] * (1, 1, 0); V_ = np.gradient(C, axis=0) * 6; m = (9e9, 0, 0)
    for a in range(5, len(A) - lo - 5):
        for b in range(a + lo, min(a + hi, len(A) - 5)):
            e = ((C[a] - C[b]) ** 2).sum() + ((V_[a] - V_[b]) ** 2).sum()
            if e < m[0]: m = (e, a, b)
    _, a, b = m; n = b - a; k = min(n // 4, a); B = C[a:b].copy(); w = np.linspace(0, 1, k + 1)[1:, None, None]; w = w * w * (3 - 2 * w); B[n - k:] = B[n - k:] * (1 - w) + C[a - k:a] * w   # cierre suave del ciclo
    L = np.linalg.norm(A[0, 0] - A[0, 1]) + np.linalg.norm(A[0, 1] - A[0, 2]); lat = h[a:b, 0] - np.linspace(h[a, 0], h[b, 0], n); B[..., 0] += (lat - lat.mean())[:, None]
    return B / L, (h[a, 1] - h[b, 1]) / L / n * 120, m[0]
def arma(mc):
    out = {}
    for k, c in CLIPS.items():
        A = lee(f"{mc}/{c}.bvh"); lo, hi = (62, 105) if k[1] == "o" else (100, 160); A = A[:900]; B, v, e = ciclo(A, lo, hi); B[..., 2] -= min(B[:, 2, 2].min(), B[:, 6, 2].min()); out[k] = B.astype(np.float32); out["v_" + k] = v; print(k, c, B.shape, "piernas/s %.2f" % v, "error %.2f" % e)
    np.savez_compressed(RUTA, **out)
if __name__ == "__main__": arma(sys.argv[2]); sys.exit()
from humano import V, Mx
D = np.load(RUTA)
def pierna(p): J = p.J; return (J["calf_l.head"] - J["thigh_l.head"]).length + (J["foot_l.head"] - J["calf_l.head"]).length
def vel(c, p): return float(D["v_" + c]) * pierna(p)
def cuerpo(p, c, t, fase=0., ritmo=1.):
    """Parámetros de pose() para el instante t. fase 0-1 = en qué punto del paso empieza."""
    B = D[c]; n = len(B); x = (t * 120 * ritmo + fase * n) % n; i = int(x); f = x - i; Q = B[i] * (1 - f) + B[(i + 1) % n] * f; q = dict(zip(N, Q)); J = p.J; s = pierna(p); zt = J["foot_l.head"].z
    cd = (q["LeftUpLeg"] + q["RightUpLeg"]) / 2; H0 = (J["thigh_l.head"] + J["thigh_r.head"]) / 2; cad = V((cd[0] * s, cd[1] * s, zt + cd[2] * s - H0.z)); up = V(q["Neck"] - cd).normalized(); x_ = V(q["LeftArm"] - q["RightArm"]); x_ = (x_ - up * x_.dot(up)).normalized(); e = Mx((x_, up.cross(x_), up)).transposed().to_euler('YXZ'); tr = tuple(math.degrees(a) for a in e); r = {}
    R = lambda k: Mx.Rotation(math.radians(tr[2] * k), 4, 'Z') @ Mx.Rotation(math.radians(tr[0] * k), 4, 'X') @ Mx.Rotation(math.radians(tr[1] * k), 4, 'Y'); T = Mx.Translation(cad)
    for b, k in (("pelvis", .3), ("spine_01", .25), ("spine_02", .25), ("spine_03", .2)): h = J[b + ".head"]; T = T @ Mx.Translation(h) @ R(k) @ Mx.Translation(-h)
    for L, l, M in (("i", "r", "Right"), ("d", "l", "Left")):
        sh = T @ J[f"upperarm_{l}.head"]; lb = (J[f"lowerarm_{l}.head"] - J[f"upperarm_{l}.head"]).length; la = (J[f"hand_{l}.head"] - J[f"lowerarm_{l}.head"]).length; b1 = V(q[M + "ForeArm"] - q[M + "Arm"]).normalized(); b2 = V(q[M + "Hand"] - q[M + "ForeArm"]).normalized(); w = sh + b1 * lb + b2 * la
        sg = -1 if L == "i" else 1; pe = T @ V((0, .02, w.z - cad.z)); ex, ey = (w.x - pe.x) / .32, (w.y - pe.y) / .44; m_ = math.hypot(ex, ey)   # las manos nunca se meten al pecho ni al chaleco
        if m_ < 1: w.x, w.y = pe.x + ex / m_ * .32, pe.y + ey / m_ * .44
        w.x = sg * max(sg * w.x, .05); r["m" + L] = tuple(w); r["c" + L] = tuple(b1)
        a = V(q[M + "Foot"]) * s; r["p" + L] = (a.x + (.035 * sg), a.y, zt + a.z); kn = V(q[M + "Leg"] - (q[M + "UpLeg"] + q[M + "Foot"]) / 2); r["r" + L] = (kn.x * .4, kn.y - .02, kn.z * .3)
    pie = []
    for M in ("Right", "Left"): d = q[M + "ToeBase"] - q[M + "Foot"]; pie.append(max(-28, min(62, math.degrees(math.atan2(-d[2], max(.02, -d[1] if abs(d[1]) > .01 else .02))) - 17)))
    return dict(cad=tuple(cad), tr=tr, cab=(-.65 * tr[0], 0, -.5 * tr[2]), pie=tuple(pie), puno=(.55, .55), **r)
def aplica(p, c, t, fase=0., ritmo=1., **k): p.pose(**{**cuerpo(p, c, t, fase, ritmo), **k})
def mezcla(a, b, k):
    """Mezcla dos juegos de parámetros de pose (k 0-1). Lo que no sea número o tupla de números cambia a la mitad."""
    if k <= 0: return a
    if k >= 1: return {**a, **b}
    r = dict(a)
    for n, y in b.items():
        x = a.get(n)
        try: r[n] = tuple(i + (j - i) * k for i, j in zip(x, y)) if isinstance(y, tuple) else x + (y - x) * k
        except TypeError: r[n] = y if k > .5 else x
        if r[n] is None: del r[n]
    return r
