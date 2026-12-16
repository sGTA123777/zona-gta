# Video 2: "¿Para qué es el hoyito de la tapa?" con personaje profesional Rain (Blender Studio, CC-BY) + Poly Haven (CC0).
# Tiempos de cada plano = frases de la voz (out/tiempos.json). Variables: A,B,W,H,SAMPLES,FRAMES,OUT,ASSETS.
import bpy, math, os, json
from mathutils import Vector
AS = os.environ.get("ASSETS", "assets/"); OUT = os.environ.get("OUT", "frames"); os.makedirs(OUT, exist_ok=True)
FPS = 24; RES = (int(os.environ.get("W", 720)), int(os.environ.get("H", 1280)))
T = json.load(open(os.environ.get("TIEMPOS", "out/tiempos.json"))); I = T["inicios"] + [T["total"]]
F = lambda s: int(round(s * FPS)); tp = lambda p, x: I[p] + (I[p + 1] - I[p]) * x
R = math.radians
bpy.ops.wm.open_mainfile(filepath=AS + "rain.blend")
S = bpy.context.scene; S.render.fps = FPS
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = int(os.environ.get("SAMPLES", 32)); S.cycles.use_denoising = True
S.render.use_persistent_data = True; S.render.resolution_x, S.render.resolution_y = RES; S.render.resolution_percentage = 100
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35
S.view_settings.view_transform = "AgX"
try: S.view_settings.look = "AgX - Punchy"
except: pass
RIG = bpy.data.objects["RIG-rain"]; P = RIG.pose.bones
P["Properties_IKFK"]["ik_arm_left"] = 0.0; P["Properties_IKFK"]["ik_arm_right"] = 0.0
for b in P:
    if b.rotation_mode == "QUATERNION": b.rotation_mode = "XYZ"
rain_objs = [o for o in S.objects if o.name.startswith("GEO-rain")]

# ---------- mundo: HDRI de lugar real ----------
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; nt = W.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.abspath(AS + "ph/school_hall.hdr"))
mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0])
mp.inputs["Rotation"].default_value[2] = R(200)
bg = nt.nodes["Background"]; bg.inputs[1].default_value = 1.0

def mat(name, color, rough=0.4, sss=0.0, emit=None, coat=0.0, estr=5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    if sss: b.inputs["Subsurface Weight"].default_value = sss
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    return m
def add(kind, **kw):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(**kw); o = bpy.context.active_object
    for p in o.data.polygons: p.use_smooth = True
    return o
def cutter(o): o.hide_render = True; o.hide_viewport = True; o["cutter"] = 1; return o
def hijos(o): return [o] + [h for c in o.children for h in hijos(c)]
def key(o, f, **props):
    for k, v in props.items(): setattr(o, k, v); o.keyframe_insert(k, frame=f)
def vis(objs, f, show):
    for o in objs:
        if o.type == "MESH" and not o.get("cutter"): o.hide_render = not show; o.keyframe_insert("hide_render", frame=f)
def imp(name, loc, rot=0, s=1):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{AS}ph/{name}/{name}.gltf")
    new = [o for o in bpy.data.objects if o not in antes]; root = bpy.data.objects.new(name + "_root", None); S.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, R(rot)); root.scale = (s, s, s); return root

