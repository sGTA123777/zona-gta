# Video de Professor Bolts (formato "historia de ingeniero"): por qué GIRAR hundió al Titanic y chocar de frente lo habría salvado.
# Uso: A=0 B=100 OUT=frames W=720 H=1280 python escena_titanic.py   (lee out/tiempos.json; 10 planos = 10 líneas de guion8)
# Todo procedural: mar de noche, Titanic genérico, iceberg, oficial monigote en el puente, corte transversal con 16 compartimentos.
import os, sys, json, math, random
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import bpy, bmesh
from mathutils import Vector

T = json.load(open("out/tiempos.json")); INI = T["inicios"]; TOTAL = T["total"]; N = len(INI)
A = int(os.environ.get("A", 0)); B = int(os.environ.get("B", 10)); OUTF = os.environ.get("OUT", "frames"); FPS = 24
W = int(os.environ.get("W", 720)); H = int(os.environ.get("H", 1280))
os.makedirs(OUTF, exist_ok=True)
DUR = [(INI[i + 1] if i + 1 < N else TOTAL) - INI[i] for i in range(N)]
def cl(x): return max(0.0, min(1.0, x))
def e_out(x): x = cl(x); return 1 - (1 - x) ** 3
def e_in(x): x = cl(x); return x * x * x
def e_io(x): x = cl(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def plano(t):
    i = 0
    while i + 1 < N and t >= INI[i + 1]: i += 1
    return i, t - INI[i]

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = int(os.environ.get("TAA", 16))
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.fps = FPS
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
world = bpy.data.worlds.new("noche"); sc.world = world; world.use_nodes = True
BG = world.node_tree.nodes["Background"]; BG.inputs[0].default_value = (0.012, 0.025, 0.07, 1); BG.inputs[1].default_value = 1.0

def mat(n, col, met=0.0, rou=0.5, emi=None, fuerza=0.0, alpha=1.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rou
    if emi: b.inputs["Emission Color"].default_value = (*emi, 1); b.inputs["Emission Strength"].default_value = fuerza
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m
def ob(): return bpy.context.object
def mirar(o, obj): o.rotation_euler = (Vector(obj) - o.location).to_track_quat('-Z', 'Y').to_euler()
LINEA = bpy.data.materials.new("linea"); LINEA.use_nodes = True; LINEA.use_backface_culling = True
_t = LINEA.node_tree; _e = _t.nodes.new("ShaderNodeEmission"); _e.inputs[0].default_value = (0.01, 0.01, 0.02, 1)
_t.links.new(_e.outputs[0], _t.nodes["Material Output"].inputs[0])
def contorno(o, t=0.03):
    if o.type != 'MESH' or not o.data.materials: return
    o.data.materials.append(LINEA); md = o.modifiers.new("c", "SOLIDIFY"); md.thickness = t; md.use_flip_normals = True
    md.material_offset = len(o.data.materials) - 1; md.offset = 1; md.use_rim = False
def caja(n, loc, esc, m, padre=None, linea=0.03):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = ob(); o.name = n; o.scale = esc; o.data.materials.append(m)
    if padre: o.parent = padre
    if linea: contorno(o, linea)
    return o
def cil(n, loc, r, d, m, padre=None, rot=(0, 0, 0), v=32, linea=0.03):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot); o = ob(); o.name = n; o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    if padre: o.parent = padre
    if linea: contorno(o, linea)
    return o
def vacio(n, loc=(0, 0, 0)):
    bpy.ops.object.empty_add(location=loc); o = ob(); o.name = n; return o
def texto(s, loc, tam, m, padre=None):
    bpy.ops.object.text_add(location=loc); o = ob(); o.data.body = s; o.data.size = tam; o.data.extrude = 0.05; o.data.align_x = 'CENTER'
    o.rotation_euler = (math.pi / 2, 0, 0); o.data.materials.append(m)
    if padre: o.parent = padre
    return o

NEGRO = mat("negro", (0.02, 0.02, 0.025), 0.2, 0.4); BLANCO = mat("blanco", (0.92, 0.92, 0.88), 0, 0.4)
ROJO = mat("rojo", (0.55, 0.05, 0.03), 0, 0.5); BUFF = mat("chimenea", (0.85, 0.55, 0.18), 0, 0.4)
VENT = mat("ventanas", (1, 0.85, 0.5), 0, 0.4, (1, 0.8, 0.45), 6.0)
HIELO = mat("hielo", (0.75, 0.88, 1.0), 0, 0.25, (0.5, 0.7, 1.0), 0.25)
MAR = mat("mar", (0.01, 0.03, 0.08), 0, 0.4)
AGUA = mat("agua", (0.02, 0.25, 0.9), 0, 0.2, (0.05, 0.35, 1.0), 2.5)
GRIS = mat("gris", (0.35, 0.37, 0.4), 0.3, 0.5); MADERA = mat("madera", (0.45, 0.25, 0.1), 0, 0.6)
AMAR = mat("amarillo", (1, 0.85, 0.1), 0, 0.4, (1, 0.8, 0.1), 3.0); VERDE = mat("verde", (0.1, 0.9, 0.3), 0, 0.4, (0.1, 1, 0.3), 3.0)
ALERTA = mat("alerta", (1, 0.15, 0.1), 0, 0.4, (1, 0.1, 0.05), 4.0)
PIEL = mat("piel", (0.98, 0.96, 0.92), 0, 0.45)

# ---------- cámara y luces ----------
bpy.ops.object.camera_add(); cam = ob(); sc.camera = cam; cam.data.clip_end = 400
bpy.ops.object.light_add(type='SUN', location=(0, 0, 20)); luna = ob(); luna.data.energy = 1.6; luna.data.color = (0.7, 0.8, 1.0); luna.rotation_euler = (math.radians(50), 0, math.radians(-30))
bpy.ops.object.light_add(type='AREA'); key = ob(); key.data.size = 6; key.data.energy = 900; key.parent = cam; key.location = (2.5, 2, 0.5)

# ---------- mar y estrellas (escena exterior, alrededor del origen) ----------
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); mar = ob(); mar.data.materials.append(MAR)
bpy.ops.object.modifier_add(type='SUBSURF'); mar.modifiers[-1].levels = 0; mar.modifiers[-1].render_levels = 0
random.seed(4); ESTRELLAS = []
EST = mat("estrella", (1, 1, 1), 0, 0.5, (1, 1, 1), 12)
for k in range(120):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(120, 180)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.15, 0.4), location=(math.cos(a) * r, math.sin(a) * r, random.uniform(8, 90))); s = ob(); s.data.materials.append(EST); ESTRELLAS.append(s)

