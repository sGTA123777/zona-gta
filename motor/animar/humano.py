# Personas con anatomía real (base CC0 de MakeHuman/MPFB, ver humano_datos/). La ropa se confecciona desde la superficie del cuerpo:
# la piel tapada se quita, así que no hay forma de que una cosa asome por otra. Mismo control que antes: P.pose(...).
import comic3d, numpy as np, json, os
from comic3d import *
from mathutils import Matrix as Mx
from mathutils.bvhtree import BVHTree
_Z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "humano_datos/base.npz")); D_ = {k: _Z[k] for k in _Z.files}
BN = [str(b) for b in D_["bn"]]; IB = {b: i for i, b in enumerate(BN)}; TN = [str(x) for x in D_["tn"]]; GN = [str(x) for x in D_["gn"]]; JJ = json.loads(str(D_["J"])); OJ = json.loads(str(D_["ojo"]))
EXP = [t for t in TN if t.startswith("x-")]; LUZ = [V((0, -.6, .8))]
PIEL = ("f0ba94", "d18f6b", "94594a"); PELO = ("43322c", "2b1f1d", "171012"); LONA = ("e9d9b4", "c9b081", "866f58"); TINTA = "120c14"
def conv(a): return np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1) * .1
def target(n): i = TN.index(n); a, b = D_["to"][i], D_["to"][i + 1]; o = np.zeros_like(D_["V"]); o[D_["ti"][a:b]] = D_["td"][a:b]; return o
def suave(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def normales(P, F):
    n = np.zeros_like(P); a, b, c, d = (P[F[:, i]] for i in range(4)); f = np.cross(c - a, d - b)
    for i in range(4): np.add.at(n, F[:, i], f)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def aristas(F): e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); e.sort(1); return np.unique(e, axis=0, return_inverse=True)
def alisar(P, F, n, k=.5, fijo=None):
    E, _ = aristas(F); g = np.zeros(len(P)); np.add.at(g, E[:, 0], 1); np.add.at(g, E[:, 1], 1)
    for _ in range(n):
        s = np.zeros_like(P); np.add.at(s, E[:, 0], P[E[:, 1]]); np.add.at(s, E[:, 1], P[E[:, 0]]); q = P + k * (s / g[:, None] - P); P = q if fijo is None else np.where(fijo[:, None], P, q)
    return P
def subdiv(F, *A):
    """Divide cada cuadro en 4; interpola posiciones, pesos y expresiones."""
    n = len(A[0]); E, inv = aristas(F); inv = inv.reshape(4, -1).T; c = np.arange(len(F)) + n + len(E); m = inv + n; Q = np.concatenate([np.stack([F[:, i], m[:, i], c, m[:, i - 1]], 1) for i in range(4)])
    return Q, [np.concatenate([a, (a[E[:, 0]] + a[E[:, 1]]) / 2, a[F].mean(1)]) for a in A]
def recorta(F, m, *A):
    F = F[m]; u, i = np.unique(F, return_inverse=True); return i.reshape(-1, 4), [a[u] for a in A], u
def bordes(F): e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); s = np.sort(e, 1); _, i, c = np.unique(s, axis=0, return_inverse=True, return_counts=True); return e[c[i] == 1]
def orilla(P, F, n=14):
    """Empareja las orillas de la tela (bastillas, puños, cuello)."""
    e = bordes(F); g = np.zeros(len(P)); np.add.at(g, e[:, 0], 1); np.add.at(g, e[:, 1], 1); u = g > 0; P = P.copy()
    for _ in range(n): s = np.zeros_like(P); np.add.at(s, e[:, 0], P[e[:, 1]]); np.add.at(s, e[:, 1], P[e[:, 0]]); P[u] = P[u] * .5 + .5 * s[u] / g[u][:, None]
    return P
def curva(p, n):
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for t in np.linspace(0, len(p) - 1.0001, n): i = int(t); u = t - i; a, b, c, d = q[i:i + 4]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)
# ---------- materiales
def _rampa(t, fac, pal, c1, c2):
    q = t.nodes.new("ShaderNodeValToRGB"); q.color_ramp.interpolation = 'CONSTANT'; e = q.color_ramp.elements; e[0].position = 0; e[0].color = (*lin(hx(pal[2])), 1); e[1].position = c1; e[1].color = (*lin(hx(pal[1])), 1); n = e.new(c2); n.color = (*lin(hx(pal[0])), 1); t.links.new(fac, q.inputs[0]); return q.outputs[0]
def _attr(t, n): a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = n; return a
def _mezcla(t, f, a, b): m = t.nodes.new("ShaderNodeMix"); m.data_type = 'RGBA'; t.links.new(f, m.inputs[0]); t.links.new(a, m.inputs[6]); t.links.new(b, m.inputs[7]); return m.outputs[2]
def _op(t, op, a, b): m = t.nodes.new("ShaderNodeMath"); m.operation = op; t.links.new(a, m.inputs[0]); m.inputs[1].default_value = b; return m.outputs[0]
def _color(t, c): n = t.nodes.new("ShaderNodeRGB"); n.outputs[0].default_value = (*lin(hx(c)), 1); return n.outputs[0]
CONTRA = [V((.55, .75, .38)), (.62, .80, 1.0), .85]   # luz de contorno: dirección (mundo), color, fuerza
def suave2(t, f, a, b): m = t.nodes.new("ShaderNodeMapRange"); m.interpolation_type = 'SMOOTHSTEP'; m.inputs[1].default_value = a; m.inputs[2].default_value = b; t.links.new(f, m.inputs[0]); return m.outputs[0]
def _rampa2(t, fac, pal, c1, c2):
    """Luz -> sombra con paso suave y una franja más saturada en la frontera (así se ve la piel y la tela iluminada de verdad)."""
    q = t.nodes.new("ShaderNodeValToRGB"); q.color_ramp.interpolation = 'EASE'; e = q.color_ramp.elements; S, M, L = (np.array(hx(p_)) for p_ in (pal[2], pal[1], pal[0])); g = M.mean(); M2 = np.clip(g + (M - g) * 1.18, 0, 1); a = max(.02, c1); st = [(0, S * .88), (a, S), (a + (c2 - a) * .85, M2), (.80, L), (1, np.clip(L * 1.06, 0, 1))]
    e[0].position = 0; e[0].color = (*lin(st[0][1]), 1); e[1].position = 1; e[1].color = (*lin(st[-1][1]), 1)
    for x, c in st[1:-1]: n = e.new(float(x)); n.color = (*lin(c), 1)
    t.links.new(fac, q.inputs[0]); return q.outputs[0]
def _vec(t, op, a, b=None):
    m = t.nodes.new("ShaderNodeVectorMath"); m.operation = op; t.links.new(a, m.inputs[0])
    if b is not None:
        if hasattr(b, "links"): t.links.new(b, m.inputs[1])
        else: m.inputs[1].default_value = b
    return m
