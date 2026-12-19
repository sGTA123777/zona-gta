# Marca "Professor Bolts / Profe Tuercas": tornillo hexagonal de acero con lentes redondos de profesor y una tuerca verde.
# Salida: out/bolts_icono.png y out/bolts_banner.png (fondo transparente). Uso: python marca_bolts.py
import bpy, math, os
from mathutils import Vector
OUT = os.path.abspath("out"); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(os.environ.get("SAMPLES", 96))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.8, 0.88, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
def mat(n, col, met=0.0, rou=0.4):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rou; return m
acero = mat("acero", (0.8, 0.82, 0.85), 1, 0.25); verde = mat("verde", (0.03, 0.38, 0.01), 0.0, 0.35)
negro = mat("negro", (0.02, 0.02, 0.02), 0.2, 0.3); vidrio = mat("vidrio", (0.9, 0.95, 1.0), 0, 0.05)
vb = vidrio.node_tree.nodes["Principled BSDF"]; vb.inputs["Transmission Weight"].default_value = 1.0
blanco = mat("blanco", (0.95, 0.95, 0.95), 0, 0.3)
def obj(): return bpy.context.object
# cabeza hexagonal con bisel
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.66, depth=0.55, location=(0, 0, 1.6)); cab = obj(); cab.rotation_euler.z = math.pi / 6   # una cara plana al frente
b = cab.modifiers.new("b", "BEVEL"); b.width = 0.05; b.segments = 4; cab.data.materials.append(acero); bpy.ops.object.shade_smooth()
# vástago con rosca (anillos inclinados)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.3, depth=1.7, location=(0, 0, 0.5)); vas = obj(); vas.data.materials.append(acero); bpy.ops.object.shade_smooth()
for k in range(26):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.035, major_segments=48, minor_segments=8, location=(0, 0, -0.25 + k * 0.058))
    t = obj(); t.rotation_euler = (math.radians(3), 0, 0); t.data.materials.append(acero); bpy.ops.object.shade_smooth()
# tuerca verde a media altura
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.5, depth=0.3, location=(0, 0, 0.35)); tu = obj(); tu.rotation_euler.z = math.pi / 6
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.31, depth=0.5, location=(0, 0, 0.35)); h = obj()
m = tu.modifiers.new("h", "BOOLEAN"); m.object = h; m.operation = 'DIFFERENCE'; bpy.context.view_layer.objects.active = tu; bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(h)
b = tu.modifiers.new("b", "BEVEL"); b.width = 0.04; b.segments = 3; tu.data.materials.clear(); tu.data.materials.append(verde); bpy.ops.object.shade_smooth()
# cara en el frente de la cabeza: lentes redondos (aros negros + vidrio), ojos y bigote de profesor
Y = -0.575
for sx in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.03, location=(sx * 0.22, Y - 0.03, 1.6)); a = obj(); a.rotation_euler = (math.pi / 2, 0, 0); a.data.materials.append(negro)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.01, location=(sx * 0.22, Y - 0.03, 1.6)); g = obj(); g.rotation_euler = (math.pi / 2, 0, 0); g.data.materials.append(vidrio)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(sx * 0.2, Y + 0.02, 1.6)); e = obj(); e.scale.y = 0.4; e.data.materials.append(blanco)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(sx * 0.2 + 0.01, Y - 0.005, 1.59)); p = obj(); p.scale.y = 0.4; p.data.materials.append(negro)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.5, location=(sx * 0.48, Y + 0.25, 1.62)); pa = obj(); pa.rotation_euler = (math.pi / 2, 0, 0); pa.data.materials.append(negro)
bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.13, location=(0, Y - 0.03, 1.62)); pu = obj(); pu.rotation_euler = (0, math.pi / 2, 0); pu.data.materials.append(negro)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(0, Y - 0.005, 1.43)); bi = obj(); bi.scale = (2.0, 0.45, 0.6); bi.data.materials.append(negro); bpy.ops.object.shade_smooth()
# luces y cámara
for loc, en, col in (((3, -4, 5), 1100, (1, 0.97, 0.92)), ((-4, -1, 2), 450, (0.8, 0.9, 1)), ((0, 3, 3), 600, (1, 1, 1))):
    bpy.ops.object.light_add(type='AREA', location=loc); l = obj(); l.data.size = 3.5; l.data.energy = en; l.data.color = col
    l.rotation_euler = (Vector((0, 0, 0.8)) - l.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(); cam = obj(); sc.camera = cam
def foto(nombre, rx, ry, loc, mira, lente):
    sc.render.resolution_x, sc.render.resolution_y = rx, ry; cam.location = loc; cam.data.lens = lente
    cam.rotation_euler = (Vector(mira) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, nombre); bpy.ops.render.render(write_still=True)
R = int(os.environ.get("RES", 1000))
foto("bolts_icono.png", R, R, (1.1, -5.4, 2.2), (0, 0, 0.95), 50)
foto("bolts_banner.png", R, R, (1.8, -5.8, 1.5), (0, 0, 0.85), 45)
