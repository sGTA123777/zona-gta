# Video 2 de Professor Bolts: se cae del barco y se hunde hasta el fondo del océano (9 planos, uno por línea de guion7).
# Uso: A=0 B=100 OUT=frames W=720 H=1280 python escena_oceano.py   (lee out/tiempos.json; un cuadro por archivo f_0000.jpg)
# Todo es procedural (sin modelos descargados): agua por profundidad, nieve marina, rayos de luz, pez abisal, barco hundido,
# vaso de unicel, fondo marino, flechas de presión, pelota hueca y anzuelo.
import os, sys, json, math, random
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import bpy
from mathutils import Vector
from bolts_personaje import hacer_bolts

T = json.load(open("out/tiempos.json")); INI = T["inicios"]; TOTAL = T["total"]; N = len(INI)
G = json.load(open(os.environ.get("GUION", os.path.join(AQUI, "guion7_en.json")), encoding="utf-8"))
CONT = G.get("contador", [[0, 0]] * N)
A = int(os.environ.get("A", 0)); B = int(os.environ.get("B", 10)); OUTF = os.environ.get("OUT", "frames"); FPS = 24
W = int(os.environ.get("W", 720)); H = int(os.environ.get("H", 1280))
os.makedirs(OUTF, exist_ok=True)
DUR = [(INI[i + 1] if i + 1 < N else TOTAL) - INI[i] for i in range(N)]
def cl(x): return max(0.0, min(1.0, x))
def e_out(x): x = cl(x); return 1 - (1 - x) ** 3
def e_in(x): x = cl(x); return x * x * x
def e_io(x): x = cl(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def plano(t):
    i = 0
    while i + 1 < N and t >= INI[i + 1]: i += 1
    return i, t - INI[i]

# ---------- escena ----------
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = int(os.environ.get("TAA", 16))
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.fps = FPS
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
try: sc.eevee.use_bloom = True
except Exception: pass
try:
    sc.eevee.volumetric_tile_size = '8'; sc.eevee.volumetric_samples = 48; sc.eevee.volumetric_end = 120
except Exception: pass
world = bpy.data.worlds.new("agua"); sc.world = world; world.use_nodes = True
BG = world.node_tree.nodes["Background"]

def mat(n, col, met=0.0, rou=0.5, emi=None, fuerza=0.0, alpha=1.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rou
    if emi: b.inputs["Emission Color"].default_value = (*emi, 1); b.inputs["Emission Strength"].default_value = fuerza
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m
def bsdf(m): return m.node_tree.nodes["Principled BSDF"]
def ob(): return bpy.context.object
def mirar(o, objetivo): o.rotation_euler = (Vector(objetivo) - o.location).to_track_quat('-Z', 'Y').to_euler()

# contorno negro (mismo estilo de caricatura que el elevador)
LINEA = bpy.data.materials.new("linea"); LINEA.use_nodes = True; LINEA.use_backface_culling = True
_t = LINEA.node_tree; _e = _t.nodes.new("ShaderNodeEmission"); _e.inputs[0].default_value = (0.01, 0.01, 0.02, 1)
_t.links.new(_e.outputs[0], _t.nodes["Material Output"].inputs[0])
def contorno(o, t=0.02):
    if o.type != 'MESH' or not o.data.materials: return
    o.data.materials.append(LINEA); md = o.modifiers.new("contorno", "SOLIDIFY"); md.thickness = t; md.use_flip_normals = True
    md.material_offset = len(o.data.materials) - 1; md.offset = 1; md.use_rim = False

BO = hacer_bolts(contorno=lambda o: contorno(o, 0.018)); bolts = BO["raiz"]

# luces: clave pegada a la cámara (Bolts siempre se lee), contraluz cian, sol que se apaga con la profundidad
bpy.ops.object.camera_add(); cam = ob(); sc.camera = cam; cam.data.clip_end = 200
bpy.ops.object.light_add(type='AREA', location=(0, 0, 0)); key = ob(); key.data.size = 4; key.parent = cam; key.location = (2.0, 1.5, 0.5)
bpy.ops.object.light_add(type='AREA', location=(-2.5, 4, 3)); rim = ob(); rim.data.size = 3; rim.data.color = (0.4, 0.9, 1.0); mirar(rim, (0, 0, 0.8))
bpy.ops.object.light_add(type='SUN', location=(0, 0, 20)); sol = ob(); sol.rotation_euler = (math.radians(12), math.radians(-8), 0); sol.data.color = (0.75, 0.95, 1.0)
for l in (key, rim, sol): l.data.volume_factor = 0.0   # la niebla no se ilumina (si no, se ve un muro blanco)

# niebla del agua (volumen) que cambia de color con la profundidad
bpy.ops.mesh.primitive_cube_add(size=70, location=(0, 10, 0)); niebla = ob()
NV = bpy.data.materials.new("niebla"); NV.use_nodes = True; nt = NV.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
PV = nt.nodes.new("ShaderNodeVolumePrincipled"); nt.links.new(PV.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
niebla.data.materials.append(NV)

# nieve marina: puntitos que suben mientras Bolts cae
random.seed(3); NIEVE = []
NM = mat("nieve", (0.9, 0.95, 1.0), emi=(0.8, 0.95, 1.0), fuerza=1.2)
for k in range(260):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.015, 0.045), location=(0, 0, 0)); p = ob(); p.data.materials.append(NM)
    NIEVE.append((p, random.uniform(-7, 7), random.uniform(-3, 16), random.uniform(-12, 12), random.uniform(0.7, 1.3)))

# superficie vista desde abajo + casco del barco + rayos de luz (plano 0-1)
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 10, 11)); sup = ob(); sup.rotation_euler.x = math.pi
SM = mat("superficie", (0.3, 0.75, 0.9), rou=0.1, emi=(0.3, 0.75, 0.92), fuerza=0.7); sup.data.materials.append(SM)
bpy.ops.object.modifier_add(type='SUBSURF'); sup.modifiers[-1].levels = 4; sup.modifiers[-1].subdivision_type = 'SIMPLE'
olas = sup.modifiers.new("olas", "WAVE"); olas.height = 0.35; olas.width = 3.0; olas.speed = 0.08
bpy.ops.mesh.primitive_cube_add(location=(-1.5, 6, 11.3)); barco = ob(); barco.location = (-1.4, 0.6, 11.3); barco.scale = (4.5, 1.6, 0.6)
bm = barco.modifiers.new("b", "BEVEL"); bm.width = 0.4; bm.segments = 3
barco.data.materials.append(mat("casco", (0.03, 0.05, 0.07), rou=0.8))
RAYOS = []; RM = mat("rayo", (0.7, 0.95, 1.0), emi=(0.7, 0.95, 1.0), fuerza=1.6, alpha=0.07)
for k in range(6):
    bpy.ops.mesh.primitive_cone_add(radius1=1.4, radius2=0.25, depth=26, location=(random.uniform(-6, 6), random.uniform(3, 14), -1)); r = ob()
    r.rotation_euler = (math.radians(random.uniform(-8, 8)), math.radians(random.uniform(-10, 10)), 0); r.data.materials.append(RM); RAYOS.append(r)