def material2(pal, zonas=(), cara=False, c1=.10, c2=.42, brillo=0., rug=.35, ao=.6, var=None):
    m = bpy.data.materials.new("h" + pal[0]); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); geo = t.nodes.new("ShaderNodeNewGeometry"); N_ = geo.outputs["Normal"]
    d = t.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1); r = t.nodes.new("ShaderNodeShaderToRGB"); t.links.new(d.outputs[0], r.inputs[0]); fac = r.outputs[0]
    if cara:
        a = _attr(t, "ns"); v = _vec(t, 'DOT_PRODUCT', a.outputs["Vector"]); l = t.nodes.new("ShaderNodeCombineXYZ"); l.name = "LUZ"; t.links.new(l.outputs[0], v.inputs[1]); N_ = a.outputs["Vector"]
        for i in range(3): l.inputs[i].default_value = LUZ[0][i]
        k = t.nodes.new("ShaderNodeMix"); k.inputs[0].default_value = .30; t.links.new(v.outputs["Value"], k.inputs[2]); t.links.new(fac, k.inputs[3]); fac = k.outputs[0]
    c = _rampa2(t, fac, pal, c1, c2)
    for n, p, g in zonas:
        a = _attr(t, n).outputs["Fac"]
        if n == "rub": c = _mezcla(t, a, c, _rampa2(t, fac, p, c1, c2)); continue
        c = _mezcla(t, suave2(t, a, -.0006, .0006), c, _rampa2(t, fac, p, c1, c2))
        if g: c = _mezcla(t, _op(t, 'LESS_THAN', _op(t, 'ABSOLUTE', a, 0), g * .5), c, _color(t, TINTA))
    if var:   # cada mechón un poco más claro u oscuro
        k = _attr(t, var).outputs["Fac"]; k = _op(t, 'ADD', _op(t, 'MULTIPLY', k, .7), .65); q = _vec(t, 'SCALE', c); t.links.new(k, q.inputs[3]); c = q.outputs[0]
    if ao:   # sombra suave en los huecos
        o_ = t.nodes.new("ShaderNodeAmbientOcclusion"); o_.inputs["Distance"].default_value = .07; o_.samples = 8; k = _op(t, 'ADD', _op(t, 'MULTIPLY', suave2(t, o_.outputs["AO"], .15, .95), ao), 1 - ao); q = _vec(t, 'SCALE', c); t.links.new(k, q.inputs[3]); c = q.outputs[0]
    if brillo:
        g_ = t.nodes.new("ShaderNodeBsdfAnisotropic") if hasattr(bpy.types, "ShaderNodeBsdfAnisotropic") else t.nodes.new("ShaderNodeBsdfGlossy"); g_.inputs["Roughness"].default_value = rug; r2 = t.nodes.new("ShaderNodeShaderToRGB"); t.links.new(g_.outputs[0], r2.inputs[0]); q = _vec(t, 'SCALE', r2.outputs[0]); q.inputs[3].default_value = brillo; q2 = _vec(t, 'MINIMUM', q.outputs[0], (.5, .5, .5)); w = _vec(t, 'ADD', c, q2.outputs[0]); c = w.outputs[0]
    lw = t.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; bo = suave2(t, lw.outputs["Facing"], .48, .88); cn = t.nodes.new("ShaderNodeCombineXYZ"); cn.name = "CONTRA"
    for i in range(3): cn.inputs[i].default_value = CONTRA[0].normalized()[i]
    dn = _vec(t, 'DOT_PRODUCT', geo.outputs["Normal"], cn.outputs[0]).outputs["Value"]; k = t.nodes.new("ShaderNodeMath"); k.operation = 'MULTIPLY'; t.links.new(bo, k.inputs[0]); t.links.new(suave2(t, dn, .10, .55), k.inputs[1]); k2 = _op(t, 'MULTIPLY', k.outputs[0], CONTRA[2]); q = t.nodes.new("ShaderNodeVectorMath"); q.operation = 'SCALE'; q.inputs[0].default_value = CONTRA[1]; t.links.new(k2, q.inputs[3]); c = _vec(t, 'ADD', c, q.outputs[0]).outputs[0]
    e = t.nodes.new("ShaderNodeEmission"); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(c, e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m
def material3(pal, zonas=(), cara=False, c1=.10, c2=.42, brillo=0., rug=.35, ao=.6, var=None):
    """Pintado a mano: sombra, medio, luz y brillo en manchas planas de borde duro (ESTILO 3)."""
    m = bpy.data.materials.new("h" + pal[0]); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    d = t.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1); r = t.nodes.new("ShaderNodeShaderToRGB"); t.links.new(d.outputs[0], r.inputs[0]); fac = r.outputs[0]
    if cara:
        a = _attr(t, "ns"); v = _vec(t, 'DOT_PRODUCT', a.outputs["Vector"]); l = t.nodes.new("ShaderNodeCombineXYZ"); l.name = "LUZ"; t.links.new(l.outputs[0], v.inputs[1])
        for i in range(3): l.inputs[i].default_value = LUZ[0][i]
        k = t.nodes.new("ShaderNodeMix"); k.inputs[0].default_value = .12 if var else .25; t.links.new(v.outputs["Value"], k.inputs[2]); t.links.new(fac, k.inputs[3]); fac = k.outputs[0]
    if ao:
        o_ = t.nodes.new("ShaderNodeAmbientOcclusion"); o_.inputs["Distance"].default_value = .05; o_.samples = 12; k = t.nodes.new("ShaderNodeMath"); k.operation = 'MULTIPLY'; t.links.new(fac, k.inputs[0]); t.links.new(_op(t, 'ADD', _op(t, 'MULTIPLY', suave2(t, o_.outputs["AO"], .30, .92), ao), 1 - ao), k.inputs[1]); fac = k.outputs[0]
    def ramp(p):
        q = t.nodes.new("ShaderNodeValToRGB"); q.color_ramp.interpolation = 'LINEAR'; e = q.color_ramp.elements; S, M, L = (np.array(hx(x)) for x in (p[2], p[1], p[0])); T = [S * (.96 if cara else .80), S * .5 + M * .5, M * .45 + L * .55, L, np.clip(L * 1.10 + .045, 0, 1)]
        if p[0] == p[2]: T = [L] * 5
        x = (.10, .42, .68, .90) if cara and c1 > 0 else (max(.03, c1), .30, .60, .86) if cara else (max(.05, c1), .34, .66, .93); b = .012; st = [(0, T[0])]
        for i, h in enumerate(x): st += [(h - b, T[i]), (h + b, T[i + 1])]
        e[0].position = 0; e[0].color = (*lin(T[0]), 1); e[1].position = 1; e[1].color = (*lin(T[-1]), 1)
        for h, c in st[1:]: n = e.new(float(h)); n.color = (*lin(c), 1)
        t.links.new(fac, q.inputs[0]); return q.outputs[0]
    c = ramp(pal)
    for n, p, g in zonas:
        if n == "rub": continue
        a = _attr(t, n).outputs["Fac"]; c = _mezcla(t, suave2(t, a, -.0004, .0004), c, ramp(p))
    if var: k = _op(t, 'ADD', _op(t, 'MULTIPLY', _attr(t, var).outputs["Fac"], .28), .84); q = _vec(t, 'SCALE', c); t.links.new(k, q.inputs[3]); c = q.outputs[0]
    e = t.nodes.new("ShaderNodeEmission"); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(c, e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m
comic3d.GANCHO = lambda pal, c1, c2: (material3 if ESTILO == 3 else material2)(pal, (), False, c1, c2, ao=.65) if ESTILO >= 2 else None
ESTILO = int(os.environ.get("ESTILO", 3))   # 1 = cómic plano (video 1), 2 = luz suave, mechones y arrugas
def ruido(P, k, s=0):
    """Ruido de valor 3D suave (-1 a 1)."""
    Q = np.asarray(P, float) * k + 71.3 + s * 17.1; i = np.floor(Q).astype(np.int64); f = Q - i; f = f * f * (3 - 2 * f); h = lambda a, b, c: (((a * 73856093) ^ (b * 19349663) ^ (c * 83492791) ^ (s * 2654435)) % 10007) / 5003.5 - 1; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + h(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c) * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return r
def material(pal, zonas=(), cara=False, c1=.10, c2=.42, **k):
    if ESTILO == 3: return material3(pal, zonas, cara, c1, c2, **k)
    if ESTILO == 2: return material2(pal, zonas, cara, c1, c2, **k)
    return material1(pal, zonas, cara, c1, c2)
def material1(pal, zonas=(), cara=False, c1=.10, c2=.42):
    """zonas = [(atributo, paleta, grosor de línea)]: el color cambia donde el atributo > 0, con línea de tinta en el borde."""
    m = bpy.data.materials.new("h" + pal[0]); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    if cara:
        a = _attr(t, "ns"); d = t.nodes.new("ShaderNodeVectorMath"); d.operation = 'DOT_PRODUCT'; l = t.nodes.new("ShaderNodeCombineXYZ"); l.name = "LUZ"
        for i in range(3): l.inputs[i].default_value = LUZ[0][i]
        t.links.new(a.outputs["Vector"], d.inputs[0]); t.links.new(l.outputs[0], d.inputs[1]); fac = d.outputs["Value"]
    else: d = t.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1); r = t.nodes.new("ShaderNodeShaderToRGB"); t.links.new(d.outputs[0], r.inputs[0]); fac = r.outputs[0]
    c = _rampa(t, fac, pal, c1, c2)
    for n, p, g in zonas:
        a = _attr(t, n).outputs["Fac"]; c = _mezcla(t, _op(t, 'GREATER_THAN', a, 0), c, _rampa(t, fac, p, c1, c2))
        if g: c = _mezcla(t, _op(t, 'LESS_THAN', _op(t, 'ABSOLUTE', a, 0), g), c, _color(t, TINTA))
    e = t.nodes.new("ShaderNodeEmission"); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(c, e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m
def luz(rot, e=3.0):
    sol(rot, e); q = bpy.context.object.rotation_euler.to_matrix() @ V((0, 0, 1)); LUZ[0] = q
    for m in bpy.data.materials:
        n = m.node_tree.nodes.get("LUZ") if m.node_tree else None
        if n: [setattr(n.inputs[i], "default_value", q[i]) for i in range(3)]
# ---------- piezas sueltas
def torno(perfil, c, rx, ry, n=36, tapa=True):
    P = [[c[0] + rx * k * math.cos(a), c[1] + ry * k * math.sin(a), c[2] + z] for k, z in perfil for a in [2 * math.pi * i / n for i in range(n)]]; m = len(perfil); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]; return np.array(P, np.float32), np.array(F)
def bola(c, r, n=14):
    P = [[c[0] + r[0] * math.sin(a) * math.cos(b), c[1] + r[1] * math.sin(a) * math.sin(b), c[2] + r[2] * math.cos(a)] for a in np.linspace(.02, math.pi - .02, n) for b in np.linspace(0, 2 * math.pi, 2 * n, endpoint=False)]; w = 2 * n; return np.array(P, np.float32), np.array([[i * w + j, (i + 1) * w + j, (i + 1) * w + (j + 1) % w, i * w + (j + 1) % w] for i in range(n - 1) for j in range(w)])
def tubito(p, r, n=10):
    p = np.array(p, float); r = np.broadcast_to(r, (len(p),)) if np.ndim(r) == 0 else np.array(r); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); P = []; u = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0])
    for q, d, k in zip(p, t, r): u = u - d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u); P += [q + k * (math.cos(a) * u + math.sin(a) * v) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(p) - 1) for j in range(n)]; m = len(P); P += [p[0], p[-1]]
    for j in range(0, n, 2): F += [[m, (j + 2) % n, j + 1, j], [m + 1, m - n + j, m - n + j + 1, m - n + (j + 2) % n]]
    return np.array(P, np.float32), np.array(F)
def caja(c, r, b=.18):
    """Bloque acolchado (superelipsoide): esquinas redondas."""
    P, F = bola((0, 0, 0), (1, 1, 1), 16); f = lambda x: np.sign(x) * np.abs(x) ** .32; P = f(P / np.linalg.norm(P, axis=1, keepdims=True)); P /= np.abs(P).max(0); return P * np.array(r) + np.array(c), F
def une(*L):
    P, F, k = [], [], 0
    for p, f in L: P.append(p); F.append(np.asarray(f) + k); k += len(p)
    return np.concatenate(P), np.concatenate(F)
