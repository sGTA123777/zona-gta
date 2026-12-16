# Escena 3D del Short de prueba "¿Para qué es el hoyito de la tapa?" — Blender (bpy) por código, Cycles CPU.
# Tiempos de cada plano salen de out/tiempos.json (duración real de cada frase de la voz).
# Variables: A,B = rango de cuadros; W,H; SAMPLES; FRAMES=lista para fotos sueltas; OUT carpeta.
import bpy, math, os, json
from mathutils import Vector
OUT = os.environ.get("OUT", "frames"); os.makedirs(OUT, exist_ok=True)
FPS = 24; RES = (int(os.environ.get("W", 720)), int(os.environ.get("H", 1280)))
T = json.load(open(os.environ.get("TIEMPOS", "out/tiempos.json")))  # {"inicios":[...], "total":s}
I = T["inicios"] + [T["total"]]
F = lambda s: int(round(s * FPS))
def tp(p, x): return I[p] + (I[p + 1] - I[p]) * x  # momento x (0-1) dentro del plano p

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.fps = FPS
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = int(os.environ.get("SAMPLES", 24))
S.cycles.use_denoising = True; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y = RES
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.4
S.view_settings.view_transform = "Standard"
S.view_settings.look = "None"; S.view_settings.exposure = -0.75

def mat(name, color, rough=0.4, sss=0.0, emit=None, metal=0.0, coat=0.0, estr=4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (0.3, 0.15, 0.1)
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    return m
def obj(o, m=None, sub=2):
    if m: o.data.materials.append(m)
    if o.type == "MESH":
        for p in o.data.polygons: p.use_smooth = True
        if sub: s = o.modifiers.new("s", "SUBSURF"); s.levels = 1; s.render_levels = sub
    return o
def add(kind, **kw):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(**kw); return bpy.context.active_object
def key(o, f, **props):
    for k, v in props.items(): setattr(o, k, v); o.keyframe_insert(k, frame=f)
def vis(objs, f, show):
    for o in objs:
        if o.type in ("MESH",) and not o.get("cutter"): o.hide_render = not show; o.keyframe_insert("hide_render", frame=f)
def hijos(o): return [o] + [h for c in o.children for h in hijos(c)]

# ---------- Estudio ----------
fondo = add("plane", size=80, location=(0, 14, 10)); fondo.rotation_euler = (math.radians(90), 0, 0)
piso = add("plane", size=80, location=(0, 0, -2))
obj(fondo, mat("fondo", (1.0, 0.62, 0.22), rough=0.9), 0); obj(piso, mat("piso", (1.0, 0.7, 0.35), rough=0.6), 0)
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (1, 0.8, 0.55, 1); W.node_tree.nodes["Background"].inputs[1].default_value = 0.5
foco = bpy.data.objects.new("foco", None); S.collection.objects.link(foco); foco.location = (0, 0, 0.5)
def luz(t, loc, e, col=(1, 1, 1), size=3):
    l = bpy.data.objects.new(t, bpy.data.lights.new(t, "AREA")); S.collection.objects.link(l)
    l.data.energy = e; l.data.color = col; l.data.size = size; l.location = loc
    c = l.constraints.new("TRACK_TO"); c.target = foco; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
luz("key", (-5, -6, 7), 2000, (1, 0.95, 0.88), 4); luz("fill", (6, -5, 3), 600, (0.7, 0.82, 1), 5); luz("rim", (2, 6, 6), 2200, (1, 0.9, 0.75), 2)

# ---------- Tapa (procedural, con corte para rayos X) ----------
azul = mat("azul", (0.02, 0.2, 0.9), rough=0.22, coat=0.7)
def hacer_tapa(nombre, corte=False):
    raiz = bpy.data.objects.new(nombre, None); S.collection.objects.link(raiz)
    c = add("cylinder", vertices=64, radius=0.55, depth=3.2); obj(c, azul, 0)
    c.modifiers.new("b", "BEVEL").width = 0.06
    p = add("uv_sphere", segments=48, ring_count=24, radius=0.55, location=(0, 0, 1.6)); p.scale.z = 0.45; obj(p, azul, 0)
    h = add("cylinder", vertices=32, radius=0.15, depth=2, location=(0, 0, 1.7)); h.hide_render = True; h.hide_viewport = True; h["cutter"] = 1
    i = add("cylinder", vertices=64, radius=0.44, depth=3.25, location=(0, 0, -0.1)); i.hide_render = True; i.hide_viewport = True; i["cutter"] = 1
    for o, cut in ((c, h), (p, h), (c, i), (p, i)):
        b = o.modifiers.new("x", "BOOLEAN"); b.object = cut; b.operation = "DIFFERENCE"
    cl = add("cube", location=(0, -0.66, 0.35)); cl.scale = (0.13, 0.06, 1.2); obj(cl, azul, 0); cl.modifiers.new("b", "BEVEL").width = 0.04
    partes = [c, p, cl, h, i]
    if corte:
        caja = add("cube", location=(0, -2, 0)); caja.scale = (3, 2, 4); caja.hide_render = True; caja.hide_viewport = True; caja["cutter"] = 1
        for o in (c, p, cl):
            b = o.modifiers.new("corte", "BOOLEAN"); b.object = caja; b.operation = "DIFFERENCE"
        partes.append(caja)
    for o in partes: o.parent = raiz
    return raiz
tapa = hacer_tapa("tapa")
glb = os.environ.get("GLB", "out/tapa.glb")
if os.path.exists(glb):  # objeto hecho con IA (Gemini/FLUX -> TRELLIS.2): reemplaza la tapa bonita
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glb)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    raiz_ia = bpy.data.objects.new("tapa_ia", None); S.collection.objects.link(raiz_ia)
    mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
    for o in nuevos:
        if o.type == "MESH":
            for v in o.bound_box:
                w = o.matrix_world @ Vector(v); mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
    for o in nuevos:
        if o.parent is None: o.parent = raiz_ia
    alto = max(maxs - mins); esc = 3.6 / alto; centro = (mins + maxs) / 2
    for o in raiz_ia.children: o.location = (o.location - centro) * 1
    raiz_ia.scale = (esc,) * 3
    for o in hijos(tapa): o.hide_render = True
    tapa_beauty = raiz_ia