# ---------- tapa procedural (bonita y en corte) ----------
azul = mat("azul", (0.02, 0.18, 0.85), rough=0.2, coat=0.8)
def tapa(nombre, corte=False, esc=1.0):
    raiz = bpy.data.objects.new(nombre, None); S.collection.objects.link(raiz)
    c = add("cylinder", vertices=64, radius=0.55, depth=3.2); c.data.materials.append(azul); c.modifiers.new("b", "BEVEL").width = 0.05
    p = add("uv_sphere", segments=48, ring_count=24, radius=0.55, location=(0, 0, 1.6)); p.scale.z = 0.45; p.data.materials.append(azul)
    h = cutter(add("cylinder", vertices=32, radius=0.15, depth=2, location=(0, 0, 1.7)))
    i = cutter(add("cylinder", vertices=64, radius=0.44, depth=3.25, location=(0, 0, -0.1)))
    for o, cut in ((c, h), (p, h), (c, i), (p, i)):
        m = o.modifiers.new("x", "BOOLEAN"); m.object = cut; m.operation = "DIFFERENCE"
    cl = add("cube", location=(0, -0.66, 0.35)); cl.scale = (0.13, 0.06, 1.2); cl.data.materials.append(azul); cl.modifiers.new("b", "BEVEL").width = 0.04
    partes = [c, p, cl, h, i]
    if corte:
        caja = cutter(add("cube", location=(0, -2, 0))); caja.scale = (3, 2, 4)
        for o in (c, p, cl):
            m = o.modifiers.new("corte", "BOOLEAN"); m.object = caja; m.operation = "DIFFERENCE"
        partes.append(caja)
    for o in partes: o.parent = raiz
    raiz.scale = (esc,) * 3; return raiz

# ---------- set 1: pupitre con la tapa (macro) ----------
desk = imp("SchoolDesk_01", (6, 0, 0), 0)
libro = imp("binder_notebook", (6.15, 0.05, 0.0), 25)
tapa_m = tapa("tapa_macro", esc=0.012)
# altura de la mesa del pupitre
zs = [(o.matrix_world @ Vector(c)).z for o in hijos(desk) if o.type == "MESH" for c in o.bound_box]
bpy.context.view_layer.update()
zs = [(o.matrix_world @ Vector(c)).z for o in hijos(desk) if o.type == "MESH" for c in o.bound_box]
mesa = max(zs); libro.location.z = mesa
tapa_m.location = (5.92, -0.08, mesa + 0.0066); tapa_m.rotation_euler = (R(90), 0, R(25))  # acostada sobre la mesa
set_macro = hijos(desk) + hijos(libro) + hijos(tapa_m)

# ---------- set 2: rayos X de la garganta ----------
rosa = mat("garganta", (0.95, 0.28, 0.33), rough=0.35, sss=0.3); rosa_in = mat("garg_in", (0.45, 0.05, 0.09), rough=0.5)
X = Vector((-8, 0, 1.0))
garg = add("cylinder", vertices=96, radius=1.0, depth=12, location=X); garg.data.materials.append(rosa)
gi = cutter(add("cylinder", vertices=96, radius=0.72, depth=12.5, location=X))
m = garg.modifiers.new("hueco", "BOOLEAN"); m.object = gi; m.operation = "DIFFERENCE"
cg = cutter(add("cube", location=X + Vector((0, -2, 0)))); cg.scale = (3, 2, 7)
m = garg.modifiers.new("corte", "BOOLEAN"); m.object = cg; m.operation = "DIFFERENCE"
fondo_g = add("plane", size=40, location=X + Vector((0, 1.2, 0))); fondo_g.rotation_euler = (R(90), 0, 0); fondo_g.data.materials.append(rosa_in)
tapa_x = tapa("tapa_x", corte=True); tapa_x.location = X + Vector((0, 0, 7))
aire = []; mair = mat("aire", (0.4, 0.85, 1), emit=(0.35, 0.8, 1), estr=10)
for k in range(18):
    a = add("uv_sphere", radius=0.1, location=X + Vector((0, 0, -9))); a.data.materials.append(mair); aire.append(a)
set_x = [garg, fondo_g, *hijos(tapa_x), *aire]

# ---------- tapa flotando junto a Rain (plano 5) ----------
tapa_f = tapa("tapa_flota", esc=0.09); tapa_f.location = (-0.62, -0.35, 1.35)
glow = add("uv_sphere", radius=0.3, location=(0, 0, 0)); glow.data.materials.append(mat("glow", (1, 0.9, 0.5), emit=(1, 0.85, 0.4), estr=3)); glow.parent = tapa_f; glow.location = (0, 0, 0); glow.scale = (0.001,) * 3
set_flota = hijos(tapa_f)