# ---------- Titanic genérico (eslora 16 en X, proa hacia +X) ----------
def casco_mesh(n, largo=16.0, ancho=1.0, abajo=-1.0, arriba=0.8, punta=2.2):
    me = bpy.data.meshes.new(n); bm = bmesh.new()
    perfil = [(-largo / 2, -ancho), (largo / 2 - punta, -ancho), (largo / 2, 0), (largo / 2 - punta, ancho), (-largo / 2, ancho)]
    bajos = [bm.verts.new((x, y, abajo)) for x, y in perfil]; altos = [bm.verts.new((x, y, arriba)) for x, y in perfil]
    bm.faces.new(list(reversed(bajos))); bm.faces.new(altos)
    for k in range(len(perfil)):
        j = (k + 1) % len(perfil); bm.faces.new((bajos[k], bajos[j], altos[j], altos[k]))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
barco = vacio("barco")
casco = casco_mesh("casco"); casco.data.materials.append(NEGRO); casco.parent = barco; contorno(casco, 0.05)
proa = casco_mesh("proa", largo=4.4, punta=2.2); proa.data.materials.append(NEGRO); proa.location.x = 5.8; proa.parent = barco   # punta aparte para "arrugarse"
proa.hide_render = True
caja("cubierta", (-0.5, 0, 1.15), (5.6, 0.9, 0.35), BLANCO, barco)
caja("puente", (3.9, 0, 1.75), (0.9, 0.85, 0.3), BLANCO, barco)
for k in range(9): caja(f"vent{k}", (-5.5 + k * 1.3, -0.92, 1.15), (0.35, 0.02, 0.06), VENT, barco, linea=0)
for k, x in enumerate((-4.2, -1.8, 0.6, 3.0)):
    c = cil(f"chim{k}", (x, 0, 2.5), 0.42, 2.4, BUFF, barco); c.scale.x = 1.25
    cil(f"tapa{k}", (x, 0, 3.65), 0.43, 0.3, NEGRO, barco, linea=0).scale.x = 1.25