CARAC = float(os.environ.get('CARAC', 0 if ESTILO == 1 else 1))   # 1 = personajes con más carácter: cabeza y ojos grandes, gestos exagerados, nunca quietos del todo; 0 = proporción real
RELOJ = [0.]   # segundo actual; lo pone el motor para la respiración y el balanceo
ALZA = 1 if ESTILO == 3 else 0   # sube la cabeza agrandada para que la barbilla no se meta en el cuello de la ropa
CABEZA = 1 + (.14 if ESTILO == 3 else .21) * CARAC
OJOS = 1.25 if ESTILO == 1 else 1.7 if ESTILO == 3 else 2.1 + 1.7 * CARAC
class Persona:
    def __init__(s, sexo="male", edad=.15, peso=0., piel=PIEL, pelo=PELO, saco=("f1eee6", "c6cad8", "7a819f"), pan=("39405a", "272c42", "161928"), estilo="camisa", bigote=True, chaleco=False, falda=False, abrigo=False, gorro=None, sombrero=("7a4a6a", "573450", "2f1d33"), rasgos=None, det=1, alto=None, mandil=False, barba=False, galones=0, medallas=False, escudo=False, peto=None, manguito=False, ceja=1., mandil_col=None, corbata=("7c2f36", "5a2029", "33121b")):
        s.n = bpy.data.objects.new("persona", None); bpy.context.scene.collection.objects.link(s.n); s.p = []; s.sexo = sexo; s.larga = falda or abrigo; s.cierre = 1 + .16 * max(0, (rasgos or {}).get('d-l-eye-scale-incr', OJOS) - OJOS); s.sexo = sexo; det = det if sexo else 1; s.fino = bool(det)
        Vb = D_["V"].copy(); a = edad; pw = "averageweight" if peso == 0 else "maxweight" if peso > 0 else "minweight"
        for e, k in (("young", 1 - a), ("old", a)):
            Vb += k * (target(f"cau-{sexo}-{e}") + (1 - abs(peso)) * target(f"uni-{sexo}-{e}-averageweight") + (abs(peso) * target(f"uni-{sexo}-{e}-{pw}") if peso else 0))
        for n, k in {**{"d-l-eye-scale-incr": OJOS, "d-r-eye-scale-incr": OJOS}, **(rasgos or {})}.items(): Vb += k * target(n)
        P = conv(Vb); z0 = P[:13380, 2].min(); alt = alto or (1.74 if sexo == "male" else 1.63); esc = alt / (P[:13380, 2].max() - z0); P[:, 2] -= z0; P *= esc; s.esc = esc
        s.J = {k: V(P[r[0]:r[1] + 1].mean(0)) for k, r in JJ.items() if r}; y0 = s.J["pelvis.head"].y; P[:, 1] -= y0; [setattr(v, "y", v.y - y0) for v in s.J.values()]
        W = D_["w"].astype(np.float32); X = np.stack([conv(target(t)) * esc for t in EXP]); s.nx = {t[2:]: i for i, t in enumerate(EXP)}; F, g = D_["F"], D_["g"]; J = s.J
        # huesos extra: antebrazo con medio giro
        s.B = BN + ["tw_l", "tw_r"]; W = np.c_[W, np.zeros((len(W), 2), np.float32)]
        for L in "lr":
            a_, b_ = np.array(J[f"lowerarm_{L}.head"]), np.array(J[f"hand_{L}.head"]); u = suave(((P - a_) @ (b_ - a_)) / ((b_ - a_) @ (b_ - a_)), .25, .95); i = IB[f"lowerarm_{L}"]; W[:, len(BN) + "lr".index(L)] = W[:, i] * u; W[:, i] *= 1 - u
        W /= np.maximum(W.sum(1, keepdims=True), 1e-6); X2 = X.transpose(1, 0, 2).reshape(len(P), -1); s.zm = J["hand_l.head"].z
        if sexo == "female" and ESTILO == 3:   # cuello más fino
            n0 = np.array(J["neck_01.head"]); e0 = np.array(J["head.head"]) - n0; l0 = np.linalg.norm(e0); e0 /= l0; al_ = (P - n0) @ e0; kn = W[:, s.B.index("neck_01")] * suave(al_, -.02, .02) * suave(-al_, -l0 - .035, -l0 + .015); P = P - (P - n0 - al_[:, None] * e0) * (.17 * kn)[:, None]
        body = g == GN.index("body"); cu = P[F].mean(1); wf = W[F].mean(1); wc = lambda *b: sum(wf[:, s.B.index(x)] for x in b)
        # --- cabeza (con pelo pintado y con volumen)
        cab = body & (wc("head", "neck_01") > .5); Fc, (Pc, Wc, Xc), u = recorta(F, cab, P, W, X2)
        for _ in range(det): Fc, (Pc, Wc, Xc) = subdiv(Fc, Pc, Wc, Xc); Pc = Pc + .5 * (alisar(Pc, Fc, 1) - Pc)
        s.ojo = {}; oj = []
        for L in "lr": r = OJ[f"helper-{L}-eye"][0]; q = P[r[0]:r[1] + 1]; s.ojo[L] = ((q.max(0) + q.min(0)) / 2, float((q.max(0) - q.min(0)).max() / 2))
        eo = s.ojo["l"][0]; ze, xe, yo = eo[2], abs(eo[0]), eo[1]; yc = J["head.head"].y + .012 * esc * 10 / 10; top = Pc[:, 2].max(); H = top - ze
        ang = np.degrees(np.arctan2(np.abs(Pc[:, 0]), -(Pc[:, 1] - (yo + .085)))); hb = [(0, .50 * H), (25, .50 * H), (48, .44 * H), (62, .30 * H), (70, .10 * H), (76, -.14 * H), (83, -.12 * H), (88, .17 * H), (104, .20 * H), (116, .06 * H), (128, -.32 * H), (150, -.44 * H), (180, -.46 * H)] if sexo == "male" else [(0, .44 * H), (30, .40 * H), (55, .18 * H), (75, -.10 * H), (100, -.16 * H), (130, -.42 * H), (180, -.70 * H)]
        if ESTILO == 3:   # la piel del cuello bajo la ropa se encoge para que nunca se asome
            n0 = np.array(J["neck_01.head"]); e0 = np.array(J["head.head"]) - n0; e0 /= np.linalg.norm(e0); al_ = (Pc - n0) @ e0; ra = Pc - n0 - al_[:, None] * e0; fr_ = -ra[:, 1] / np.maximum(np.linalg.norm(ra, axis=1), 1e-6); Pc = Pc - ra * (.30 * suave(-al_, -(.040 - .018 * fr_), -(.022 - .018 * fr_)))[:, None]
        sp = Pc[:, 2] - ze - np.interp(ang, *zip(*hb)); lado = Pc[:, 0]; ray = suave(-ang, -52, -20) * (sexo == "male"); sp = sp - ray * (.016 * np.exp(-((lado - .034) / .010) ** 2) - .010 * np.exp(-((lado + .012) / .030) ** 2)) - .0025 * np.sin(lado * 260) * ray; N = normales(Pc, Fc); vol = suave(sp, -.001, .022) * (.0125 if sexo == "male" else .02) * (1 + .35 * suave(Pc[:, 2] - ze, .3 * H, .7 * H) - .75 * suave(Pc[:, 2] - ze, .84 * H, 1.0 * H)); vol += .013 * suave(sp, .001, .02) * np.exp(-(((Pc[:, 0] + .015) / .038) ** 2 + ((ang) / 50) ** 2)) * (sexo == "male"); lisa = alisar(N, Fc, 4); lisa /= np.linalg.norm(lisa, axis=1, keepdims=True); 
        if gorro in ("chef", "gorra", "bombin", "dama"): vol *= 1 - .75 * suave(Pc[:, 2] - ze, .32 * H, .5 * H)
        Pp = Pc + lisa * vol[:, None]; pe_ = sp > .012; Pp = np.where(pe_[:, None], alisar(Pp, Fc, 5, .6), Pp)
        mo = conv(target("d-mouth-scale-horiz-incr")); mx = mo[:13380, 0]; b = [P[np.argmax(mx)], P[np.argmin(mx)]]; zb, hw = (b[0][2] + b[1][2]) / 2, abs(b[0][0] - b[1][0]) / 2; hw = min(max(hw, .02), .03); fr = Pc[:, 1] < yo + .02
        sl = np.where(fr, 1 - np.sqrt((Pc[:, 0] / (hw * 1.02)) ** 2 + ((Pc[:, 2] - zb) / .0098) ** 2), -1) * .01; s.zb = zb; s.alza = (CABEZA - 1) * max(0, J['head.head'].z - (zb - .05)) + .006
        ba = np.minimum.reduce([zb + .008 + .80 * np.maximum(np.abs(Pc[:, 0]) - .032, 0) - Pc[:, 2], .02 * (np.sqrt((Pc[:, 0] / (hw * 1.05)) ** 2 + ((Pc[:, 2] - zb + .002) / .0125) ** 2) - 1), yo + .085 - Pc[:, 1], Pc[:, 2] - zb + .078]) if barba else np.full(len(Pc), -.01)
        if barba: Pp = Pp + (lisa * (.0085 * suave(ba, 0, .014))[:, None] + np.array((0, -.25, -1.)) * (.007 * suave(ba, .004, .02) * np.exp(-(Pc[:, 0] / .035) ** 2) * suave(-Pc[:, 2], -zb + .012, -zb + .05))[:, None])
        cc = np.array([0, yo + .085, ze - .01]); s.cc_ = cc; d = Pp - cc; d /= np.linalg.norm(d, axis=1, keepdims=True); Np = normales(Pp, Fc); fr3 = np.clip(sum(np.exp(-(((np.abs(Pp[:, 0]) - a_) / b_) ** 2 + ((Pp[:, 2] - c_) / d_) ** 2)) for a_, b_, c_, d_ in ((0, .020, ze - .030, .032), (xe, .024, ze + .004, .018), (0, .036, zb, .018))), 0, 1)[:, None] if ESTILO == 3 else 1; Ns = alisar(Np, Fc, 14) if ESTILO == 3 else Np; Np = Np * fr3 + Ns * (1 - fr3); ns = Np * .62 + d * .38; ns /= np.linalg.norm(ns, axis=1, keepdims=True)
        lab = tuple("%02x%02x%02x" % tuple(int(int(p[i:i + 2], 16) * k) for i, k in (((0, .93), (2, .80), (4, .80)) if sexo == "male" else ((0, .86), (2, .60), (4, .60)))) for p in piel)
        peina = np.where((sp > .006), .16 - np.abs(np.sin((Pc[:, 0] + .35 * (Pc[:, 1] - yo) * np.sign(Pc[:, 0] - .034) + .08 * (Pc[:, 2] - ze)) * 150)) - 1.2 * np.abs(Pc[:, 2] - ze - .72 * H) / H, -1)
        s._malla("piel", Pp, Fc, Wc, material(piel, [*([("rub", tuple("%02x%02x%02x" % (min(255, int(int(p_[0:2], 16) * 1.0)), int(int(p_[2:4], 16) * .74), int(int(p_[4:6], 16) * .70)) for p_ in piel), 0)] if ESTILO == 2 else []), ("lab", lab, 0), ("pel", pelo, .0016), *([("den", ("5a1a1e", "42 1216".replace(" ", ""), "26090c"), 0)] if CARAC else []), *([("bar", pelo, 0)] if barba else []), *([("pes", ("1c1214",) * 3, 0)] if ESTILO == 3 else []), ("bri", tuple("%02x%02x%02x" % tuple(min(255, int(int(p_[i:i + 2], 16) * 1.45) + 8) for i in (0, 2, 4)) for p_ in pelo), 0)], True, .02, .36, **(dict(brillo=.05, rug=.40) if ESTILO == 2 else {})), .0032, X=Xc, attr=dict(pel=sp, bar=ba, lab=sl, bri=peina if ESTILO == 1 else peina * 0 - 1, rub=s._rubor(Pp, ze, xe, yo), **(dict(den=s._dentro(Pp, Fc, zb, hw, yo)) if CARAC else {}), **(dict(pes=np.zeros(len(Pp))) if ESTILO == 3 else {})), ns=ns); s.hd = (Pp, Fc, Wc, Xc); s.pes = s._pestana(Pp, Fc) if ESTILO == 3 else None; s.ba = ba; bvh = BVHTree.FromPolygons(Pp.tolist(), Fc.tolist()); s.bvc = bvh
        def cara(x, z, o=0.):
            h = bvh.ray_cast(V((x, -1, z)), V((0, 1, 0))); return np.array(h[0]) + np.array((0, -o, 0)) if h[0] else np.array((x, yo - .02, z))
        # --- ojos
        for L in "lr":
            c, r = s.ojo[L]; r *= .985; Pe, Fe = bola((0, 0, 0), (r, r, r), 20); Pe = np.stack([Pe[:, 0], -Pe[:, 2], Pe[:, 1]], 1); k = np.degrees(np.arccos(np.clip(-Pe[:, 1] / r, -1, 1))); Wh = np.zeros((len(Pe), len(s.B)), np.float32); Wh[:, IB["head"]] = 1
            m = material(("fbf8f2", "e6e4ea", "b9bccf"), [("aro", ("2c1a12",) * 3, 0), ("iri", ("6b4a30", "553a27", "3c2a20"), .0), ("lum", ("b07a45", "a06c3c", "7a5030"), 0), ("pup", ("17100f",) * 3, 0)] if ESTILO == 2 else [("iri", ("6b4a30", "553a27", "3c2a20"), .0), ("pup", ("17100f",) * 3, 0)], True, -.4, .0, **(dict(ao=.0) if ESTILO == 2 else {})); s._malla("ojo" + L, Pe + c, Fe, Wh, m, 0, attr=dict(aro=(31 - k) * .01, iri=(27.5 - k) * .01, lum=np.minimum(24.5 - k, (-Pe[:, 2] / r - .06) * 60) * .01, pup=(13.5 - k) * .01), ns=Pe / r, ojo=(c, r)); Pg, Fg = bola((-.35 * r * .5, -r * 1.0, .36 * r * .5), (r * (.11 if ESTILO == 1 else .15), r * .03, r * (.11 if ESTILO == 1 else .15)), 9); s._malla("ojo" + L, Pg + c, Fg, np.repeat(Wh[:1], len(Pg), 0), plano("ffffff"), 0, ojo=(c, r))
        if ESTILO >= 2 and det and gorro in (None, "cofia"): s._mechones(sp, ze, H, yo, pelo, sexo, gorro)
        if ESTILO == 3 and det: h_ = cara(0, zb); s._pieza('fondo', *bola((0, h_[1] + .034, zb - .012), (.021, .010, .024), 12), 'head', plano('3a1216'), 0)   # fondo oscuro de la boca
        if barba: s._barbas(ba, zb, yo, pelo)
        # --- cejas y bigote sobre la piel
        pm = material(pelo) if ESTILO != 3 else material((pelo[1], pelo[1], pelo[2])) if int(pelo[0][:2], 16) > 190 else plano('%02x%02x%02x' % tuple(int(int(pelo[2][i:i + 2], 16) * .9) for i in (0, 2, 4)))
        for q in (-1, 1):
            z = ze + .0215 * esc / esc; pts = [cara(q * x, z + dz, .0012) for x, dz in (((xe - .0185, -.002), (xe - .008, .0025), (xe + .006, .005), (xe + .021, .0005)) if sexo == 'male' or ESTILO < 3 else ((xe - .0170, .0012), (xe - .006, .0034), (xe + .008, .0046), (xe + .021, .0002)))]; g_ = (.0050, .0056, .0046, .0014) if sexo == "male" and ESTILO == 3 else (.0036, .0043, .0038, .0014) if sexo == "male" else tuple(ceja * x_ for x_ in ((.0030, .0034, .0028, .0010) if ESTILO == 3 else (.0018, .0024, .002, .0009))); s._pega("ceja", *tubito(np.array([[np.interp(t, range(4), [p[i] for p in pts]) for i in range(3)] for t in np.linspace(0, 3, 13)]), np.interp(np.linspace(0, 3, 13), range(4), g_)), s.hd, pm, .0007)
            if bigote:
                f = [(0.0005, .0125), (.008, .0115), (.017, .0085), (.026, .0045), (.033, .006)] if bigote == True else [(.0005, .012), (.009, .012), (.018, .009), (.025, .004), (.029, -.002)]; pts = [cara(q * x, zb + dz, .0026) for x, dz in f]; T = np.linspace(0, 4, 17); s._pega("bigote", *tubito(np.array([[np.interp(t, range(5), [p[i] for p in pts]) for i in range(3)] for t in T]), np.interp(T, range(5), (.0046, .0055, .005, .0034, .001))), s.hd, pm, .0009)
        # --- manos
        for L in "lr":
            h = body & (wc(*[b_ for b_ in s.B if b_.endswith("_" + L) and b_.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb")]) + wc("tw_" + L) * (cu[:, 2] < 9) > .72); Fh, (Ph, Wh), _ = recorta(F, h, P, W); Fh, (Ph, Wh) = subdiv(Fh, Ph, Wh); Ph = alisar(Ph, Fh, 1, .35); s._malla("mano" + L, Ph, Fh, Wh, material(piel), .0026)
        # --- ropa: sale de la malla "tights", alisada y separada del cuerpo
        tg = g == GN.index("helper-tights"); Ft, (Pt, Wt), _ = recorta(F, tg, P, W); E0 = Pt.copy(); hol = .010 if estilo != "vestido" else .006
        Pt = alisar(Pt, Ft, 3, .5); Pt = Pt + normales(Pt, Ft) * hol; ct = Pt[Ft].mean(1); wt = Wt[Ft].mean(1); pier = sum(wt[:, IB[x]] for x in ("thigh_l", "thigh_r", "calf_l", "calf_r", "foot_l", "foot_r", "ball_l", "ball_r")); zc = J["pelvis.head"].z + .035; torso = (ct[:, 2] > zc - .03) & (ct[:, 2] < J["neck_01.head"].z + .012) | (sum(wt[:, s.B.index(x)] for x in s.B if x.startswith(("upperarm", "lowerarm", "tw_", "hand"))) > .4); s.zc = zc
        Fs, (Ps, Ws), _ = recorta(Ft, torso, Pt, Wt); Fs, (Ps, Ws) = subdiv(Fs, Ps, Ws); Ps = orilla(alisar(Ps, Fs, 2), Fs); Fs, (Ps, Ws) = subdiv(Fs, Ps, Ws) if det else (Fs, (Ps, Ws)); Ps = s._arrugas(Ps, Fs, Ws) if ESTILO == 2 else s._lisa(Ps, Fs, Ws) if ESTILO == 3 else Ps; s.tr = (Ps, Fs, Ws, None); bvt = BVHTree.FromPolygons(Ps.tolist(), Fs.tolist()); s.bvt = bvt
        def pecho(x, z, o=0., y=-1): h_ = bvt.ray_cast(V((x, y, z)), V((0, -y, 0))); return np.array(h_[0]) + np.array((0, o * y, 0)) if h_[0] else np.array((x, .1 * y, z))
        s.pecho = pecho; zn = J["neck_01.head"].z; zs = J["upperarm_l.head"].z; x, y, z = Ps.T; fte = y < J["spine_02.head"].y; at = {}; zo = []
        brazo = sum(Ws[:, s.B.index(b_)] for b_ in s.B if b_.startswith(("lowerarm", "tw_", "hand", "upperarm")))
        if estilo in ("traje", "abrigo"):
            zv = zs - (.055 if galones else .20); v = np.where(fte, (z - zv) * (.50 if galones else .42) - np.abs(x), -1); at["v"] = np.minimum(v, .3); at["co"] = np.where(fte, np.minimum(.019 + .012 * suave(zs + .02 - z, 0, .2) - np.abs(x), z - zv - .004), -1); at["co"] = np.minimum(at["co"], at["v"]) if galones else at["co"]; zo = [("v", ("f4f1ea", "cfd2df", "8d93b0"), .0022), ("co", corbata, .0012)]
        elif estilo == "chef": pass
        if peto:   # peto blanco del uniforme (y la cruz roja de enfermera)
            hz_ = zs + .038 - z; at["pe"] = np.where(fte, np.minimum(.066 + .13 * np.clip(hz_, 0, .3) - np.abs(x), hz_), -1); zo = zo + [("pe", ("fbf8f0", "dfe1ea", "a3a9c4"), .0012)]
            if peto == "cruz": zc_ = zs - .085; a1, a2 = .036, .0125; at["cr"] = np.where(fte, np.maximum(np.minimum(a1 - np.abs(x), a2 - np.abs(z - zc_)), np.minimum(a2 - np.abs(x), a1 - np.abs(z - zc_))), -1); zo = zo + [("cr", ("cf2f34", "a02128", "5e1219"), 0)]
        if manguito:
            mg = np.full(len(Ps), -1.)
            for L in "lr": a_, b_ = np.array(J[f"lowerarm_{L}.head"]), np.array(J[f"hand_{L}.head"]); e_ = (b_ - a_) / np.linalg.norm(b_ - a_); wb = sum(Ws[:, s.B.index(k_ + L)] for k_ in ("lowerarm_", "tw_", "hand_")); mg = np.maximum(mg, np.where(wb > .3, (Ps - a_) @ e_ - .035, -1))
            at["mg"] = mg; zo = zo + [("mg", ("fbf8f0", "dfe1ea", "a3a9c4"), .0012)]
        if manguito:   # manga abombada de la época: ancha en el brazo y recogida en el codo
            for L in "lr": a_, b_ = np.array(J[f"upperarm_{L}.head"]), np.array(J[f"lowerarm_{L}.head"]); e_ = b_ - a_; u_ = (Ps - a_) @ e_ / (e_ @ e_); wb = sum(Ws[:, s.B.index(k_ + L)] for k_ in ("upperarm_", "lowerarm_", "tw_")); Ps = Ps + alisar(normales(Ps, Fs), Fs, 6) * (wb * .013 * suave(u_, .05, .45) * suave(-u_, -1.12, -.80))[:, None]
        s._malla("saco", Ps, Fs, Ws, material(saco, zo), .0042, attr=at)
        # cuello: banda de pie que sigue el contorno del cuello real
        c0 = np.array(J["neck_01.head"]); Q = []; na = 40; alt_c = {"chef": .036, "camisa": .032, "traje": .034, "abrigo": .036, "vestido": .042}[estilo]; ej = (np.array(J["head.head"]) - c0); ej /= np.linalg.norm(ej); hay = []
        for i in range(na):
            a_ = 2 * math.pi * i / na; dd = V((math.sin(a_), -math.cos(a_), 0)); o = V(c0 + ej * .030); h_ = bvh.ray_cast(o, dd); r_ = (h_[0] - o).length if h_[0] else .055; hay.append(r_)
        hay = np.array(hay); hay = np.convolve(np.r_[hay[-3:], hay, hay[:3]], np.ones(7) / 7, "valid")
        if ESTILO == 3:
            for _ in range(4): hay = np.convolve(np.r_[hay[-4:], hay, hay[:4]], np.ones(9) / 9, "valid")
            hay = (hay + np.roll(hay[::-1], 1)) / 2 + .003
        for h_, ex in (((-.050, .004), (-.012, .004)) if estilo in ("traje", "abrigo") and ESTILO == 3 else ((-.046, .008), (-.010, .0105)) if ESTILO == 3 else ((-.030, .004), (-.008, .0085))) + ((alt_c * .55, .0075), (alt_c, .0085), (alt_c + .001, .0045), (alt_c * .4, .003)):
            for i in range(na): a_ = 2 * math.pi * i / na; caida = (-.022 if ESTILO == 3 else -.010) * math.cos(a_) ; q = c0 + ej * (.030 + h_ - .012) + (hay[i] + ex) * np.array((math.sin(a_), -math.cos(a_), 0)); q[2] += caida - .004; Q.append(q)
        Fq = np.array([[i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j] for i in range(5) for j in range(na)]); wn = np.zeros((len(Q), len(s.B)), np.float32); wn[:, IB["neck_01"]] = .45; wn[:, IB["spine_03"]] = .55; blan = estilo in ("traje", "abrigo", "vestido"); s._malla("cuello", np.array(Q, np.float32), Fq, wn, material(("f8f5ee", "d3d6e2", "8d93b0") if blan else saco), .0028)
        # puños
        for L in "lr":
            a_, b_ = np.array(J[f"lowerarm_{L}.head"]), np.array(J[f"hand_{L}.head"]); e = (b_ - a_) / np.linalg.norm(b_ - a_); pc = b_ - e * .012; m = np.linalg.norm(np.cross(Ps - pc, e), axis=1); sel = np.abs((Ps - pc) @ e) < .03; sel &= m < .09; R_ = m[sel].max() if sel.any() else .036; R_ = min(R_ + .004, .05); u_ = np.cross(e, (0, 1, 0)); u_ /= np.linalg.norm(u_); v_ = np.cross(e, u_); pf = [(-.055, R_ * .98), (-.05, R_ * 1.05), (.004, R_ * 1.03), (.008, R_ * .9), (-.01, R_ * .72)]
            Q = np.array([pc + e * h_ + r_ * (math.cos(t_) * u_ + math.sin(t_) * v_) for h_, r_ in pf for t_ in [2 * math.pi * i / 24 for i in range(24)]], np.float32); Fq = np.array([[i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j] for i in range(4) for j in range(24)]); wn = np.zeros((len(Q), len(s.B)), np.float32); wn[:, s.B.index("tw_" + L)] = 1; s._malla("puno" + L, Q, Fq, wn, material(("fbf8f0", "dfe1ea", "a3a9c4") if manguito or peto else saco), .003)
            if galones:   # galones dorados de la manga
                for g_ in range(galones):
                    pf2 = [(h_ - .064 - .0125 * g_, r_) for h_, r_ in ((-.0035, R_ * 1.02), (-.0035, R_ * 1.12), (.0035, R_ * 1.12), (.0035, R_ * 1.02))]; Q = np.array([pc + e * h_ + r_ * (math.cos(t_) * u_ + math.sin(t_) * v_) for h_, r_ in pf2 for t_ in [2 * math.pi * i / 24 for i in range(24)]], np.float32); Fg = np.array([[i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j] for i in range(3) for j in range(24)]); wn = np.zeros((len(Q), len(s.B)), np.float32); wn[:, s.B.index("tw_" + L)] = 1; s._malla("galon", Q, Fg, wn, material(("f0c04a", "c08a2c", "7a5218")), .0008)
        if medallas:
            for x_, c_ in ((.088, "f4f1ea"), (.112, "f4f1ea")):
                for k_, w_ in ((-1, .3), (0, .4), (1, .3)): s._pega("medalla", *caja(pecho(x_ + k_ * .0055, zs - .118, .003), (.0029, .002, .015), .1), s.tr, material((("3f6db0",) * 3, ("f4f1ea",) * 3, ("b8433f",) * 3)[k_ + 1]), 0, rigido=True)
                s._pega("medalla", *bola(pecho(x_, zs - .146, .005), (.0105, .003, .0105), 12), s.tr, material(("e9e6da", "b9b6ac", "77747a")), .0008, rigido=True)
        # botones
        bt = [(x_, z_) for x_ in (.0, .085) for z_ in (zs - .02, zs - .10, zs - .18, zs - .26)] if estilo == "chef" else [(0, zs - .23), (0, zs - .30)] if estilo in ("traje",) else [(q * .05, zs - (.10 if galones else .24) - (.085 if galones else .1) * i) for q in (-1, 1) for i in range(4 if galones else 3)] if estilo == "abrigo" else [(0, zs - .02 - .075 * i) for i in range(5)]
        cos = {"chef": [.064], "camisa": [.016], "vestido": [], "traje": [], "abrigo": []}[estilo]
        for x_ in cos: s._pega("costura", *tubito([pecho(x_, z_, .0006) for z_ in np.linspace(zn - .035, zc + .01, 26)], .0011, 6), s.tr, plano("7d84a2"), 0)
        if not chaleco and not peto:
            for x_, z_ in bt: s._pega("boton", *bola(pecho(x_ - (.0 if estilo != "chef" else .035), z_, .001), (.0085, .005, .0085), 8), s.tr, material(("5b6178", "444a62", "2a2e44") if estilo in ("chef", "camisa", "vestido") else ("f0c04a", "c08a2c", "7a5218") if galones else ("c9a25a", "9a773c", "5a4326")), .0012, rigido=True)
        # --- pantalón / falda
        zf = J["foot_l.head"].z; pz = (pier > .5) & (ct[:, 2] > zf - .02) | (ct[:, 2] <= zc) & (ct[:, 2] > J["thigh_l.head"].z - .25) & (np.abs(ct[:, 0]) < .2) & (sum(wt[:, s.B.index(x_)] for x_ in s.B if x_.startswith(("lowerarm", "tw_", "hand", "upperarm"))) < .2)
        if not falda:
            Fp, (Pp2, Wp), _ = recorta(Ft, pz, Pt, Wt); Fp, (Pp2, Wp) = subdiv(Fp, Pp2, Wp); Pp2 = orilla(alisar(Pp2, Fp, 3), Fp); nn = normales(Pp2, Fp); nn[:, 2] *= .2; Pp2 = Pp2 + nn * (.004 + .016 * suave(-Pp2[:, 2], -J["thigh_l.head"].z, -zf))[:, None]; Fp, (Pp2, Wp) = subdiv(Fp, Pp2, Wp) if det else (Fp, (Pp2, Wp)); s._malla("pantalon", Pp2, Fp, Wp, material(pan), .0042); bva = BVHTree.FromPolygons(Pp2.tolist(), Fp.tolist())
        else:
            bva = BVHTree.FromPolygons(Pt.tolist(), Ft.tolist())   # medias: al sentarse la falda sube y se ven las piernas
            md_ = (sum(wt[:, IB[x_]] for x_ in ("calf_l", "calf_r", "foot_l", "foot_r")) > .5) & (ct[:, 2] > zf - .02) & (ct[:, 2] < J["calf_l.head"].z - .06); Fm, (Pm, Wm), _ = recorta(Ft, md_, Pt, Wt); Pm = Pm - normales(Pm, Fm) * .006; Fm, (Pm, Wm) = subdiv(Fm, Pm, Wm); s._malla("medias", Pm, Fm, Wm, material(("3a3640", "28252e", "15131a")), .003)
        cint = []
        for i in range(48): a_ = 2 * math.pi * i / 48; dd = V((math.sin(a_), -math.cos(a_), 0)); o = V((0, .012, zc)); q = [(h_[0] - o).length for b_ in (bva, bvt) for dz in (-.02, 0, .02) for h_ in [b_.ray_cast(o + V((0, 0, dz)), dd)] if h_[0] and abs(h_[0].x) < .20]; cint.append(max(q + [.11]) + .004)
        tope = [min([(h_[0] - o).length for o in [V((0, .012, zc + .048))] for h_ in [bvt.ray_cast(o, V((math.sin(2 * math.pi * i / 48), -math.cos(2 * math.pi * i / 48), 0)))] if h_[0]] + [cint[i]]) for i in range(48)]; tope = np.convolve(np.r_[tope[-3:], tope, tope[:3]], np.ones(7) / 7, 'valid')
        cint = np.array(cint); cint = np.convolve(np.r_[cint[-3:], cint, cint[:3]], np.ones(7) / 7, 'valid') + .002
        if estilo in ("camisa", "vestido"): Q = np.array([[math.sin(a_) * ((tp_ + .010 if falda and h_ > .03 else c_) + (e_ if not falda or h_ != .044 else -.006)), .012 - math.cos(a_) * ((tp_ + .010 if falda and h_ > .03 else c_) + (e_ if not falda or h_ != .044 else -.006)), zc + h_] for h_, e_ in (((-.021, -.006), (-.02, .001), (.02, .001), (.021, -.006)) if not falda else ((-.046, .004), (-.045, .016), (.040, .014), (.044, -.004))) for a_, c_, tp_ in zip([2 * math.pi * i / 48 for i in range(48)], cint, tope)]); Fq = np.array([[i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j] for i in range(3) for j in range(48)]); s._pieza("cinturon", Q, Fq, "pelvis", material(("4a3630", "33241f", "1a1210") if not falda else ("fbf8f0", "dfe1ea", "a3a9c4") if peto else pan), .0028)
        if falda or abrigo or estilo in ("traje", "chef"):
          for mandil_ in ([False, True] if mandil else [False]):
              hem = .045 if falda else .50 if abrigo else zc - (.17 if estilo == "traje" else .11); mk = lambda ini, largo, r1x, r1y, sep: [(ini + (largo - ini) * t_, t_) for t_ in np.linspace(0, 1, 14)]
              lar = []; nz = 44; zt = zc + (.012 if falda else .035); RR = []
              for z_ in np.linspace(zt, hem, 15):
                  t_ = (zt - z_) / (zt - hem)
                  for i in range(nz):
                      a_ = 2 * math.pi * i / nz; dd = V((math.sin(a_), -math.cos(a_), 0)); o = V((0, .012, max(z_, zc - .12))); r_ = max([(h_[0] - o).length for b_ in (bvt, bva) for h_ in [b_.ray_cast(o, dd)] if h_[0] and abs(h_[0].x) < .21] + [.118 + .035 * abs(math.sin(a_))]); r_ += (.007 if not mandil_ else .013) + ((.115 + .02 * math.cos(3 * a_)) * t_ ** 1.05 if falda else (.055 if abrigo else .010) * t_); RR.append(r_); lar.append((math.sin(a_) * r_, .012 - math.cos(a_) * r_, z_))
              Q = np.array(lar, np.float32).reshape(15, nz, 3); 
              if falda:   # caída limpia: nunca se mete ni hace bultos, y arriba queda guardada dentro del cinturón
                  RR = np.maximum.accumulate(np.array(RR).reshape(15, nz), 0); c1_ = np.interp(np.arange(nz) * 48 / nz, range(49), np.r_[cint, cint[:1]]) + (.002 if not mandil_ else .007); zz_ = np.linspace(zt, hem, 15)[:, None]
                  for _ in range(4): RR = (np.roll(RR, 1, 1) + 2 * RR + np.roll(RR, -1, 1)) / 4
                  for _ in range(2): RR[1:-1] = (RR[:-2] + 2 * RR[1:-1] + RR[2:]) / 4
                  k1 = suave(zz_, zc - .20, zc - .046); RR = RR * (1 - k1) + np.minimum(RR, c1_) * k1; an_ = 2 * math.pi * np.arange(nz) / nz; Q[..., 0] = np.sin(an_) * RR; Q[..., 1] = .012 - np.cos(an_) * RR
              Q = (np.roll(Q, 1, 1) + 2 * Q + np.roll(Q, -1, 1)) / 4; Q = Q.reshape(-1, 3); Fq = np.array([[i * nz + j, i * nz + (j + 1) % nz, (i + 1) * nz + (j + 1) % nz, (i + 1) * nz + j] for i in range(14) for j in range(nz)]); zp = J["thigh_l.head"].z
              if mandil_:
                  Q0 = Q.reshape(15, nz, 3); j_ = [i % nz for i in range(-11, 12)]; Q = Q0[:, j_].reshape(-1, 3).copy(); hz = .24 if peto else .52; Q[:, 2] = zt + (Q[:, 2] - zt) / (zt - hem) * (zt - hz); nz2 = len(j_); Q[:, 1] -= (.008 + .012 * suave(-Q[:, 2], -zt, -hz)) * (suave(-Q[:, 2], -(zc - .046), -(zc - .16)) if falda else 1); Fq = np.array([[i * nz2 + j, i * nz2 + j + 1, (i + 1) * nz2 + j + 1, (i + 1) * nz2 + j] for i in range(14) for j in range(nz2 - 1)])
              wn = np.zeros((len(Q), len(s.B)), np.float32); k = suave(-Q[:, 2], -(zp + .02), -(zp - .20)) * (.92 if falda else .85); lad = .5 + .5 * np.tanh(Q[:, 0] * (9 if falda else 5)); wn[:, IB["pelvis"]] = (1 - k); kk = suave(-Q[:, 2], -.50, -.25) * .6; wn[:, IB["thigh_l"]] = k * lad * (1 - kk); wn[:, IB["thigh_r"]] = k * (1 - lad) * (1 - kk); wn[:, IB["calf_l"]] = k * lad * kk; wn[:, IB["calf_r"]] = k * (1 - lad) * kk
              col = ("fbf8f0", "d5d8e2", "8d93b0") if mandil_ else pan if falda else saco; s._malla("mandil" if mandil_ else "falda", Q, Fq, wn, material(col, [("ab", (TINTA,) * 3, 0)] if not falda and not mandil_ else []), .0045, attr=dict(ab=np.where(Q[:, 1] < 0, .0016 - np.abs(Q[:, 0]), -1)))
              if mandil_ and not peto: cin = [(math.sin(a_) * 1., -math.cos(a_)) for a_ in np.linspace(0, 2 * math.pi, 40)]; Qc = [np.array(o_) for o_ in [Q0[1, i % nz] + np.array((math.sin(2 * math.pi * i / nz), -math.cos(2 * math.pi * i / nz), 0)) * .004 for i in range(nz + 1)]]; Pq, Fq = tubito(Qc, .008, 8); wn = np.zeros((len(Pq), len(s.B)), np.float32); wn[:, IB["pelvis"]] = 1; s._malla("cinta", Pq, Fq, wn, material(("fbf8f0", "d5d8e2", "8d93b0")), .002)
        # --- zapatos
        for L in "lr":
            m = (np.arange(len(P)) < 13380) & (W[:, IB["foot_" + L]] + W[:, IB["ball_" + L]] > .55) & (P[:, 2] < zf + .012); q = P[m]; b_ = bmesh_casco(q); Pz, Fz = b_; c_ = Pz.mean(0); Pz = c_ + (Pz - c_) * np.array((1.1, 1.05, 1.0)) + np.array((0, -.004, 0)); Pz[:, 2] = np.maximum(Pz[:, 2] - .004, .0); wn = np.zeros((len(Pz), len(s.B)), np.float32); kb = suave(-Pz[:, 1], -J["ball_" + L + ".head"].y - .02, -J["ball_" + L + ".head"].y + .03); wn[:, IB["foot_" + L]] = 1 - kb; wn[:, IB["ball_" + L]] = kb; s._malla("zapato" + L, Pz, Fz, wn, material(("4a3630", "33241f", "1a1210")), .004)
        if chaleco: s._chaleco()
        s.escudo = escudo
        if gorro: s._gorro(gorro, sombrero, ze, H, pelo)
        if sexo == "female" and gorro != "x": s._pega("chongo", *bola((0, s.hd[0][:, 1].max() + .012, ze + .02), (.05, .04, .045), 14), s.hd, material(pelo), .003, rigido=True)
        s.L = {}; s.pose()
    def _malla(s, tipo, P, F, W, mat, g, X=None, attr=None, ns=None, ojo=None):
        me = bpy.data.meshes.new(tipo); me.from_pydata(np.asarray(P, float).tolist(), [], [list(dict.fromkeys(f)) for f in np.asarray(F).tolist()]); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new(tipo, me); bpy.context.scene.collection.objects.link(o); o.parent = s.n
        for k, v in (attr or {}).items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set("value", np.asarray(v, np.float32))
        if ns is not None: me.attributes.new("ns", 'FLOAT_VECTOR', 'POINT')
        me.update(); linea(o, g); W = np.asarray(W, np.float32); u = np.where(W.max(0) > .001)[0]; W = W[:, u]; W = W / np.maximum(W.sum(1, keepdims=True), 1e-6); s.p.append(dict(o=o, t=tipo, r=np.asarray(P, np.float32), F=np.asarray(F), W=W, u=u, X=X, ns=ns, ojo=ojo)); return o
    def _pega(s, tipo, P, F, base, mat, g, rigido=False):
        """Accesorio pegado a la superficie: sigue al punto más cercano (huesos y expresión)."""
        Pb, Fb, Wb, Xb = base; P = np.asarray(P, np.float32)
        if rigido: j = np.full(len(P), np.argmin(((Pb - P.mean(0)) ** 2).sum(1)))
        else: j = np.array([np.argmin(((Pb - q) ** 2).sum(1)) for q in P])
        s._malla(tipo, P, F, Wb[j], mat, g, X=None if Xb is None else Xb[j])
    def _chaleco(s):
        J = s.J; zs = J["upperarm_l.head"].z; m = material(LONA); ci = material(("f3ead2", "d8c8a0", "94805f")); Pt = s.tr[0]; W = s.tr[2]; tor = sum(W[:, IB[b]] for b in ("spine_01", "spine_02", "spine_03", "pelvis")) > .6; fr = {}
        for y in (-1, 1):
            for za, zb in ((zs - .015, zs - .105), (zs - .115, zs - .215), (zs - .225, zs - .365)):
                sel = tor & (np.abs(Pt[:, 0]) < .165) & (Pt[:, 2] < za + .02) & (Pt[:, 2] > zb - .02); ys = (Pt[sel, 1] * y).max() if sel.any() else .12; fr[(y, za)] = ys
                for q in (-1, 1): s._pieza("vest", *caja((q * .083, y * (ys + .033), (za + zb) / 2), (.079, .031, (za - zb) / 2)), "spine_03" if za > zs - .1 else "spine_02", m, .004)
        yf, yb = fr[(-1, zs - .015)] + .03, fr[(1, zs - .015)] + .03
        for q in (-1, 1):
            pts = [(q * .085, -yf, zs - .03)]
            for y in np.linspace(-.085, .10, 7):
                h = s.bvt.ray_cast(V((q * .088, y, 2)), V((0, 0, -1))); pts.append((q * .088, y, (h[0].z if h[0] else zs) + .022))
            pts.append((q * .085, yb, zs - .03)); T = np.linspace(0, len(pts) - 1, 26); C = np.array([[np.interp(t, range(len(pts)), [p[i] for p in pts]) for i in range(3)] for t in T]); C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4; Pq, Fq = tubito(C, .02, 12); Pq[:, 0] = q * .086 + (Pq[:, 0] - q * .086) * 1.5; s._pieza("vest", Pq, Fq, "spine_03", m, .004)
        for za, b in ((zs - .11, "spine_03"), (zs - .22, "spine_02")):
            y1, y2 = max(fr[(-1, zs - .115)], fr[(-1, zs - .015)]) + .066, max(fr[(1, zs - .115)], fr[(1, zs - .015)]) + .066; C = [(.172 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .55, (-y1 if math.cos(a) > 0 else y2) * abs(math.cos(a)) ** .55, za) for a in np.linspace(0, 2 * math.pi, 49)]; s._pieza("cinta", *tubito(C, .0062, 8), b, ci, .0022)
            for q in (-1, 1): s._pieza("cinta", *tubito(curva([(0, -y1 - .004, za), (q * .02, -y1 - .012, za + .016), (q * .038, -y1 - .010, za + .010), (q * .034, -y1 - .009, za - .007), (0, -y1 - .005, za - .001)], 18), .0052, 8), b, ci, .002); s._pieza("cinta", *tubito([(0, -y1 - .004, za), (q * .012, -y1 - .009, za - .035), (q * .022, -y1 - .006, za - .072)], (.0052, .0052, .004), 8), b, ci, .002)
    def _pieza(s, tipo, P, F, hueso, mat, g): W = np.zeros((len(P), len(s.B)), np.float32); W[:, s.B.index(hueso)] = 1; return s._malla(tipo, P, F, W, mat, g)
    def _gorro(s, t, col, ze, H, pelo):
        Pc = s.hd[0]; zh = ze + (.40 if t != "dama" else .46) * H; q = Pc[(Pc[:, 2] > zh - .012)]; cx, cy = 0, (q[:, 1].max() + q[:, 1].min()) / 2; rx, ry = np.abs(q[:, 0]).max() + .005, (q[:, 1].max() - q[:, 1].min()) / 2 + .005; top = Pc[:, 2].max() - zh; c = (cx, cy, zh); f = lambda *a: s._pieza("gorro", *a)
        if t == "chef": f(*torno([(.97, -.004), (1.03, -.004), (1.04, .045), (1.06, .10), (1.12, .13), (1.30, .165), (1.36, .20), (1.22, .235), (.7, .25), (.02, .252)], c, rx, ry), "head", material(("fbf8f0", "d5d8e2", "8d93b0")), .0038); f(*torno([(1.045, .040), (1.055, .043), (1.045, .046)], c, rx, ry), "head", plano("8d93b0"), 0)
        elif t == "gorra":
            m = material(("3a4159", "272c42", "14172a")); tp = max(top, .072); f(*torno([(.97, -.002), (1.02, -.002), (1.03, .028), (1.09, .040), (1.17, .052), (1.225, .064), (1.24, .072), (1.225, .080), (1.15, tp + .016), (.95, tp + .024), (.5, tp + .029), (.02, tp + .030)], c, rx, ry, n=64), "head", m, .0036); P = np.array([[rx * (1.0 + .42 * k * max(0, math.cos(a))) * math.sin(a), cy - ry * (1.0 + .55 * k * max(0, math.cos(a))) * math.cos(a), zh + .004 - .014 * k + dz] for dz in (0, .006) for k in np.linspace(0, 1, 5) for a in np.linspace(-1.25, 1.25, 21)]); n = 21; F = [[b + i * n + j, b + i * n + j + 1, b + (i + 1) * n + j + 1, b + (i + 1) * n + j] for b in (0, 105) for i in range(4) for j in range(n - 1)]; F = [x[::-1] if x[0] < 105 else x for x in F] + [[84 + j, 84 + j + 1, 189 + j + 1, 189 + j] for j in range(n - 1)]; f(P, np.array(F), "head", m, .003)
            if s.escudo:   # escudo de la naviera al frente y trencilla dorada en la visera
                oro = material(("f0c04a", "c08a2c", "7a5218")); y_ = cy - ry * 1.03; f(*bola((0, y_ - .002, zh + .030), (.015, .005, .017), 14), "head", oro, .0009); f(*bola((0, y_ - .007, zh + .030), (.0075, .002, .009), 12), "head", material(("b8323a", "8a2028", "50121a")), 0); f(*torno([(1.032, .003), (1.050, .005), (1.050, .013), (1.034, .015)], c, rx, ry), "head", material(("15151d", "101017", "08080c")), 0)
                if s.escudo == 2: f(*tubito(np.array([[rx * (1 + .42 * .8 * max(0, math.cos(a))) * math.sin(a), cy - ry * (1 + .55 * .8 * max(0, math.cos(a))) * math.cos(a), zh + .002] for a in np.linspace(-1.05, 1.05, 25)]), .0042, 8), "head", oro, .0008)
        elif t == "cofia":   # cofia de enfermera (foto de Violet Jessop, 1916): lienzo blanco sobre la coronilla que termina en pico atrás
            P0, F0, _, _ = s.hd; yb = P0[:, 1].max(); yf = P0[:, 1].min(); v_ = (P0[:, 2] - ze) - (.98 * H - .78 * (P0[:, 1] - yf - .045)); mf = v_[F0].min(1) > 0; Fg, (Pg,), _ = recorta(F0, mf, P0); Ng = alisar(normales(Pg, Fg), Fg, 10); Pg = orilla(Pg + Ng * .021, Fg, 20); at_ = suave(Pg[:, 1], yf + .09, yb); Pg = alisar(Pg, Fg, 3); Pg = Pg + np.stack([-Pg[:, 0] * .25 * at_, .034 * at_, .006 * at_], 1); f(Pg, Fg, "head", material(("fdfbf5", "dfe1ea", "a3a9c4")), .0030)
        elif t == "bombin": m = material(("3f373c", "2a2329", "131014")); f(*torno([(.98, 0), (1.42, .006), (1.46, .014), (1.43, .018), (1.05, .012), (1.05, .05), (1.0, top + .012), (.7, top + .04), (.35, top + .052), (.02, top + .055)], c, rx, ry), "head", m, .0036); f(*torno([(1.06, .013), (1.072, .015), (1.07, .035), (1.06, .037)], c, rx, ry), "head", material(("6a5a4e", "4a3e38", "2a2224")), 0)
        elif t == "dama": m = material(col); f(*torno([(1.0, 0), (1.95, -.004), (2.02, .004), (1.98, .012), (1.1, .012), (1.1, .05), (1.06, top + .02), (.7, top + .04), (.02, top + .046)], (0, cy, zh), rx, ry), "head", m, .0036); f(*torno([(1.11, .013), (1.125, .015), (1.12, .04), (1.1, .042)], c, rx, ry), "head", material(("efe0c0", "c9b48e", "80705e")), 0)
    # ---------- movimiento
    def pose(s, pos=(0, 0, 0), yaw=0, rot=None, cad=(0, 0, 0), tr=(0, 0, 0), cab=(0, 0, 0), mi=None, md=None, ci=(-.45, .75, -.35), cd=(.45, .75, -.35), di=None, dd=None, pi=None, pd=None, ri=(-.12, -1, 0), rd=(.12, -1, 0), pie=(0, 0), ojos=(0, 0), parp=0., cejas=0., boca=0., puno=(.35, .35), expr=None):
        """Ángulos en grados. m* = muñecas, p* = tobillos (espacio de la persona, i = su derecha x<0). d* = (dirección de dedos, dirección del pulgar). puno 0-1 = qué tan cerrada la mano. cejas >0 preocupado, <0 enojado."""
        if CARAC:
            if not hasattr(s, "fase"): Persona.cuantas = getattr(Persona, "cuantas", 0) + 1; s.fase = Persona.cuantas * 2.4
            t_, h_ = RELOJ[0], s.fase; sn = math.sin; tr = (tr[0] + .7 * sn(1.9 * t_ + h_), tr[1] + 1.1 * sn(1.1 * t_ + h_ * 1.7), tr[2] + .9 * sn(.8 * t_ + h_)); cab = (cab[0] + 1.4 * sn(1.6 * t_ + h_ * 1.3), cab[1] + 2.2 * sn(1.05 * t_ + h_), cab[2] + 2.4 * sn(.85 * t_ + h_ * .6)); q_ = int(t_ * 1.4 + h_); ojos = (ojos[0] + .22 * sn(q_ * 12.9898), ojos[1] + .12 * sn(q_ * 78.233))
        s.n.location = pos; s.n.rotation_euler = [math.radians(a) for a in (rot or (0, 0, yaw))]; J = s.J; I4 = Mx.Identity(4); M = {b: None for b in s.B}; R = lambda a, k=1.: Mx.Rotation(math.radians(a[2] * k), 4, 'Z') @ Mx.Rotation(math.radians(a[0] * k), 4, 'X') @ Mx.Rotation(math.radians(a[1] * k), 4, 'Y'); en = lambda M0, p, r: M0 @ Mx.Translation(p) @ r @ Mx.Translation(-p)
        M["pelvis"] = en(Mx.Translation(V(cad)), J["pelvis.head"], R(tr, .3)); M["spine_01"] = en(M["pelvis"], J["spine_01.head"], R(tr, .25)); M["spine_02"] = en(M["spine_01"], J["spine_02.head"], R(tr, .25)); M["spine_03"] = en(M["spine_02"], J["spine_03.head"], R(tr, .2)); M["neck_01"] = en(M["spine_03"], J["neck_01.head"], R(cab, .4)); M["head"] = en(M["neck_01"], J["head.head"], Mx.Translation((0, -.003 * ALZA, s.alza * ALZA)) @ R(cab, .6) @ Mx.Scale(CABEZA, 4)); M["Root"] = I4; s.codo = {}; s.fin = {}
        def marco(d, n): d = d.normalized(); n = (n - d * n.dot(d)).normalized(); return Mx((d, n, d.cross(n))).transposed()
        def ik(Mb, A, K_, C, obj, polo, pr):
            a = Mb @ A; c = V(obj); l1, l2 = (K_ - A).length, (C - K_).length; d = c - a; L = min(max(d.length, abs(l1 - l2) + .03), (l1 + l2) * .9985); d = d.normalized() if d.length > 1e-6 else V((0, 0, -1)); po = V(polo); po = po - d * po.dot(d); po = po.normalized() if po.length > 1e-5 else d.orthogonal().normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); y = max(0, l1 * l1 - x * x) ** .5; k = a + d * x + po * y; c = a + d * L; dr = (C - A).normalized(); n0 = -dr.cross(V(pr)); n1 = -d.cross(po)
            lleva = lambda p0, m0, p1, m1: Mx.Translation(p1) @ (m1 @ m0.transposed()).to_4x4() @ Mx.Translation(-p0); return lleva(A, marco(K_ - A, n0), a, marco(k - a, n1)), lleva(K_, marco(C - K_, n0), k, marco(c - k, n1)), k, c
        for L, q, m, co, de, p, ro, pp, gr in (("r", -1, mi, ci, di, pi, ri, pie[0], puno[0]), ("l", 1, md, cd, dd, pd, rd, pie[1], puno[1])):
            sh, el, wr = J[f"upperarm_{L}.head"], J[f"lowerarm_{L}.head"], J[f"hand_{L}.head"]; T3 = M["spine_03"]
            if m is None: m = T3 @ V((q * .27, -.02, .87)); m = tuple(m)
            v = T3.to_3x3().inverted() @ (V(m) - T3 @ sh); el_ = math.degrees(math.atan2(v.z, math.hypot(v.x, v.y) + .05)); su = max(0, el_ + 25) * .22; ade = max(0, min(18, (-v.y - .25) * 60)); M["clavicle_" + L] = en(T3, J[f"clavicle_{L}.head"], Mx.Rotation(math.radians(-q * min(su, 24)), 4, 'Y') @ Mx.Rotation(math.radians(-q * ade), 4, 'Z'))
            A, B, k, c = ik(M["clavicle_" + L], sh, el, wr, m, co, (q * .1, .9, -.3)); M["upperarm_" + L] = A; M["lowerarm_" + L] = B; s.codo[L] = k; s.fin[L] = (c, (c - V(m)).length)
            d0 = (J[f"middle_01_{L}.head"] - wr).normalized(); t0 = (J[f"thumb_01_{L}.tail"] - J[f"pinky_01_{L}.head"]).normalized()
            if de: Hm = marco(V(de[0]), V(de[1])) @ marco(d0, t0).transposed()
            else: Hm = B.to_3x3()
            M["hand_" + L] = Mx.Translation(c) @ Hm.to_4x4() @ Mx.Translation(-wr); rel = B.to_3x3().inverted() @ Hm; ax = (wr - el).normalized(); qt = rel.to_quaternion(); tw = 2 * math.atan2(V((qt.x, qt.y, qt.z)).dot(ax), qt.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi; s.L[L] = math.degrees(tw); M["tw_" + L] = en(B, el, Mx.Rotation(tw * .55, 4, ax))
            pal = d0.cross(t0) * (1 if L == "l" else -1)   # normal de la mano
            for f in ("index", "middle", "ring", "pinky"):
                pa = M["hand_" + L]
                for i, an in ((1, 62), (2, 88), (3, 55)): b = f"{f}_0{i}_{L}"; h, t = J[b + ".head"], J[b + ".tail"]; e = (t - h).normalized(); ax = t0.copy(); ax = (ax - e * ax.dot(e)).normalized(); pa = en(pa, h, Mx.Rotation(math.radians(-q * an * gr * (1. if f != "index" else .95) * s._sg(L)), 4, ax)); M[b] = pa
            pa = M["hand_" + L]
            for i, an in ((1, 26), (2, 30), (3, 40)): b = f"thumb_0{i}_{L}"; h, t = J[b + ".head"], J[b + ".tail"]; e = (t - h).normalized(); ax = d0 - e * d0.dot(e); ax = ax.normalized(); pa = en(pa, h, Mx.Rotation(math.radians(-q * an * gr * s._sg(L) * -1), 4, ax)); M[b] = pa
            hip, kn, an_ = J[f"thigh_{L}.head"], J[f"calf_{L}.head"], J[f"foot_{L}.head"]; p = p or tuple(an_ + V((0, 0, 0))); A, B, k, c = ik(M["pelvis"], hip, kn, an_, p, ro, (q * .12, -1, 0)); M["thigh_" + L] = A; M["calf_" + L] = B; giro_ = Mx.Rotation(math.radians(pp), 4, 'X'); M["foot_" + L] = Mx.Translation(c) @ giro_ @ Mx.Translation(-an_); M["ball_" + L] = en(M["foot_" + L], J[f"ball_{L}.head"], Mx.Rotation(math.radians(max(0, -pp) * -.8), 4, 'X')); s.fin["p" + L] = (c, (c - V(p)).length)
        s.M = M; T = np.stack([np.array(M[b] if M[b] is not None else I4)[:3] for b in s.B]).astype(np.float32); e = dict(expr or {}); c = cejas * (1 + .55 * CARAC); c = max(-1.7, min(1.7, c)); boca = min(1.7, boca * (1 + .45 * CARAC)); sus = max(0, min(1, c - .45)) * CARAC; eno = max(0, min(1, -c - .2)) * CARAC
        for k, x in (("eyebrows-left-extern-up", sus * .7), ("eyebrows-right-extern-up", sus * .7), ("mouth-retraction", sus * .35), ("eye-left-slit", eno * .35), ("eye-right-slit", eno * .35), ("nose-left-elevation", eno * .5), ("nose-right-elevation", eno * .5)): e[k] = e.get(k, 0) + x
        caps = [(np.array((M[b + L] @ J[b + L + '.head'])), np.array((M[b + L] @ J[b + L + '.tail'])), r0, r1) for L in 'lr' for b, r0, r1 in (('thigh_', .112 if s.larga else .100, .076), ('calf_', .073, .062))]
        for k, x in (("eye-left-closure", parp * s.cierre), ("eye-right-closure", parp * s.cierre), ("mouth-open", boca * .55), ("eye-left-opened-up", max(0, min(1.2, c)) * .8 * (1 - parp)), ("eye-right-opened-up", max(0, min(1.2, c)) * .8 * (1 - parp)), ("eyebrows-left-inner-up", max(0, c)), ("eyebrows-right-inner-up", max(0, c)), ("eyebrows-left-up", max(0, c) * .35), ("eyebrows-right-up", max(0, c) * .35), ("eyebrows-left-down", max(0, -c)), ("eyebrows-right-down", max(0, -c)), ("mouth-depression", max(0, c) * .35)): e[k] = e.get(k, 0) + x
        for k in ("eye-left-opened-up", "eye-right-opened-up"): e[k] = e.get(k, 0) + .45 * (1 - parp)
        ex = np.zeros(len(EXP), np.float32)
        for k, x in e.items(): ex[s.nx[k]] = x
        Rn = np.array(s.n.rotation_euler.to_matrix(), np.float32)
        for q in s.p:
            r = q["r"]
            if q["X"] is not None: r = r + (q["X"].reshape(len(r), len(EXP), 3) * ex[None, :, None]).sum(1)
            ro_ = None
            if q["ojo"]: c0, rr = q["ojo"]; ro_ = np.array((Mx.Rotation(math.radians(ojos[0] * 20), 3, 'Z') @ Mx.Rotation(math.radians(-ojos[1] * 16), 3, 'X')), np.float32); r = (r - c0) @ ro_.T + c0
            Tb = np.tensordot(q["W"], T[q["u"]], (1, 0)); o = np.einsum("nij,nj->ni", Tb[:, :, :3], r) + Tb[:, :, 3]; 
            if q["t"] in ("falda", "mandil"):   # la tela nunca se mete en las piernas
                o0_ = o; ex_ = (.020 if s.larga else .006) if q["t"] == "falda" else .048
                for _ in range(2):
                    for a, b, r0, r1 in caps:
                        e_ = b - a; u_ = np.clip((o - a) @ e_ / (e_ @ e_), 0, 1); c_ = a + u_[:, None] * e_; d_ = o - c_; l_ = np.linalg.norm(d_, axis=1); R_ = r0 + (r1 - r0) * u_ + ex_; m_ = l_ < R_; d_[:, 1] = np.where(m_ & (q["r"][:, 1] < .012), -np.abs(d_[:, 1]) - .01, d_[:, 1]); l_ = np.maximum(np.linalg.norm(d_, axis=1), 1e-5); o = np.where(m_[:, None], c_ + d_ / l_[:, None] * R_[:, None], o)
                o = alisar(o, q["F"], 2, .5); kz_ = suave(-q["r"][:, 2], -(s.zc - .046), -(s.zc - .17))[:, None] if s.larga else 1.; o = o * kz_ + o0_ * (1 - kz_)   # arriba manda el cinturón
            if q["t"] == "piel" and s.pes is not None: q["o"].data.attributes["pes"].data.foreach_set("value", (s.pes + (.0007 if s.sexo == 'female' else 0) - .00105 * min(1, max(0, parp))).astype(np.float32))
            q["v"] = o; me = q["o"].data; me.vertices.foreach_set("co", o.astype(np.float32).ravel())
            if q["ns"] is not None: n_ = q["ns"] if ro_ is None else q["ns"] @ ro_.T; n_ = np.einsum("nij,nj->ni", Tb[:, :, :3], n_) @ Rn.T; me.attributes["ns"].data.foreach_set("vector", n_.astype(np.float32).ravel())
            me.update()
    def _sg(s, L): return 1
    def _arrugas(s, P, F, W):
        J = s.J; N = normales(P, F); d = np.zeros(len(P))
        for L in "lr":
            a, b, c = (np.array(J[f"{k}_{L}.head"]) for k in ("upperarm", "lowerarm", "hand")); e1, e2 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b); w = sum(W[:, s.B.index(x)] for x in s.B if x.endswith("_" + L) and x.startswith(("upperarm", "lowerarm", "tw_"))); u = np.where((P - b) @ e2 > 0, (P - b) @ e2, (P - b) @ e1); g = np.cross(e2, (0, 0, 1)); lat = (P - b) @ (g / np.linalg.norm(g)); on = ruido(P, 14, 1) * .9
            d += w * np.exp(-(u / .075) ** 2) * .0095 * (1 - 2 * np.abs(np.sin(u * 62 + lat * 26 + on * 2.0)) ** .7) * (.55 + .45 * on); d += w * np.exp(-((u + .20) / .07) ** 2) * .0085 * (1 - 2 * np.abs(np.sin(u * 48 - lat * 40 + on * 2)) ** .7) * (.55 + .45 * on); d += w * np.exp(-((u - .17) / .06) ** 2) * .0062 * (1 - 2 * np.abs(np.sin(u * 80 + on * 2.2)) ** .7) * (.55 + .45 * on)
        t = sum(W[:, IB[x]] for x in ("spine_01", "spine_02", "spine_03", "pelvis")); z1 = J["spine_01.head"].z; zh = J["upperarm_l.head"].z; q = np.abs(P[:, 0]); on = ruido(P * (1, 1, .45), 16, 2) + .5 * ruido(P, 34, 3); d += t * np.exp(-((P[:, 2] - z1) / .10) ** 2) * .0062 * on; d += t * np.exp(-(((q - .13) / .06) ** 2 + ((P[:, 2] - zh + .11) / .08) ** 2)) * .0080 * (1 - 2 * np.abs(np.sin((q * .8 + P[:, 2]) * 60 + on)) ** .7); d += t * .0020 * on
        return P + alisar(N, F, 3) * d[:, None] * (1 if s.fino else .45)
    def _lisa(s, P, F, W):
        """Tela lisa: borra costillas, pecho y ombligo que se marcan del cuerpo y deja la camisa con caída."""
        t = sum(W[:, IB[x]] for x in ("spine_01", "spine_02", "spine_03", "pelvis")); b = bordes(F); fj = np.zeros(len(P), bool); fj[b.ravel()] = True; Q = alisar(P, F, 60, .5, fj); k = np.clip(t * 1.3 - .2, 0, 1)[:, None]; N = normales(Q, F); h = ((P - Q) * N).sum(1); h = alisar(np.repeat(h[:, None], 3, 1), F, 40)[:, 0]; Q = Q + N * (np.maximum(h, 0) + .005)[:, None]; k[fj] = 0; return P * (1 - k) + Q * k
    def _pestana(s, P, F):
        """Línea negra en la orilla del párpado de arriba (sólo la orilla, para que el ojo cerrado no salga negro)."""
        d = np.full(len(P), -.01); b = BVHTree.FromPolygons(P.tolist(), F.tolist())
        for L in "lr":
            c, r = s.ojo[L]; X = np.linspace(-1.15, 1.15, 31) * r; Zm = []
            for x in X:
                q = r * r - x * x; zs_ = np.linspace(-.35 * r, 1.0 * r, 70); m = np.nan
                for z in zs_:
                    h = b.ray_cast(V((c[0] + x, -1, c[2] + z)), V((0, 1, 0)))[0]; yo_ = c[1] - max(0, q - z * z) ** .5
                    if m != m and (h is None or h.y > yo_): m = -9
                    elif m == -9 and h is not None and h.y <= yo_: m = z; break
                Zm.append(m if m == m and m > -9 else np.nan)
            Zm = np.array(Zm); ok = Zm == Zm
            if ok.sum() < 3: continue
            zm = np.interp(P[:, 0] - c[0], X[ok], Zm[ok]); g = .0013 * (1 + .35 * np.clip((P[:, 0] - c[0]) * np.sign(c[0]) / r, -1, 1)); q = P - c; n = np.linalg.norm(q, axis=1) / r; x0, x1 = X[ok][0] - .001, X[ok][-1] + .003
            if c[0] < 0: x0, x1 = X[ok][0] - .003, X[ok][-1] + .001
            v = np.minimum.reduce([g - (q[:, 2] - zm), q[:, 2] - zm + .0012, q[:, 0] - x0, x1 - q[:, 0], (1.22 - n) * .02]); d = np.where(q[:, 1] < 0, np.maximum(d, v), d)
        return d
    def _dentro(s, P, F, zb, hw, yo):
        """Marca el interior de la boca (lo que tapan los labios visto de frente) para pintarlo oscuro."""
        b = BVHTree.FromPolygons(P.tolist(), F.tolist()); d = np.full(len(P), -.01)
        for i in np.flatnonzero((np.abs(P[:, 0]) < hw * 1.6) & (np.abs(P[:, 2] - zb) < .032) & (P[:, 1] < yo + .11)):
            h = b.ray_cast(V((P[i, 0], P[i, 1] - .0022, P[i, 2])), V((0, -1, 0)), .16)
            if h[0]: d[i] = .01
        fy = P[(np.abs(P[:, 0]) < hw * .5) & (np.abs(P[:, 2] - zb) < .01), 1].min(); e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)])   # rellena los huecos del borde interior del labio
        for _ in range(3): v = np.zeros(len(P)); np.maximum.at(v, e[:, 0], d[e[:, 1]]); np.maximum.at(v, e[:, 1], d[e[:, 0]]); d = np.where((v > 0) & (P[:, 1] > fy + .0055 + .35 * np.abs(P[:, 0]) ** 1.2) & (np.abs(P[:, 2] - zb) < .008) & (np.abs(P[:, 0]) < hw * 1.05), .01, d)
        return d
    def _rubor(s, P, ze, xe, yo):
        g = lambda x, z, a, b: np.exp(-(((np.abs(P[:, 0]) - x) / a) ** 2 + ((P[:, 2] - z) / b) ** 2)); f = P[:, 1] < yo + .06; return np.where(f, np.clip(.30 * g(xe + .012, ze - .038, .020, .016) + .30 * g(0, ze - .040, .014, .012), 0, .35), .0) + .45 * np.exp(-((np.abs(P[:, 0]) - P[:, 0].max()) / .010) ** 2) * (np.abs(P[:, 2] - ze) < .05)
    def _barbas(s, ba, zb, yo, pelo):
        """Barba de mechones cortos peinados hacia abajo, sobre la zona marcada."""
        P, F, W, X = s.hd; r = np.random.default_rng(11); m = ba[F].min(1) > .0024; A = np.linalg.norm(np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]]), axis=1) * m; I = r.choice(len(F), 420, p=A / A.sum()); V_, Fa, Va, Nv, J_, k0 = [], [], [], [], [], 0
        for q in I[np.argsort(P[F[I]].mean(1)[:, 2])]:
            u = r.dirichlet(np.ones(4)); p = (P[F[q]] * u[:, None]).sum(0); w = r.uniform(.0035, .0060); L = r.uniform(.012, .020); g = np.array([-p[0] * 3, -.10, -1.]) + r.normal(0, .16, 3); C, D_n = [], []
            for j in range(6):
                h, nn, _, _ = s.bvc.find_nearest(V(p)); nn = np.array(nn); t = j / 5; C.append(np.array(h) + nn * (.0008 + .0030 * math.sin(math.pi * min(1, t * .8 + .15)))); D_n.append(nn); d = g - nn * (g @ nn); d /= np.linalg.norm(d) + 1e-9; p = np.array(h) + d * L / 5
            C = np.array(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); B = np.cross(T, D_n); B /= np.linalg.norm(B, axis=1, keepdims=True); pw = w * np.array([.6, .95, 1, .8, .5, .04]); ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]; jn = np.argmin(((P - C[0]) ** 2).sum(1))
            V_ += [C[j] + B[j] * x * pw[j] + D_n[j] * y * pw[j] * .22 for j in range(6) for x, y in ring]; Nv += [(lambda v: v / np.linalg.norm(v))(D_n[j] + B[j] * x * .45) for j in range(6) for x, y in ring]; J_ += [int(np.argmin(((P - C[j]) ** 2).sum(1))) for j in range(6) for _ in ring]; Fa += [[k0 + j * 6 + i, k0 + j * 6 + (i + 1) % 6, k0 + (j + 1) * 6 + (i + 1) % 6, k0 + (j + 1) * 6 + i] for j in range(5) for i in range(6)]; Va += [r.uniform(0, 1)] * 36; k0 += 36
        s._malla("mechon", np.array(V_, np.float32), np.array(Fa), W[J_], material(pelo, (), True, ao=0., var="va"), .0006, X=X[J_], attr=dict(va=Va), ns=np.array(Nv, np.float32))
    def _mechones(s, sp, ze, H, yo, pelo, sexo, gorro):
        """Pelo de verdad: cientos de mechones que salen de la raíz y siguen el peinado sobre el cráneo."""
        P, F, W, X = s.hd; r = np.random.default_rng(7); Nn = normales(P, F); c = P[F].mean(1); m = sp[F].min(1) > .003; A = np.linalg.norm(np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]]), axis=1) * m; hom = sexo == "male"; n = 900 if hom else 700; I = r.choice(len(F), n, p=A / A.sum()); raya = .034 if hom else 0.; V_, Fa, Va, k0, Nv = [], [], [], 0, []; orden = np.argsort(c[I][:, 2])
        for q in I[orden]:
            u = r.dirichlet(np.ones(4)); p = (P[F[q]] * u[:, None]).sum(0); alto = (p[2] - ze) / H; lado = 1 if p[0] > raya else -1; fr_ = p[1] < yo + .05; L = (.036 + .050 * max(0, min(1, (alto - .15) / .5))) * r.uniform(.8, 1.2) if hom else .085 * r.uniform(.8, 1.2); w = r.uniform(.0040, .0070) * (.6 if alto < .3 else 1) * (1.7 if ESTILO == 3 else 1); C, D_n = [], []; g = np.array([lado * ((1.0 if lado < 0 or not hom else .45) if alto > .3 else .12), (.95 if lado < 0 or not hom else 1.3) if alto > .3 else .75, -.25 if alto > .5 else -1.0]) + r.normal(0, .16, 3)
            if hom and fr_ and alto > .4: g = np.array([lado * (1.1 if lado < 0 else .7), .55 if lado < 0 else 1.0, .35]) + r.normal(0, .14, 3)
            for j in range(7):
                h, nn, _, _ = s.bvc.find_nearest(V(p)); nn = np.array(nn); t = j / 6; al = .0015 + (.0075 if hom else .010) * math.sin(math.pi * min(1, t * .85 + .12)) * (1 if alto > .25 else .45) * (.6 if ESTILO == 3 else 1); C.append(np.array(h) + nn * al); D_n.append(nn); d = g - nn * (g @ nn); d /= np.linalg.norm(d) + 1e-9; p = np.array(h) + d * L / 6; g = g + np.array([0, .02, -.16 * t])
            C = np.array(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); B = np.cross(T, D_n); B /= np.linalg.norm(B, axis=1, keepdims=True); pw = w * np.array([.6, .9, 1, .92, .72, .42, .03]); th = pw * (.20 if ESTILO == 3 else .36); ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
            V_ += [C[j] + B[j] * x * pw[j] + np.array(D_n[j]) * y * th[j] for j in range(7) for x, y in ring]; Nv += [(lambda v: v / np.linalg.norm(v))(np.array(D_n[j]) * .85 + (C[j] - s.cc_) / np.linalg.norm(C[j] - s.cc_) * .5 + B[j] * x * .38 + np.array(D_n[j]) * y * .1) for j in range(7) for x, y in ring]; Fa += [[k0 + j * 6 + i, k0 + j * 6 + (i + 1) % 6, k0 + (j + 1) * 6 + (i + 1) % 6, k0 + (j + 1) * 6 + i] for j in range(6) for i in range(6)]; Va += [r.uniform(0, 1)] * 42; k0 += 42
        V_ = np.array(V_, np.float32); wn = np.zeros((len(V_), len(s.B)), np.float32); wn[:, IB["head"]] = 1; s._malla("mechon", V_, np.array(Fa), wn, material(pelo, (), ESTILO == 3, brillo=.22 - .12 * CARAC, rug=.30, ao=0. if ESTILO == 3 else .75, var="va"), .0007, attr=dict(va=Va), ns=np.array(Nv, np.float32) if ESTILO == 3 else None)
    def mano(s, L):
        """Centro del puño (espacio de la persona) como matriz: X hacia los dedos, Y hacia el pulgar."""
        L = {"i": "r", "d": "l"}.get(L, L); J = s.J; wr = J[f"hand_{L}.head"]; d = (J[f"middle_01_{L}.head"] - wr).normalized(); t = (J[f"thumb_01_{L}.tail"] - J[f"pinky_01_{L}.head"]); t = (t - d * t.dot(d)).normalized(); q = 1 if L == "l" else -1; pal = d.cross(t) * q; c = J[f"middle_01_{L}.head"] - pal * (-.022) * 1
        return s.M["hand_" + L] @ Mx.Translation(c) @ Mx((d, t, d.cross(t))).transposed().to_4x4()
    def solido(s, tipos=None):
        """Malla actual en el mundo (para el revisor de choques)."""
        bpy.context.view_layer.update(); Mw = np.array(s.n.matrix_world); P, F, k = [], [], 0
        for q in s.p:
            if q["o"].get("no") or (tipos and q["t"] not in tipos): continue
            P.append(q["v"] @ Mw[:3, :3].T + Mw[:3, 3]); F.append(q["F"] + k); k += len(q["v"])
        return np.concatenate(P), np.concatenate(F)
def bmesh_casco(q):
    """Zapato: envolvente convexa del pie, remallada y alisada."""
    import bmesh; me = bpy.data.meshes.new("t"); b = bmesh.new(); [b.verts.new(v) for v in q.tolist()]; r = bmesh.ops.convex_hull(b, input=b.verts[:]); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(me); b.free(); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("r", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .007; m = o.modifiers.new("s", 'SMOOTH'); m.iterations = 5; m.factor = .5; bpy.context.view_layer.update(); e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = np.array([v.co for v in e.vertices], np.float32); F = np.array([list(p.vertices) if len(p.vertices) == 4 else list(p.vertices)[:3] + [p.vertices[0]] for p in e.polygons]); bpy.data.objects.remove(o); return P, F