else:
    tapa_beauty = tapa
tapa_x = hacer_tapa("tapa_x", corte=True)

# ---------- Tito ----------
piel = mat("piel", (1.0, 0.35, 0.08), rough=0.45, sss=0.2)
blanco = mat("blanco", (0.95, 0.95, 0.95), rough=0.12, coat=1); negro = mat("negro", (0.01, 0.01, 0.015), rough=0.05, coat=1)
tito = bpy.data.objects.new("tito", None); S.collection.objects.link(tito)
cu = add("uv_sphere", segments=48, ring_count=24, radius=1.0, location=(0, 0, 1.0)); cu.scale.z = 1.08; obj(cu, piel, 1)
pupilas = []; parpados = []; partes_t = [cu]
for sx in (-1, 1):
    e = add("uv_sphere", radius=0.32, location=(0.34 * sx, -0.82, 1.35)); obj(e, blanco, 1)
    piv = bpy.data.objects.new("piv", None); S.collection.objects.link(piv); piv.location = (0.34 * sx, -0.82, 1.35)
    p = add("uv_sphere", radius=0.15, location=(0.34 * sx, -1.07, 1.35)); obj(p, negro, 1); p.parent = piv; p.location = (0, -0.25, 0)
    br = add("uv_sphere", radius=0.045, location=(0, 0, 0)); obj(br, mat("brillo", (1, 1, 1), emit=(1, 1, 1)), 0); br.parent = piv; br.location = (-0.05, -0.37, 0.07)
    pa = add("uv_sphere", radius=0.335, location=(0.34 * sx, -0.82, 1.35)); obj(pa, piel, 1)
    pa.scale = (0.001, 0.001, 0.001)  # abierto: pegado arriba
    pupilas.append(piv); parpados.append(pa); partes_t += [e, p, br, pa, piv]