cil("mastil", (6.2, 0, 3.0), 0.05, 4.0, GRIS, barco, linea=0)

# ---------- iceberg (en +X delante del barco) ----------
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.0, location=(0, 0, 0)); ice = ob(); ice.name = "iceberg"
tx = bpy.data.textures.new("ruido", 'VORONOI'); tx.noise_scale = 0.6
d = ice.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = 0.55
ice.data.materials.append(HIELO); ice.scale = (2.2, 2.0, 2.6); contorno(ice, 0.04)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0); espolon = ob(); espolon.parent = ice; espolon.location = (-0.7, -0.8, -0.55); espolon.scale = (0.45, 0.35, 0.18)
espolon.data.materials.append(HIELO)
GRIETAS = []
for k in range(7):
    g = caja(f"grieta{k}", (2.5 + k * 0.75, -1.03, 0.35), (0.3, 0.02, 0.06), ALERTA, barco, linea=0); g.rotation_euler.y = random.uniform(-0.3, 0.3); GRIETAS.append(g)

# ---------- oficial monigote en el puente (set en y=-60) ----------
PUENTE = vacio("set_puente", (0, -60, 0))
caja("piso", (0, 0, -0.1), (4, 3, 0.1), MADERA, PUENTE)
caja("pared", (0, 2.2, 2), (4, 0.1, 2.1), BLANCO, PUENTE)
VID = mat("ventana", (0.02, 0.05, 0.12), 0, 0.1, (0.03, 0.07, 0.18), 1.0)
caja("ventanal", (0, 2.1, 2.4), (2.6, 0.05, 0.9), VID, PUENTE, linea=0.04)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0); ice2 = ob(); ice2.parent = PUENTE; ice2.location = (0.6, 9, 1.6); ice2.scale = (1.8, 1.5, 2.6)
ice2.data.materials.append(HIELO); ice2.modifiers.new("d", "DISPLACE").texture = tx
def monigote(padre, loc):
    r = vacio("monigote"); r.parent = padre; r.location = loc
    cil("cuerpo", (0, 0, 0.75), 0.26, 0.9, BLANCO, r)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(0, 0, 1.5)); cab = ob(); cab.data.materials.append(PIEL); cab.parent = r; bpy.ops.object.shade_smooth(); contorno(cab, 0.025)
    cil("gorra", (0, 0, 1.78), 0.29, 0.14, NEGRO, r, linea=0.02); visera = caja("visera", (0, -0.25, 1.72), (0.22, 0.12, 0.02), NEGRO, r, linea=0)
    ojos = []
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=(sx * 0.1, -0.27, 1.53)); e = ob(); e.data.materials.append(NEGRO); e.parent = r; ojos.append(e)
    boca = caja("boca", (0, -0.29, 1.4), (0.07, 0.01, 0.012), NEGRO, r, linea=0)
    brazos = []
    for sx in (-1, 1):
        b = vacio("hombro"); b.parent = r; b.location = (sx * 0.28, 0, 1.08)
        c = cil("brazo", (0, 0, -0.3), 0.06, 0.6, BLANCO, b, linea=0.015); brazos.append(b)
    for sx in (-1, 1): cil("pierna", (sx * 0.12, 0, 0.18), 0.07, 0.4, NEGRO, r, linea=0.015)
    return {"raiz": r, "brazos": brazos, "boca": boca, "ojos": ojos}
