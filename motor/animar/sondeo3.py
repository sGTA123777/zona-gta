# Sondeo 3: carga el rig profesional "Rain" (Blender Studio, CC-BY) con bpy, lista controles y renderiza una prueba con HDRI de Poly Haven.
import bpy, requests, os, zipfile, math
H = {"User-Agent": "Mozilla/5.0"}; os.makedirs("out", exist_ok=True); os.makedirs("assets", exist_ok=True)
def baja(url, path):
    if not os.path.exists(path):
        r = requests.get(url, headers=H, timeout=600); r.raise_for_status(); open(path, "wb").write(r.content)
    print("bajado", path, os.path.getsize(path), flush=True); return path
rain = baja("https://studio.blender.org/download-source/files/ec/a3/eca33a5611bd4ac174e6e03c4e5f4c7d-4.blend", "assets/rain.blend")
hdr = requests.get("https://api.polyhaven.com/files/studio_small_09", headers=H).json()["hdri"]["2k"]["hdr"]["url"]
baja(hdr, "assets/studio.hdr")
bpy.ops.wm.open_mainfile(filepath=rain)
S = bpy.context.scene
print("ESCENAS", [s.name for s in bpy.data.scenes], "COLECCIONES", [c.name for c in bpy.data.collections][:40])
print("OBJETOS", [(o.name, o.type) for o in S.objects][:80])
for a in [o for o in bpy.data.objects if o.type == "ARMATURE"]:
    print("ARMATURE", a.name, len(a.pose.bones))
    nombres = [b.name for b in a.pose.bones]
    for k in ["head", "neck", "eye", "lid", "brow", "jaw", "mouth", "lip", "smile", "torso", "chest", "hand_ik", "arm", "upper_arm", "forearm", "root", "hips", "spine", "finger", "face", "emo", "expression"]:
        print("  ", k, [n for n in nombres if k in n.lower()][:25])
    print("PROPS", [k for k in a.pose.bones[0].keys()][:20], [ (b.name, list(b.keys())[:6]) for b in a.pose.bones if len(b.keys())>0][:15])
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.shape_keys: print("SHAPEKEYS", o.name, [k.name for k in o.data.shape_keys.key_blocks][:40])
print("ACCIONES", [a.name for a in bpy.data.actions][:60])
print("TEXTOS", [t.name for t in bpy.data.texts])
# render de prueba
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 32; S.cycles.use_denoising = True
S.render.resolution_x, S.render.resolution_y = 720, 1280; S.render.resolution_percentage = 100
w = S.world or bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.abspath("assets/studio.hdr"))
nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0])
cam = bpy.data.objects.new("camP", bpy.data.cameras.new("camP")); S.collection.objects.link(cam); S.camera = cam
cam.data.lens = 50
# encuadre: busca la altura del personaje
import mathutils
zs = [ (o.matrix_world @ mathutils.Vector(c)).z for o in S.objects if o.type=="MESH" and not o.hide_render for c in o.bound_box]
zmax = max(zs) if zs else 1.7; print("ALTURA", min(zs) if zs else 0, zmax)
for nombre, loc, mira in [("cuerpo", (0, -4.2, zmax*0.55), (0, 0, zmax*0.5)), ("cara", (0, -1.1, zmax*0.92), (0, 0, zmax*0.9))]:
    cam.location = loc; d = mathutils.Vector(mira) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    S.render.filepath = f"out/rain_{nombre}.jpg"; S.render.image_settings.file_format = "JPEG"
    bpy.ops.render.render(write_still=True); print("render", nombre, flush=True)