BURB = []; BUM = mat("burbuja", (0.9, 0.97, 1.0), rou=0.05, emi=(0.8, 0.95, 1.0), fuerza=0.6, alpha=0.45)
for k in range(70):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.04, 0.16), segments=12, ring_count=8); b = ob(); b.data.materials.append(BUM)
    BURB.append((b, random.uniform(-1.2, 1.2), random.uniform(-0.8, 0.8), random.uniform(0, 1), random.uniform(2.5, 5)))

# pez abisal (plano 2): cuerpo, mandíbula con dientes, ojo y la "lamparita" que alumbra
bpy.ops.object.empty_add(); pez = ob()
PM = mat("pez", (0.08, 0.06, 0.07), rou=0.6)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16); cu = ob(); cu.scale = (1.1, 0.75, 0.85); cu.data.materials.append(PM); bpy.ops.object.shade_smooth(); cu.parent = pez
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.75, segments=32, ring_count=16, location=(0.55, 0, -0.35)); ma = ob(); ma.scale = (1.0, 0.8, 0.55); ma.data.materials.append(PM); bpy.ops.object.shade_smooth(); ma.parent = pez
DM = mat("dientes", (0.95, 0.93, 0.85), rou=0.3)
for k in range(9):
    a = -0.9 + k * 0.22
    for zz, rx in ((-0.12, math.pi), (-0.42, 0)):
        bpy.ops.mesh.primitive_cone_add(radius1=0.05, depth=0.26, location=(1.05 + 0.2 * math.cos(a * 1.4) - 0.2, math.sin(a) * 0.55, zz)); d = ob(); d.rotation_euler.x = rx; d.data.materials.append(DM); d.parent = pez
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(0.55, -0.55, 0.35)); oj = ob(); oj.data.materials.append(mat("ojo_pez", (0.9, 0.9, 0.8), rou=0.2)); oj.parent = pez
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0.6, -0.68, 0.36)); oj2 = ob(); oj2.data.materials.append(mat("pupila_pez", (0.01, 0.01, 0.01))); oj2.parent = pez
bpy.ops.mesh.primitive_cone_add(radius1=0.6, depth=0.9, location=(-1.35, 0, 0)); co = ob(); co.rotation_euler.y = math.pi / 2; co.scale = (1, 0.25, 1); co.data.materials.append(PM); co.parent = pez
cv = bpy.data.curves.new("antena", 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = 0.025; sp = cv.splines.new('BEZIER'); sp.bezier_points.add(1)
for bp, (pt, h1, h2) in zip(sp.bezier_points, (((0.2, 0, 0.8), (0, 0, 0.6), (0.3, 0, 1.4)), ((1.35, 0, 1.0), (1.0, 0, 1.6), (1.5, 0, 0.8)))):
    bp.co = pt; bp.handle_left = h1; bp.handle_right = h2
an = bpy.data.objects.new("antena", cv); bpy.context.collection.objects.link(an); an.data.materials.append(PM); an.parent = pez
LUZ_PEZ = mat("lampara", (0.6, 1.0, 0.85), emi=(0.55, 1.0, 0.8), fuerza=25)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(1.38, 0, 0.92)); bulbo = ob(); bulbo.data.materials.append(LUZ_PEZ); bulbo.parent = pez
bpy.ops.object.light_add(type='POINT', location=(1.38, 0, 0.92)); lp = ob(); lp.data.energy = 120; lp.data.color = (0.55, 1.0, 0.8); lp.data.shadow_soft_size = 0.1; lp.parent = pez
for o in (cu, ma, co): contorno(o, 0.03)

