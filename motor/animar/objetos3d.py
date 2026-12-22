# Objetos hechos en 3D Builds (o cualquier CAD), exportados a STL y empacados en objetos/<nombre>.npz (v_pieza, f_pieza en mm) con sus articulaciones en <nombre>.json
#   empacar:  python objetos3d.py carpeta_stl nombre        usar:  T = Telegrafo(nodo); T.mueve(-120)
import sys, os, json, math, glob, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
def empaca(carpeta, nombre):
    D = {}
    for p in sorted(glob.glob(carpeta + "/*.stl")):
        b = open(p, "rb").read(); n = int.from_bytes(b[80:84], "little"); v = np.frombuffer(b[84:84 + 50 * n], dtype=[("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])["v"].reshape(-1, 3); q, i = np.unique(np.round(v, 3), axis=0, return_inverse=True); f = i.reshape(-1, 3).astype(np.int32); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; k = os.path.basename(p)[:-4]; D["v_" + k], D["f_" + k] = q.astype(np.float32), f
    os.makedirs(AQUI + "/objetos", exist_ok=True); np.savez_compressed(f"{AQUI}/objetos/{nombre}.npz", **D)
if __name__ == "__main__": empaca(*sys.argv[1:3]); sys.exit()
import bpy, bmesh
from mathutils import Vector as V, Matrix as Mx
from humano import tono, linea, material2, hx, lin, suave2, _op, _vec, CONTRA
def metal(base="c8923a", oscuro="3a2010", claro="fff0b8", contra=True):
    """Metal pulido sin trazado de rayos: lo que refleja sale de la dirección del reflejo (cielo claro arriba, franja oscura en el horizonte, piso cálido abajo)."""
    m = bpy.data.materials.new("metal" + base); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; tc = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Reflection"], s.inputs[0])
    f = N("ShaderNodeMath"); f.operation = 'MULTIPLY_ADD'; f.inputs[1].default_value = .42; f.inputs[2].default_value = .5; mix = N("ShaderNodeMath"); mix.operation = 'MULTIPLY_ADD'; mix.inputs[1].default_value = -.55; t.links.new(s.outputs[0], mix.inputs[0]); t.links.new(s.outputs[2], mix.inputs[2]); t.links.new(mix.outputs[0], f.inputs[0])
    q = N("ShaderNodeValToRGB"); q.color_ramp.interpolation = 'EASE'; e = q.color_ramp.elements; B, O, C = (np.array(hx(c)) for c in (base, oscuro, claro)); st = [(0, B * .55), (.22, B * .9), (.36, O), (.46, B * .55), (.60, B), (.74, C), (.80, B * 1.08), (1, B * .8)]; e[0].position, e[1].position = 0, 1; e[0].color = (*lin(st[0][1]), 1); e[1].color = (*lin(st[-1][1]), 1)
    for x, c in st[1:-1]: n = e.new(x); n.color = (*lin(np.clip(c, 0, 1)), 1)
    t.links.new(f.outputs[0], q.inputs[0]); c = q.outputs[0]
    d = N("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1); r = N("ShaderNodeShaderToRGB"); t.links.new(d.outputs[0], r.inputs[0]); k = _op(t, 'ADD', _op(t, 'MULTIPLY', suave2(t, r.outputs[0], .02, .55), .58), .42); w = _vec(t, 'SCALE', c); t.links.new(k, w.inputs[3]); c = w.outputs[0]   # sombras del sol
    a = N("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = .05; a.samples = 8; k = _op(t, 'ADD', _op(t, 'MULTIPLY', suave2(t, a.outputs["AO"], .15, .95), .6), .4); w = _vec(t, 'SCALE', c); t.links.new(k, w.inputs[3]); c = w.outputs[0]
    e = N("ShaderNodeEmission"); o = N("ShaderNodeOutputMaterial"); t.links.new(c, e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m
def objeto(nombre, mats, padre, quita=(), g=.0012, ang=35):
    """Carga el objeto y devuelve {pieza: objeto}. mats(pieza) -> material."""
    D = np.load(f"{AQUI}/objetos/{nombre}.npz"); R = {}
    for k in D.files:
        if k[0] == "f" or k[2:].startswith(tuple(quita)): continue
        k = k[2:]; me = bpy.data.meshes.new(k); me.from_pydata((D["v_" + k] / 1000.).tolist(), [], D["f_" + k].tolist()); me.materials.append(mats(k)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(ang)); o = bpy.data.objects.new(k, me); bpy.context.scene.collection.objects.link(o); o.parent = padre; linea(o, 0 if k.startswith(("letters", "plate", "dial")) else g); R[k] = o
    return R
ORDEN = dict(toda_avante=-120, media_avante=-96, lenta_avante=-72, muy_lenta_avante=-48, listos=-24, alto=0, listos_atras=24, muy_lenta_atras=48, lenta_atras=72, media_atras=96, toda_atras=120)
class Telegrafo:
    """Telégrafo de órdenes de puente tipo J. W. Ray & Co. (1912), 1.13 m. Origen en el piso; la cara 'babor' mira hacia -Y."""
    def __init__(s, padre, abierto=False):
        L = metal(); mad, bl, ne, ro = tono("8a4a28", "6a3520", "35191a"), tono("f6f0e0", "d8d2cc", "8d8ca4"), tono("201a1c", "181316", "0c090c"), tono("d8322c", "a82228", "5c1420"); s.p = objeto("telegrafo", lambda k: mad if k.startswith("grip") else bl if k.startswith("dial") else ne if k.startswith(("letters", "nameplate")) else ro if k.startswith("reply") else L, padre, ("glass",) if abierto else ("glass", "chain", "pinion", "bridge")); s.J = json.load(open(AQUI + "/objetos/telegrafo.json"))["joints"]; s.a = {}
    def _gira(s, j, a):
        q = s.J[j]; o = V(q["origin"]) / 1000.; M = Mx.Translation(o) @ Mx.Rotation(math.radians(a), 4, V(q["axis"])) @ Mx.Translation(-o); s.a[j] = a
        for k in q["parts"]:
            if k in s.p: s.p[k].matrix_local = M
    def mueve(s, a, lado="babor", respuesta=None):
        """a = grados de la manija (ver ORDEN). El piñón, el martillo y la aguja de respuesta la siguen."""
        s._gira("manija_" + lado, a); s._gira("pinon_" + lado, -3 * a); s._gira("respuesta_" + lado, a if respuesta is None else respuesta); f = ((a + 12) % 24) / 24; s._gira("martillo", 0 if abs(a / 24 - round(a / 24)) < .02 else (15.5 * f / .8 if f < .8 else 15.5 - 32.1 * (f - .8) / .2))
    def puno(s, a, lado="babor"): r = math.radians(a); k = 1 if lado == "babor" else -1; return V((math.sin(r) * .206 * k, -.147 * k, .880 + math.cos(r) * .206))   # centro del mango de madera