OF = monigote(PUENTE, (0, -0.2, 0))
TIMON = vacio("timon"); TIMON.parent = PUENTE; TIMON.location = (0, -0.75, 0.9); TIMON.rotation_euler = (math.pi / 2, 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.05, location=(0, 0, 0)); ar = ob(); ar.data.materials.append(MADERA); ar.parent = TIMON; contorno(ar, 0.02)
for k in range(8):
    a = k * math.pi / 4; cil(f"rayo{k}", (math.cos(a) * 0.32, math.sin(a) * 0.32, 0), 0.025, 0.65, MADERA, TIMON, rot=(0, math.pi / 2, a), linea=0)
cil("poste", (0, -0.6, 0.45), 0.08, 0.9, MADERA, PUENTE)

# ---------- corte transversal (set en y=+60): 16 compartimentos, proa a la derecha ----------
CORTE = vacio("set_corte", (0, 60, 0)); BAR = vacio("corte_barco"); BAR.parent = CORTE
caja("quilla", (0, 0, -1.05), (8.2, 0.3, 0.06), NEGRO, BAR, linea=0.02)
for sx in (-1, 1): caja("borde", (sx * 8.2, 0, 0), (0.06, 0.3, 1.1), NEGRO, BAR, linea=0.02)
caja("techo", (0, 0, 1.1), (8.2, 0.3, 0.04), GRIS, BAR, linea=0.02)
COMP = []; anchoc = 16.4 / 16
for k in range(16):
    x = -8.2 + anchoc * (k + 0.5)
    if k: caja(f"mamparo{k}", (x - anchoc / 2, 0, -0.2), (0.035, 0.32, 0.85), GRIS, BAR, linea=0)   # mamparos SIN tapa (no llegan al techo)
    w = caja(f"agua{k}", (x, 0, -1.0), (anchoc / 2 - 0.04, 0.28, 1.0), AGUA, BAR, linea=0); w.scale.z = 0.001; COMP.append((w, x))
    caja(f"marco{k}", (x, 0.31, 0), (anchoc / 2 - 0.05, 0.005, 1.0), mat(f"m{k}", (0.55, 0.58, 0.62), 0, 0.5), BAR, linea=0)
BADNUM = [texto(str(k + 1), (COMP[15 - k][1], -0.4, -0.6), 0.45, AMAR, BAR) for k in range(5)]   # 1..5 desde la proa
MAX4 = texto("MAX 4", (5.2, -0.45, 1.6), 0.8, VERDE, BAR); MAX4.hide_render = True
CINCO = texto("5", (COMP[11][1], -0.45, 1.4), 0.9, ALERTA, BAR); CINCO.hide_render = True
mar2 = caja("mar_corte", (0, 0.6, -0.5), (20, 0.05, 3.0), mat("marfondo", (0.03, 0.12, 0.3), 0, 0.3), CORTE, linea=0)
bpy.ops.object.light_add(type="AREA", location=(4, 54, 3)); lc = ob(); lc.parent = CORTE; lc.location = (4, -6, 3); lc.data.energy = 1500; lc.data.size = 10; mirar(lc, (4, 60, 0))