# barco hundido genérico (plano 3): casco largo, chimeneas, una rota, sobre un lomo del fondo
bpy.ops.object.empty_add(); restos = ob()
RU = mat("oxido", (0.11, 0.06, 0.04), rou=0.95)
bpy.ops.mesh.primitive_cube_add(); hu = ob(); hu.scale = (8, 1.3, 1.5); hu.data.materials.append(RU); hu.parent = restos
for v in hu.data.vertices:
    if v.co.x > 0.5: v.co.y *= 0.25
    if v.co.z < 0: v.co.y *= 0.7
bv = hu.modifiers.new("b", "BEVEL"); bv.width = 0.15
OJO = mat("ojo_buey", (0.01, 0.01, 0.01), rou=1)
for k in range(16):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.1, location=(-6.5 + k * 0.75, -1.25, 0.55)); pb = ob(); pb.rotation_euler.x = math.pi / 2; pb.data.materials.append(OJO); pb.parent = restos
bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=4.0, location=(4.0, 0, 3.4)); mst = ob(); mst.rotation_euler.y = math.radians(-20); mst.data.materials.append(RU); mst.parent = restos
bpy.ops.mesh.primitive_cube_add(location=(-1.5, 0, 1.9)); dk = ob(); dk.scale = (4.5, 1.0, 0.4); dk.data.materials.append(RU); dk.parent = restos
for k, (x, hh, inc) in enumerate(((-4.0, 2.4, 6), (-1.2, 2.4, 9), (1.6, 0.9, 25))):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=hh, location=(x, 0, 2.3 + hh / 2)); fu = ob(); fu.rotation_euler.y = math.radians(inc); fu.scale.x = 1.25; fu.data.materials.append(RU); fu.parent = restos
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -1.4)); lomo = ob(); lomo.data.materials.append(mat("lodo", (0.08, 0.07, 0.06), rou=1)); lomo.parent = restos
restos.rotation_euler = (math.radians(4), math.radians(-7), math.radians(-12))
for o in (hu, dk): contorno(o, 0.05)
bpy.ops.object.light_add(type='SPOT', location=(0, 0, 0)); foco = ob(); foco.data.energy = 7000; foco.data.spot_size = math.radians(55); foco.data.color = (0.5, 0.85, 1.0)