ceja = []
for sx in (-1, 1):
    c = add("cube", location=(0.34 * sx, -0.86, 1.78)); c.scale = (0.17, 0.03, 0.035); obj(c, negro, 0); c.modifiers.new("b", "BEVEL").width = 0.02
    ceja.append(c); partes_t.append(c)
boca = add("torus", major_radius=0.16, minor_radius=0.035, location=(0, -0.95, 0.85)); boca.rotation_euler = (math.radians(75), 0, 0); obj(boca, negro, 1)
bocaO = add("uv_sphere", radius=0.13, location=(0, -0.97, 0.82)); bocaO.scale = (0.8, 0.3, 1); obj(bocaO, mat("bocaO", (0.15, 0.02, 0.03), rough=0.5), 1)
pies = [obj(add("uv_sphere", radius=0.28, location=(0.45 * sx, -0.25, 0.08)), piel, 1) for sx in (-1, 1)]
partes_t += [boca, bocaO, *pies]
for o in partes_t:
    if o.parent is None: o.parent = tito

def parpadeo(t):
    for pa in parpados:
        key(pa, F(t) - 2, scale=Vector((0.001, 0.001, 0.001))); key(pa, F(t) - 1, scale=Vector((1.02, 1.02, 0.35)))
        key(pa, F(t), scale=Vector((1.02, 1.02, 1.0))); key(pa, F(t) + 2, scale=Vector((1.02, 1.02, 0.35))); key(pa, F(t) + 3, scale=Vector((0.001, 0.001, 0.001)))
def mirar(t, rx, rz):
    for p in pupilas: key(p, F(t), rotation_euler=(math.radians(rx), 0, math.radians(rz)))
def cejas(t, alto, ang):
    for i, c in enumerate(ceja): key(c, F(t), location=Vector((c.location.x, c.location.y, alto)), rotation_euler=(0, math.radians(ang * (1 if i else -1)), 0))
def bocas(t, sorpresa):
    key(boca, F(t), scale=Vector((0.001, 0.001, 0.001)) if sorpresa else Vector((1, 1, 1)))
    key(bocaO, F(t), scale=Vector((0.8, 0.3, 1)) if sorpresa else Vector((0.001, 0.001, 0.001)))

# ---------- Garganta en corte ----------
rosa = mat("garganta", (0.95, 0.3, 0.35), rough=0.35, sss=0.3); rosa_in = mat("garg_in", (0.6, 0.08, 0.12), rough=0.5)
garg = add("cylinder", vertices=96, radius=1.0, depth=12, location=(0, 0, 0.6)); obj(garg, rosa, 0)
gi = add("cylinder", vertices=96, radius=0.72, depth=12.5, location=(0, 0, 0.6)); gi.hide_render = True; gi.hide_viewport = True; gi["cutter"] = 1
b = garg.modifiers.new("hueco", "BOOLEAN"); b.object = gi; b.operation = "DIFFERENCE"
cg = add("cube", location=(0, -2, 0.6)); cg.scale = (3, 2, 7); cg.hide_render = True; cg.hide_viewport = True; cg["cutter"] = 1
b = garg.modifiers.new("corte", "BOOLEAN"); b.object = cg; b.operation = "DIFFERENCE"
fondo_g = add("plane", size=30, location=(0, 1.2, 0.6)); fondo_g.rotation_euler = (math.radians(90), 0, 0); obj(fondo_g, rosa_in, 0)
aire = []; mair = mat("aire", (0.4, 0.85, 1), emit=(0.35, 0.8, 1), estr=8)
for i in range(16):
    a = add("uv_sphere", radius=0.11, location=(0, 0, -6)); obj(a, mair, 0); aire.append(a)
grupo_x = [garg, fondo_g, *hijos(tapa_x), *aire]