random.seed(9); TROZOS, TROZOS_DIR = [], []
for k in range(14):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.12, 0.3)); c = ob(); c.data.materials.append(HIELO); TROZOS.append(c)
    TROZOS_DIR.append(Vector((random.uniform(-1, 0.3), random.uniform(-1, 1), random.uniform(0.3, 1.2))).normalized())
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.2, location=(11.3, 0, 1.0)); FLASH = ob(); FLASH.data.materials.append(mat('flash', (1, 0.9, 0.7), 0, 0.5, (1, 0.85, 0.6), 25, alpha=0.6))
ocultables = [barco, *barco.children, ice, espolon, *GRIETAS, proa, *TROZOS, FLASH]
def ver(o, si):
    o.hide_render = not si
    for c in o.children_recursive: c.hide_render = not si if c not in (proa, MAX4, CINCO) else c.hide_render

def llenar(n_llenos, k, tope=1.0, rebalse=None):
    """Llena los primeros n compartimentos (desde la proa = índice 15) con agua según k."""
    for j, (w, x) in enumerate(COMP):
        desde_proa = 15 - j
        if desde_proa < n_llenos: w.scale.z = max(0.001, tope * e_out(cl(k * 1.4 - desde_proa * 0.12)))
        elif rebalse is not None and desde_proa < rebalse[0]: w.scale.z = max(0.001, e_out(cl((rebalse[1] - (desde_proa - n_llenos) * 0.22) * 2)))
        else: w.scale.z = 0.001
        w.location.z = -1.0 + w.scale.z * 1.0

def exterior(f, t, mov, girar, choque=0.0):
    """Barco avanzando hacia el iceberg. mov: 0..1 avance; girar: 0..1 cuánto voltea la proa a babor."""
    ver(barco, True); ice.hide_render = False; mar.hide_render = False
    for s in ESTRELLAS: s.hide_render = False
    barco.location = (-6 + 12 * mov, -1.2 * girar * mov, 0); barco.rotation_euler = (0, 0, math.radians(24 * girar * e_io(mov)))
    ice.location = (9.5, -3.2, 0.6)
    for g in GRIETAS: g.hide_render = True