# vaso de unicel (plano 4)
bpy.ops.mesh.primitive_cone_add(radius1=0.24, radius2=0.34, depth=0.85, vertices=40, end_fill_type='NOTHING'); vaso = ob()
VM = mat("unicel", (0.97, 0.97, 0.95), rou=0.9); vaso.data.materials.append(VM)
sv = vaso.modifiers.new("grosor", "SOLIDIFY"); sv.thickness = 0.03
bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.03, location=(0, 0, 0.43)); borde = ob(); borde.data.materials.append(VM); borde.parent = vaso
bpy.ops.mesh.primitive_cylinder_add(radius=0.24, depth=0.02, location=(0, 0, -0.42)); fondo_v = ob(); fondo_v.data.materials.append(VM); fondo_v.parent = vaso
contorno(vaso, 0.015)

# fondo marino (plano 5-8): lodo con relieve + nubecita de sedimento
bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 10, -0.37)); lecho = ob()
lecho.data.materials.append(mat("lecho", (0.16, 0.14, 0.11), rou=1))
bpy.ops.object.modifier_add(type='SUBSURF'); lecho.modifiers[-1].levels = 5; lecho.modifiers[-1].subdivision_type = 'SIMPLE'
tx = bpy.data.textures.new("relieve", 'CLOUDS'); tx.noise_scale = 2.5
dp = lecho.modifiers.new("relieve", "DISPLACE"); dp.texture = tx; dp.strength = 0.45; dp.mid_level = 0.8
ROCAS = []
for k in range(14):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.15, 0.5), location=(random.uniform(-6, 6), random.uniform(1, 12), 0)); rc = ob()
    rc.scale.z = 0.5; rc.data.materials.append(mat("roca", (0.11, 0.1, 0.09), rou=1)); rc.parent = lecho; rc.location.z = 0.05; contorno(rc, 0.02)
POLVO = []; PO = mat("polvo", (0.35, 0.3, 0.24), rou=1, alpha=0.6)
for k in range(36):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.25); s = ob(); s.data.materials.append(PO)
    POLVO.append((s, random.uniform(0, 2 * math.pi), random.uniform(0.6, 1.4)))

# flechas de presión (plano 6)
FM = mat("flecha", (1.0, 0.8, 0.05), emi=(1.0, 0.75, 0.05), fuerza=3)
FLECHAS = []
for k in range(8):
    bpy.ops.object.empty_add(); fe = ob(); fe.scale = (1.4, 1.4, 1.4)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.8, location=(0, 0, 0.4)); c1 = ob(); c1.data.materials.append(FM); c1.parent = fe
    bpy.ops.mesh.primitive_cone_add(radius1=0.2, depth=0.35, location=(0, 0, -0.15)); c2 = ob(); c2.rotation_euler.x = math.pi; c2.data.materials.append(FM); c2.parent = fe
    contorno(c1, 0.02); contorno(c2, 0.02)
    th = k / 8 * 2 * math.pi + math.pi / 8   # 8 flechas en anillo de frente, sin encimarse
    FLECHAS.append((fe, Vector((math.cos(th) * 0.85, 0.0, math.sin(th) * 0.9))))