# ---------- luces de estudio para Rain ----------
foco = bpy.data.objects.new("foco", None); S.collection.objects.link(foco); foco.location = (0, 0, 1.3)
def luz(t, loc, e, col, size):
    l = bpy.data.objects.new(t, bpy.data.lights.new(t, "AREA")); S.collection.objects.link(l)
    l.data.energy = e; l.data.color = col; l.data.size = size; l.location = loc
    c = l.constraints.new("TRACK_TO"); c.target = foco; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
luz("key", (-2.2, -2.6, 2.6), 260, (1, 0.93, 0.85), 1.5); luz("rim", (1.6, 2.0, 2.4), 420, (1, 0.85, 0.65), 1.0); luz("fill", (2.4, -2.0, 1.4), 90, (0.75, 0.85, 1), 2)
luzx = bpy.data.objects.new("luzx", bpy.data.lights.new("luzx", "AREA")); S.collection.objects.link(luzx); luzx.data.energy = 1500; luzx.data.size = 4
luzx.location = X + Vector((-2, -6, 3)); luzx.rotation_euler = (R(60), 0, R(-20))

# ---------- Rain: poses y caras ----------
def k_rot(b, f, v): P[b].rotation_euler = v; P[b].keyframe_insert("rotation_euler", frame=f)
def k_loc(b, f, v): P[b].location = v; P[b].keyframe_insert("location", frame=f)
def pose(f, head=(0, 0, 0), chest=(0, 0, 0), armR=None, foreR=None, armL=None, foreL=None):
    k_rot("FK-Head", f, tuple(R(a) for a in head)); k_rot("FK-Chest", f, tuple(R(a) for a in chest))
    k_rot("FK-Upperarm.R", f, tuple(R(a) for a in (armR or (0, 0, 70)))); k_rot("FK-Forearm.R", f, tuple(R(a) for a in (foreR or (30, 0, 0))))
    k_rot("FK-Upperarm.L", f, tuple(R(a) for a in (armL or (0, 0, -78)))); k_rot("FK-Forearm.L", f, tuple(R(a) for a in (foreL or (30, 0, 0))))
def cara(f, sonrisa=0.0, cejas=0.0, boca=0.0, guino=False):
    # sonrisa 0-1; cejas: + arriba, - enojo; boca 0-1 abierta
    k_loc("ACT-Lips_Corner.L", f, (0.012 * sonrisa, 0.028 * sonrisa, 0.012 * sonrisa)); k_loc("ACT-Lips_Corner.R", f, (-0.012 * sonrisa, 0.028 * sonrisa, 0.012 * sonrisa))
    k_loc("MSTR-Eyebrow.L", f, (0, 0, -0.02 * cejas)); k_loc("MSTR-Eyebrow.R", f, (0, 0, -0.02 * cejas))
    k_rot("MSTR-Jaw", f, (0.38 * boca, 0, 0))
    k_loc("ACT-Eyelid_Upper.L", f, (0, -0.02 if guino else 0, 0))
def parpadeo(t):
    for l in "LR":
        k_loc(f"ACT-Eyelid_Upper.{l}", F(t) - 2, (0, 0, 0)); k_loc(f"ACT-Eyelid_Upper.{l}", F(t), (0, -0.02, 0)); k_loc(f"ACT-Eyelid_Upper.{l}", F(t) + 2, (0, 0, 0))
for l in "LR": k_loc(f"ACT-Eyelid_Upper.{l}", 0, (0, 0, 0))

# ---------- cámara ----------
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); S.collection.objects.link(cam); S.camera = cam
cd.dof.use_dof = True; mira = bpy.data.objects.new("mira", None); S.collection.objects.link(mira); cd.dof.focus_object = mira
c = cam.constraints.new("TRACK_TO"); c.target = mira; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
def toma(t, loc, look, lens=40, f=2.8):
    key(cam, F(t), location=Vector(loc)); key(mira, F(t), location=Vector(look)); cd.lens = lens; cd.keyframe_insert("lens", frame=F(t))
    cd.dof.aperture_fstop = f; cd.dof.keyframe_insert("aperture_fstop", frame=F(t))

