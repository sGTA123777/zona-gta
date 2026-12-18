# Marca del canal "Will It Hold?": cadena de acero 3D con un eslabón que se está abriendo. Salida: out/icono.png, out/banner_cadena.png (fondo transparente)
import bpy, math, os
from mathutils import Vector
OUT = os.path.abspath("out"); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 160; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.85, 0.9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
acero = bpy.data.materials.new("acero"); acero.use_nodes = True; b = acero.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.78, 0.8, 0.83, 1); b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = 0.28
verde = bpy.data.materials.new("verde"); verde.use_nodes = True; b = verde.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.12, 0.75, 0.05, 1); b.inputs["Roughness"].default_value = 0.35; b.inputs["Metallic"].default_value = 0.3
def eslabon(c, rot, m, abierto=0.0):
    # eslabón ovalado: curva tipo estadio con tubo redondo; "abierto" separa un hueco en un lado
    cu = bpy.data.curves.new("e", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.11; cu.bevel_resolution = 8; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); P = []
    L, R = 0.45, 0.32
    for k in range(64):
        t = k / 64 * 2 * math.pi
        if abierto and abs(t - math.pi / 2) < abierto: continue
        x = R * math.cos(t); y = (L if math.sin(t) > 0 else -L) * 1.0 + R * math.sin(t)
        P.append((x, y, 0))
    if abierto:   # que el hueco quede al final y al inicio de la curva
        i = next(k for k in range(1, len(P)) if (Vector(P[k]) - Vector(P[k - 1])).length > 0.1); P = P[i:] + P[:i]
    sp.points.add(len(P) - 1)
    for k, p in enumerate(P): sp.points[k].co = (*p, 1)
    sp.use_cyclic_u = not abierto
    o = bpy.data.objects.new("eslabon", cu); sc.collection.objects.link(o); o.data.materials.append(m); o.location = c; o.rotation_euler = rot; return o
def cadena(n, abre, paso=1.12):
    objs = []
    for k in range(n):
        objs.append(eslabon((0, k * paso - (n - 1) * paso / 2, 0), (0, math.pi / 2 if k % 2 else 0, 0), verde if k == abre else acero, 0.32 if k == abre else 0))
    return objs
bpy.ops.object.light_add(type='AREA', location=(3, -3, 5)); l = bpy.context.object; l.data.size = 4; l.data.energy = 900; l.rotation_euler = (Vector((0, 0, 0)) - l.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(-4, 2, 2)); l2 = bpy.context.object; l2.data.size = 3; l2.data.energy = 400; l2.data.color = (0.8, 0.9, 1); l2.rotation_euler = (Vector((0, 0, 0)) - l2.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
# ícono: 3 eslabones en diagonal, el del medio verde y abriéndose
C = cadena(3, 1)
for o in C: o.rotation_euler.z += math.radians(-40)
par = bpy.data.objects.new("par", None); sc.collection.objects.link(par)
for o in C: o.parent = par
par.rotation_euler = (0, 0, math.radians(-40)); par.rotation_euler = (math.radians(0), 0, math.radians(35))
sc.render.resolution_x = sc.render.resolution_y = 1000
cam.location = (2.2, -6.5, 3.6); cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 50
sc.render.filepath = os.path.join(OUT, "icono.png"); bpy.ops.render.render(write_still=True)
for o in C: bpy.data.objects.remove(o)
# banner: cadena larga horizontal, eslabón verde abriéndose al centro
C = cadena(15, 7); par2 = bpy.data.objects.new("par2", None); sc.collection.objects.link(par2)
for o in C: o.parent = par2
par2.rotation_euler = (0, 0, math.radians(90))
sc.render.resolution_x, sc.render.resolution_y = 2560, 600
cam.location = (0, -9.5, 2.2); cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 40
sc.render.filepath = os.path.join(OUT, "banner_cadena.png"); bpy.ops.render.render(write_still=True)