# pelota hueca que se aplasta (plano 7)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=32, ring_count=16); pelota = ob(); bpy.ops.object.shade_smooth()
pelota.data.materials.append(mat("pelota", (1.0, 0.35, 0.05), rou=0.35)); contorno(pelota, 0.02)
TROZOS = []
for k in range(10):
    bpy.ops.mesh.primitive_cube_add(size=0.12); tr = ob(); tr.data.materials.append(bsdf(pelota.data.materials[0]) and pelota.data.materials[0])
    TROZOS.append((tr, Vector((random.uniform(-1, 1), random.uniform(-1, 0.3), random.uniform(0.2, 1))).normalized(), random.uniform(0.6, 1.3)))

# anzuelo que baja al final (plano 8): la "ayuda para subir" que cierra el loop
bpy.ops.object.empty_add(); anz = ob()
HM = mat("anzuelo", (0.85, 0.86, 0.88), met=1, rou=0.2)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=30, location=(0, 0, 15)); hilo = ob(); hilo.data.materials.append(mat("hilo", (0.9, 0.9, 0.9), rou=0.4)); hilo.parent = anz
hc = bpy.data.curves.new("gancho", 'CURVE'); hc.dimensions = '3D'; hc.bevel_depth = 0.04; hc.bevel_resolution = 4
sp = hc.splines.new('POLY'); P = [(0, 0, 0.3), (0, 0, -0.5)] + [(0.28 - 0.28 * math.cos(a), 0, -0.5 - 0.28 * math.sin(a)) for a in [x * math.pi / 10 for x in range(11)]] + [(0.56, 0, -0.25)]
sp.points.add(len(P) - 1)
for pt, c in zip(sp.points, P): pt.co = (*c, 1)
g1 = bpy.data.objects.new("gancho", hc); bpy.context.collection.objects.link(g1); g1.data.materials.append(HM); g1.parent = anz
bpy.ops.mesh.primitive_cone_add(radius1=0.08, depth=0.2, location=(0.56, 0, -0.18)); g3 = ob(); g3.data.materials.append(HM); g3.parent = anz
bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.02, location=(0, 0, 0.36)); g2 = ob(); g2.rotation_euler.x = math.pi / 2; g2.data.materials.append(HM); g2.parent = anz
for o in (g2, g3): contorno(o, 0.015)

# ---------- color del agua según la profundidad ----------
PARADAS = [(0, (0.10, 0.55, 0.75)), (120, (0.03, 0.30, 0.48)), (300, (0.012, 0.10, 0.22)), (1000, (0.004, 0.025, 0.07)), (4000, (0.002, 0.012, 0.035)), (11000, (0.002, 0.008, 0.025))]
def agua(prof):
    for (d0, c0), (d1, c1) in zip(PARADAS, PARADAS[1:]):
        if prof <= d1: return mix(c0, c1, (prof - d0) / (d1 - d0))
    return PARADAS[-1][1]
def profundidad(t):
    i, u = plano(t); a, b = CONT[i] if i < len(CONT) else CONT[-1]
    return a + (b - a) * e_io(u / max(0.3, DUR[i] * 0.92))

ocultables = [sup, barco, *RAYOS, *[b[0] for b in BURB], pez, *pez.children, restos, *restos.children, foco, vaso, *vaso.children, lecho, *[p[0] for p in POLVO],
              *[f[0] for f in FLECHAS], *[c for f in FLECHAS for c in f[0].children], pelota, *[t[0] for t in TROZOS], anz, *anz.children]
def ver(o, si):
    o.hide_render = not si
    for c in o.children: c.hide_render = not si