# visibilidad por plano: 0 macro | 1,2 Rain | 3,4 rayos X | 5,6 Rain
vis(set_macro, 0, True); vis(set_x + set_flota + rain_objs, 0, False)
vis(set_macro, F(I[1]), False); vis(rain_objs, F(I[1]), True)
vis(rain_objs, F(I[3]), False); vis(set_x, F(I[3]), True)
vis(set_x, F(I[5]), False); vis(rain_objs + set_flota, F(I[5]), True); vis(set_flota, F(I[6]), False)

# Plano 0: macro del pupitre, la cámara se mete al hoyito
mz = tapa_m.location
bpy.context.view_layer.update()
punta = tapa_m.matrix_world @ Vector((0, 0, 1.75)); eje = (tapa_m.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
toma(0, (5.72, -0.36, mesa + 0.07), (5.92, -0.08, mesa + 0.006), 60, 2.2)
fin = punta + eje * 0.09 + Vector((0, 0, 0.035))
toma(tp(0, 0.97), tuple(fin), tuple(punta), 70, 2.8)
# Plano 1: Rain, sonrisita de "ya sé", mano explicando
toma(I[1], (0.35, -2.4, 1.4), (0, 0, 1.3), 58, 2.8); toma(I[2] - 0.04, (0.15, -2.1, 1.42), (0, 0, 1.33), 60, 2.8)
pose(F(I[1]), head=(0, 4, -6)); cara(F(I[1]), sonrisa=0.4)
pose(F(tp(1, 0.3)), head=(-3, 8, -10), armR=(0, 40, 40), foreR=(110, 0, 0)); cara(F(tp(1, 0.3)), sonrisa=0.9, cejas=0.6)
pose(F(tp(1, 0.75)), head=(4, -6, -8), armR=(0, 40, 40), foreR=(110, 0, 0)); cara(F(tp(1, 0.75)), sonrisa=0.8, cejas=0.3)
parpadeo(tp(1, 0.55))
# Plano 2: "Pues no..." la cara cambia: serio y luego sorpresa (acercamiento)
toma(I[2], (0.05, -1.25, 1.55), (0, 0, 1.5), 50, 2.2); toma(I[3] - 0.04, (0.0, -0.95, 1.53), (0, 0, 1.5), 55, 2.0)
pose(F(I[2]), head=(0, 0, 0)); cara(F(I[2]), sonrisa=0.0, cejas=-0.8)
pose(F(tp(2, 0.45)), head=(-4, 0, 0)); cara(F(tp(2, 0.45)), sonrisa=0.0, cejas=-1.0)
pose(F(tp(2, 0.6)), head=(-8, 0, 0), chest=(-4, 0, 0)); cara(F(tp(2, 0.6)), cejas=1.2, boca=1.0)
cara(F(I[3]) - 1, cejas=1.2, boca=0.9)
# Plano 3-4: rayos X, la tapa cae y se atora; el aire pasa por el hoyito
toma(I[3], tuple(X + Vector((2.4, -7.2, -0.6))), tuple(X + Vector((0, 0, 0.3))), 40, 5)
toma(I[5] - 0.04, tuple(X + Vector((-1.4, -5.6, 1.6))), tuple(X + Vector((0, 0, 1.2))), 42, 5)
key(tapa_x, F(I[3]), location=X + Vector((0, 0, 7))); key(tapa_x, F(tp(3, 0.45)), location=X + Vector((0, 0, -0.2)))
key(tapa_x, F(tp(3, 0.55)), location=X + Vector((0, 0, 0.25))); key(tapa_x, F(tp(3, 0.65)), location=X)
n = len(aire)
for k, a in enumerate(aire):
    t0 = I[4] + (I[5] - I[4]) * 0.8 * k / n; ang = k * 2.4
    key(a, F(I[3]), location=X + Vector((0, 0, -9)))
    key(a, F(t0), location=X + Vector((0.35 * math.sin(ang), 0.1 + 0.25 * math.cos(ang), -4.5)))
    key(a, F(t0 + 0.7), location=X + Vector((0.12 * math.sin(ang), 0.15, -0.8)))
    key(a, F(t0 + 1.1), location=X + Vector((0, 0.1, 1.9)))
    key(a, F(t0 + 1.7), location=X + Vector((0.4 * math.sin(ang * 2), 0.2, 4.8)))
# Plano 5: Rain explica la norma, señala la tapa flotando
toma(I[5], (0.3, -2.6, 1.38), (-0.25, 0, 1.3), 48, 3.2); toma(I[6] - 0.04, (0.15, -2.3, 1.4), (-0.3, 0, 1.33), 50, 3.2)
pose(F(I[5]), head=(0, -4, 12), armR=(0, 0, 60), foreR=(0, 0, -100)); cara(F(I[5]), sonrisa=0.5, cejas=0.5, boca=0)
pose(F(tp(5, 0.5)), head=(6, -4, 14), armR=(0, 0, 62), foreR=(0, 0, -95)); cara(F(tp(5, 0.5)), sonrisa=0.6, cejas=0.8)
pose(F(tp(5, 0.9)), head=(-2, 0, 6), armR=(0, 0, 60), foreR=(0, 0, -100))
key(tapa_f, F(I[5]), rotation_euler=(R(-15), 0, 0)); key(tapa_f, F(I[6]), rotation_euler=(R(-15), 0, R(260)))
key(glow, F(I[5]), scale=Vector((0.001,) * 3)); key(glow, F(tp(5, 0.3)), scale=Vector((1.6,) * 3))
parpadeo(tp(5, 0.7))
# Plano 6: cierre: sonrisa y guiño a cámara
toma(I[6], (0, -1.9, 1.48), (0, 0, 1.42), 55, 2.4); toma(I[7], (0, -1.15, 1.52), (0, 0, 1.48), 50, 2.2)
pose(F(I[6]), head=(2, 0, 0), armR=(0, 0, 70)); cara(F(I[6]), sonrisa=0.6, cejas=0.4)
pose(F(tp(6, 0.55)), head=(-2, 6, 0)); cara(F(tp(6, 0.55)), sonrisa=1.0, cejas=0.8)
cara(F(tp(6, 0.85)), sonrisa=1.0, cejas=0.6, guino=True); cara(F(tp(6, 0.85)) + 6, sonrisa=1.0, cejas=0.6, guino=False)
parpadeo(tp(6, 0.3))
# respiración: pecho sube y baja suave en todo el video (encima de las poses)
# curvas suaves; cortes secos
cortes = {F(x) for x in I[1:-1]}
def curvas(a):
    try: return list(a.fcurves)
    except AttributeError: return [c for l in a.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]
for a in bpy.data.actions:
    for cu in curvas(a):
        ks = cu.keyframe_points
        for j, k in enumerate(ks):
            k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
            if j + 1 < len(ks) and (int(round(ks[j + 1].co.x)) in cortes or ks[j + 1].co.x - k.co.x <= 1.01): k.interpolation = "CONSTANT"
S.frame_start = 0; S.frame_end = F(I[-1])
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93
fr = os.environ.get("FRAMES")
if fr:
    for f in [int(x) for x in fr.split(",")]:
        S.frame_set(f); S.render.filepath = f"{OUT}/still_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
else:
    S.frame_start = int(os.environ.get("A", 0)); S.frame_end = min(int(os.environ.get("B", S.frame_end)), S.frame_end)
    S.render.filepath = OUT + "/f_"; bpy.ops.render.render(animation=True)