def cuadro(f):
    t = f / FPS; i, u = plano(t); d = DUR[i]; k = u / d
    for o in [*ocultables, mar, *ESTRELLAS, ice2]: o.hide_render = True
    ver(PUENTE, False); ver(CORTE, False); ver(barco, False); ice.hide_render = True
    BG.inputs[0].default_value = (0.012, 0.025, 0.07, 1); key.data.energy = 900
    if i in (0, 6):                                     # gancho y rebobinado: el Titanic va directo al iceberg de noche
        rev = (i == 6)
        m = 0.35 + 0.3 * (k if not rev else 1 - e_io(k))
        exterior(f, t, m, 0.0)
        cam.location = (15, 1.2, 1.7); cam.data.lens = 26; mirar(cam, (3, -1.0, 1.6))
        if rev: BG.inputs[0].default_value = (0.06, 0.03, 0.1, 1); cam.location.x -= 1.5 * k
    elif i == 1:                                        # el oficial gira el timón a fondo
        ver(PUENTE, True); ice2.hide_render = False
        TIMON.rotation_euler = (math.pi / 2, 0, -math.radians(540) * e_io(k / 0.8))
        for s, b in zip((-1, 1), OF["brazos"]): b.rotation_euler = (math.radians(-60 + 10 * s * math.sin(t * 9)), 0, s * math.radians(20))
        OF["boca"].scale = (0.07, 0.01, 0.05); OF["raiz"].rotation_euler.z = math.radians(8 * math.sin(t * 9))
        cam.location = (1.2, -64.2, 2.4); cam.data.lens = 32; mirar(cam, (0, -59.6, 1.3))
    elif i == 2:                                        # roce: el espolón bajo el agua raja el costado
        exterior(f, t, 0.5 + 0.12 * k, 1.0)
        ice.location = (8.6 + 2.4 * k, -2.3, 0.6)
        for n_, g in enumerate(GRIETAS): g.hide_render = k < 0.15 + n_ * 0.1
        cam.location = (5.5 + 1.5 * k, -5.0, 12); cam.data.lens = 26; mirar(cam, (5.5 + 1.5 * k, -1.2, 0.3))
        cam.location.x += 0.08 * math.sin(t * 40) * cl(k * 3)
    elif i in (3, 4, 5, 8):                              # corte transversal
        ver(CORTE, True); MAX4.hide_render = True; CINCO.hide_render = True
        for tt in BADNUM: tt.hide_render = True
        BAR.rotation_euler = (0, 0, 0)
        if i == 3:
            llenar(5, k)
            for n_, tt in enumerate(BADNUM): tt.hide_render = k < 0.25 + n_ * 0.12
        elif i == 4:
            llenar(5, 1); MAX4.hide_render = False; CINCO.hide_render = k < 0.45
            for tt in BADNUM: tt.hide_render = False
        elif i == 5:
            llenar(5, 1, rebalse=(9, k)); BAR.rotation_euler = (0, math.radians(7 * e_io(k)), 0); BAR.location.z = -0.6 * e_io(k)
        elif i == 8:
            llenar(3, k)
            for n_, tt in enumerate(BADNUM[:3]): tt.hide_render = k < 0.3 + n_ * 0.15
        cam.location = (4.0, 60 - 9.5, 0.4); cam.data.lens = 20; mirar(cam, (4.0, 60, 0.1))
        if i == 5: cam.location = (1.5, 60 - 14, 0.2); cam.data.lens = 18; mirar(cam, (1.5, 60, -0.2))
    elif i == 7:                                        # choque de frente: la proa se arruga y el barco sigue a flote
        exterior(f, t, 0.55 + 0.23 * e_in(k / 0.35) if k < 0.35 else 0.78, 0.0)
        ice.location = (13.6, 0, 0.6)
        golpe = cl((k - 0.35) / 0.15); sx = 1 - 0.12 * e_out(golpe); casco.scale.x = sx; casco.location.x = 8 * sx - 8
        for n_, c in enumerate(TROZOS):
            c.hide_render = golpe <= 0; q = cl((k - 0.35) / 0.5); dv = TROZOS_DIR[n_]
            c.location = Vector((11.3, 0, 1.0)) + dv * (3.0 * e_out(q)) + Vector((0, 0, -3.0 * q * q))
        FLASH.hide_render = not (0.35 <= k < 0.45)
        cam.location = (9.0, -11.5, 2.8); cam.data.lens = 28; mirar(cam, (9.5, 0, 1.2))
        if 0.35 <= k < 0.6: cam.location.z += 0.2 * math.sin(t * 60) * (1 - (k - 0.35) / 0.25)
    elif i == 9:                                        # cierre en loop: el oficial va otra vez por el timón
        ver(PUENTE, True); ice2.hide_render = False
        TIMON.rotation_euler = (math.pi / 2, 0, 0)
        for s, b in zip((-1, 1), OF["brazos"]): b.rotation_euler = (math.radians(-40 - 35 * e_io(k)), 0, s * math.radians(12))
        OF["boca"].scale = (0.07, 0.01, 0.012); OF["raiz"].rotation_euler.z = 0
        cam.location = (1.2 - 0.4 * k, -64.0 + 0.6 * k, 2.4); cam.data.lens = 32 + 8 * k; mirar(cam, (0, -59.6, 1.3))
    if i != 7: casco.scale.x = 1; casco.location.x = 0
    if i != 7:
        for c in TROZOS: c.hide_render = True
        FLASH.hide_render = True
    sc.render.filepath = os.path.join(OUTF, f"f_{f:04d}.jpg"); bpy.ops.render.render(write_still=True)

NF = int(round(TOTAL * FPS)) + 1
LISTA = [int(x) for x in os.environ["FS"].split(",")] if os.environ.get("FS") else range(A, min(B, NF - 1) + 1)
for f in LISTA:
    cuadro(f); print("Saved", f, flush=True)