# ---------- Cámara ----------
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); S.collection.objects.link(cam); S.camera = cam
cd.lens = 45; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.0
mira = bpy.data.objects.new("mira", None); S.collection.objects.link(mira); cd.dof.focus_object = mira
c = cam.constraints.new("TRACK_TO"); c.target = mira; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"

beauty = hijos(tapa_beauty) if tapa_beauty is not tapa else hijos(tapa)
todo_t = hijos(tito)
# visibilidad por plano
vis(grupo_x, 0, False); vis(todo_t, 0, False); vis(beauty, 0, True)
vis(todo_t, F(tp(1, 0.08)), True)
vis(beauty + todo_t, F(I[2]), False); vis(grupo_x, F(I[2]), True)
vis(grupo_x, F(I[3]), False); vis(beauty + todo_t, F(I[3]), True)
for o in (fondo, piso): vis([o], 0, True); vis([o], F(I[2]), False); vis([o], F(I[3]), True)

# Plano 0: la tapa gira y la cámara se mete al hoyito
key(tapa_beauty, F(0), location=Vector((0, 0, 0.6)), rotation_euler=(math.radians(-18), 0, 0))
key(tapa_beauty, F(I[1]), rotation_euler=(math.radians(-18), 0, math.radians(160)))
key(cam, F(0), location=Vector((0.4, -9, 3.0))); key(mira, F(0), location=Vector((0, 0, 1.0)))
key(cam, F(tp(0, 0.95)), location=Vector((0, -3.0, 3.9))); key(mira, F(tp(0, 0.95)), location=Vector((0, 0.35, 2.15)))
# Plano 1: Tito entra brincando, ve la tapa, se espanta
key(cam, F(I[1]), location=Vector((-0.6, -8.8, 1.7))); key(mira, F(I[1]), location=Vector((0.9, 0, 0.7)))
key(cam, F(I[2]) - 1, location=Vector((0.8, -6.6, 1.4))); key(mira, F(I[2]) - 1, location=Vector((1.3, 0, 0.8)))
key(tapa_beauty, F(I[1]), location=Vector((-0.4, 0.3, 0.6)))
key(tito, F(I[1]), location=Vector((2.0, 0.4, -2.3)), rotation_euler=(0, 0, math.radians(-30)), scale=Vector((1, 1, 1)))
key(tito, F(tp(1, 0.15)), location=Vector((1.9, 0.3, 0.2)), scale=Vector((0.9, 0.9, 1.15)))
key(tito, F(tp(1, 0.22)), location=Vector((1.9, 0.3, -0.5)), scale=Vector((1.2, 1.2, 0.8)))
key(tito, F(tp(1, 0.28)), scale=Vector((1, 1, 1)), rotation_euler=(0, 0, math.radians(-30)))
key(tito, F(tp(1, 0.45)), rotation_euler=(0, math.radians(-12), math.radians(-40)))  # ladea la cabeza: "¿qué?"
mirar(tp(1, 0.1), 0, 0); mirar(tp(1, 0.3), -5, -35); cejas(tp(1, 0.3), 1.78, 0); cejas(tp(1, 0.45), 1.83, 12)
bocas(tp(1, 0.3), False); parpadeo(tp(1, 0.38))
key(tito, F(tp(1, 0.7)), rotation_euler=(0, math.radians(-12), math.radians(-40)), scale=Vector((1, 1, 1)))
key(tito, F(tp(1, 0.78)), rotation_euler=(0, 0, math.radians(-30)), scale=Vector((0.92, 0.92, 1.12)))  # "¡algo serio!"
mirar(tp(1, 0.72), 0, -35); mirar(tp(1, 0.8), 0, 0); cejas(tp(1, 0.78), 1.92, -8); bocas(tp(1, 0.78), True)
# Plano 2: rayos X en la garganta
key(tapa_x, F(I[2]), location=Vector((0, 0, 0.3)), rotation_euler=(0, 0, 0))
key(cam, F(I[2]), location=Vector((2.6, -7.5, 1.0))); key(mira, F(I[2]), location=Vector((0, 0, 0.5)))
key(cam, F(I[3]) - 1, location=Vector((-1.6, -6.2, 2.6))); key(mira, F(I[3]) - 1, location=Vector((0, 0, 1.4)))
n = len(aire); d = I[3] - I[2]
for i, a in enumerate(aire):
    t0 = I[2] + d * 0.25 + (d * 0.65) * i / n; ang = i * 2.4
    key(a, F(I[2]), location=Vector((0, 0, -7)))
    key(a, F(t0), location=Vector((0.35 * math.sin(ang), 0.1 + 0.25 * math.cos(ang), -4.5)))
    key(a, F(t0 + 0.7), location=Vector((0.15 * math.sin(ang), 0.15, -0.6)))
    key(a, F(t0 + 1.1), location=Vector((0, 0.1, 1.9)))
    key(a, F(t0 + 1.6), location=Vector((0.4 * math.sin(ang * 2), 0.2, 4.5)))
    key(a, F(t0 + 2.2), location=Vector((0.4 * math.sin(ang * 2), 0.2, 8)))