def cuadro(f):
    t = f / FPS; i, u = plano(t); d = DUR[i]; k = u / d
    prof = profundidad(t); col = agua(prof)
    BG.inputs[0].default_value = (*col, 1); BG.inputs[1].default_value = 1.0
    PV.inputs["Color"].default_value = (*mix(col, (1, 1, 1), 0.15), 1); PV.inputs["Density"].default_value = 0.03 if prof < 150 else (0.014 if prof < 1000 else 0.02)
    luz = cl(1 - prof / 400)                                    # luz del sol: se va antes de los 400 m
    sol.data.energy = 3.0 * luz; key.data.energy = 650; rim.data.energy = 350 + 350 * (1 - luz)
    NM.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6 + 1.2 * luz
    for o in ocultables: o.hide_render = True
    # Bolts: cae girando un poco; posición base en el origen
    bolts.location = (0.25 * math.sin(t * 0.7), 0, 0.12 * math.sin(t * 1.7)); bolts.rotation_euler = (math.radians(12 * math.sin(t * 1.3)), math.radians(22 * math.sin(t * 0.9)), math.radians(25 * math.sin(t * 0.6)))
    BO["mirar"](0, -0.3); BO["boca"].scale = (1, 0.5, 1.4)    # cara de susto mientras cae
    # nieve marina: sube según la velocidad de caída (se detiene al llegar al fondo)
    caida = 1.0
    if i == 5: caida = 1.0 - e_out((k - 0.82) / 0.1) if k > 0.82 else 1.0
    if i >= 6: caida = 0.0
    vel = 3.2
    for p, x, y, z0, s in NIEVE:
        recorrido = vel * s * min(t, INI[5] + DUR[5] * 0.86) + (0.15 * s * t if i >= 6 else 0)
        p.location = (x + 0.2 * math.sin(t * s + z0), y, (z0 + recorrido + 12) % 24 - 12)
    if i == 0:
        ver(sup, True); ver(barco, True)
        for r in RAYOS: r.hide_render = False
        z = 7.0 - 7.0 * e_out(k / 0.5); bolts.location = (0.3 * (1 - k), 0, z)
        bolts.rotation_euler = (math.radians(20 * (1 - k)), math.radians(-35 * (1 - e_out(k)) + 10 * math.sin(t * 2)), math.radians(10))
        for b, bx, by, ph, sp in BURB:
            b.hide_render = False; edad = (u * sp * 0.4 + ph) % 1.0
            b.location = (bx * (1 + edad), by, z + 1.2 + edad * 6.0)
        cam.location = (0.3, -5.2, -1.2); cam.data.lens = 24; mirar(cam, (0, 0, max(0.9, z * 0.55 + 0.6)))
        olas.time_offset = -f
    elif i == 1:
        for r in RAYOS: r.hide_render = k > 0.6
        cam.location = (2.6 - 0.6 * k, -7.5 + 1.2 * k, 0.6); cam.data.lens = 34; mirar(cam, (0, 0, 0.75))
    elif i == 2:
        ver(pez, True); x = -7.5 + 5.7 * e_out((k - 0.3) / 0.6)
        pez.location = (x, 0.9, 0.9 + 0.12 * math.sin(t * 3)); pez.rotation_euler = (0, math.radians(4 * math.sin(t * 2)), math.radians(12 * math.sin(t * 2.4)))
        pez.scale = (1.15, 1.15, 1.15)
        brillo = 25 + 10 * math.sin(t * 7); LUZ_PEZ.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = brillo
        BO["mirar"](-1, 0); BO["boca"].scale = (1, 0.5, 1.8)
        key.data.energy *= 0.6
        cam.location = (0.9, -6.6, 0.9); cam.data.lens = 30; mirar(cam, (-1.2, 0.4, 0.85))
    elif i == 3:
        ver(restos, True); foco.hide_render = False
        restos.location = (1.0, 10, -6.5 + 4.5 * k)
        foco.location = (-3, -2, 4); mirar(foco, restos.location)
        BO["mirar"](1, -0.6)
        cam.location = (-2.0, -6.4, 0.6); cam.data.lens = 22; mirar(cam, (1.2, 3, -1.2))
    elif i == 4:
        ver(vaso, True); s = 1 - 0.62 * e_io((k - 0.2) / 0.65)
        arr = 1 + 0.06 * math.sin(k * 40) * cl((k - 0.3) / 0.2) * cl((0.8 - k) / 0.1)
        vaso.location = (1.25, -0.9, 0.8 + 0.1 * math.sin(t * 2)); s *= 1.7; vaso.scale = (s * arr, s / arr, s)
        vaso.rotation_euler = (math.radians(10), math.radians(-12), t * 0.4)
        BO["mirar"](1, -0.3)
        cam.location = (0.75, -5.0, 1.0); cam.data.lens = 34; mirar(cam, (0.7, 0, 0.75))
    elif i >= 5:
        ver(lecho, True)
        aterriza = 0.82 if i == 5 else 0.0
        if i == 5:
            zl = -14 + 13.63 * e_in(k / aterriza) if k < aterriza else -0.37
            rebote = 0.12 * math.sin(min(1, (k - aterriza) / 0.12) * math.pi) if k >= aterriza else 0
            lecho.location = (0, 10, zl); bolts.location = (0, 0, rebote)
            if k >= aterriza:
                bolts.rotation_euler = (math.radians(6 * (1 - (k - aterriza) / 0.18)), 0, 0)
                for s, a, sp in POLVO:
                    s.hide_render = False; e = cl((k - aterriza) / 0.18)
                    s.location = (math.cos(a) * (0.5 + 1.6 * e * sp), math.sin(a) * (0.5 + 1.2 * e * sp), -0.2 + 0.4 * e)
                    s.scale = [0.6 + 1.6 * e] * 3
                PO.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.55 * (1 - e)
            cam.location = (0, -8.0 + k, 1.4 - 0.6 * k); cam.data.lens = 30; mirar(cam, (0, 0, 0.4))
        else:
            lecho.location = (0, 10, -0.37); bolts.rotation_euler = (0, 0, math.radians(6 * math.sin(t * 0.5)))
            BO["boca"].scale = (1, 0.35, 0.6)
        if i == 6:
            for fe, dirv in FLECHAS:
                ver(fe, True); r = 2.9 - 0.45 * (0.5 + 0.5 * math.sin(t * 6)); c = Vector((0, 0, 0.75))
                fe.location = c + dirv * r; fe.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler()
            cam.location = (0.2 * math.sin(t), -8.5 + 0.8 * k, 0.9); cam.data.lens = 30; mirar(cam, (0, 0, 0.75))
        if i == 7:
            ver(pelota, True); e = e_out((k - 0.35) / 0.08) if k > 0.35 else 0
            pelota.location = (1.45, -0.4, 0.15 + 0.35 * (1 - e)); pelota.scale = (1 + 0.5 * e, 1 + 0.5 * e, 1 - 0.85 * e)
            for tr, dv, sp in TROZOS:
                tr.hide_render = not (k > 0.35); q = cl((k - 0.35) / 0.4)
                tr.location = Vector((1.45, -0.4, 0.2)) + dv * (1.2 * e_out(q) * sp) + Vector((0, 0, -0.6 * q * q))
                tr.rotation_euler = (q * 6 * sp, q * 4, q * 5)
            BO["mirar"](1, -0.4); BO["boca"].scale = (1, 0.5, 1.6) if k > 0.35 else (1, 0.35, 0.6)
            cam.location = (0.9, -5.8, 0.7); cam.data.lens = 34; mirar(cam, (0.8, 0, 0.45))
        if i == 8:
            sonrisa = k < 0.55
            BO["boca"].scale = (1.3, 0.5, 0.5) if sonrisa else (1, 0.5, 1.2); BO["mirar"](0, 0 if sonrisa else 1)
            if k > 0.5:
                ver(anz, True); anz.location = (0.75, -0.7, 7.5 - 5.2 * e_out((k - 0.5) / 0.35)); anz.scale = (1.6, 1.6, 1.6); anz.rotation_euler.z = 0.3 * math.sin(t * 2)
            up = e_io((k - 0.55) / 0.35)
            cam.location = (0.2, -3.6, 1.55 + 0.3 * up); cam.data.lens = 42 - 10 * up; mirar(cam, (0.1, 0, 1.45 + 1.6 * up))
    sc.render.filepath = os.path.join(OUTF, f"f_{f:04d}.jpg"); bpy.ops.render.render(write_still=True)

NF = int(round(TOTAL * FPS)) + 1
for f in range(A, min(B, NF - 1) + 1):
    cuadro(f); print("Saved", f, flush=True)