# Plano 3: Tito aliviado, brinca y mira a cámara
key(tapa_beauty, F(I[3]), location=Vector((-1.5, 0.8, 0.6)), rotation_euler=(0, math.radians(-12), math.radians(30)))
key(tito, F(I[3]), location=Vector((0.9, 0, -0.5)), rotation_euler=(0, 0, math.radians(-10)), scale=Vector((1, 1, 1)))
mirar(I[3], 0, 0); cejas(I[3], 1.8, 0); bocas(I[3], False)
for k, (x, z, sxy, sz) in enumerate([(0.1, -0.5, 1.2, 0.78), (0.2, 1.0, 0.9, 1.15), (0.3, 1.1, 1, 1), (0.4, -0.5, 1.18, 0.82), (0.47, -0.5, 1, 1)]):
    key(tito, F(tp(3, x)), location=Vector((0.9, 0, z)), scale=Vector((sxy, sxy, sz)))
key(tito, F(tp(3, 0.55)), rotation_euler=(0, 0, math.radians(-10))); key(tito, F(tp(3, 0.7)), rotation_euler=(0, 0, math.radians(8)))
parpadeo(tp(3, 0.6)); cejas(tp(3, 0.7), 1.86, 10)
key(cam, F(I[3]), location=Vector((0, -9.5, 1.8))); key(mira, F(I[3]), location=Vector((0, 0, 0.8)))
key(cam, F(I[4]), location=Vector((0.5, -6.0, 1.4))); key(mira, F(I[4]), location=Vector((0.6, 0, 0.9)))

# curvas suaves, pero cortes secos entre planos (CONSTANT en el cuadro del corte)
cortes = {F(I[1]), F(I[2]), F(I[3])}
def curvas(a):
    try: return list(a.fcurves)
    except AttributeError: return [c for l in a.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]
for a in bpy.data.actions:
    for c in curvas(a):
        ks = c.keyframe_points
        for j, k in enumerate(ks):
            k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
            if j + 1 < len(ks) and int(ks[j + 1].co.x) in cortes: k.interpolation = "CONSTANT"
            if j + 1 < len(ks) and int(ks[j + 1].co.x) - int(k.co.x) <= 1: k.interpolation = "CONSTANT"
S.frame_start = 0; S.frame_end = F(I[4]) + FPS // 2
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93
fr = os.environ.get("FRAMES")
if fr:
    for f in [int(x) for x in fr.split(",")]:
        S.frame_set(f); S.render.filepath = f"{OUT}/still_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
else:
    S.frame_start = int(os.environ.get("A", 0)); S.frame_end = min(int(os.environ.get("B", S.frame_end)), S.frame_end)
    S.render.filepath = OUT + "/f_"; bpy.ops.render.render(animation=True)
