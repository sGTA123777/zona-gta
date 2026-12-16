# Sondeo 5: prueba de controles del rig Rain (brazos FK, cara) con renders chicos
import bpy, os, math, mathutils, requests
exec(open("motor/animar/bajar_assets.py").read())
bpy.ops.wm.open_mainfile(filepath="assets/rain.blend")
S = bpy.context.scene; R = bpy.data.objects["RIG-rain"]; P = R.pose.bones
print("ACT", [b.name for b in P if b.name.startswith(("ACT-", "SK-")) or "Jaw" in b.name and not b.name.startswith(("DEF","TAN","AIM","N-","P-","BB-")) or "Mouth" in b.name or "Eye_Target" in b.name or "Eyes" in b.name][:80])
print("FK", [b.name for b in P if b.name.startswith(("FK-", "IK-")) and ("arm" in b.name.lower() or "Hand" in b.name or "Head" in b.name or "Neck" in b.name or "Chest" in b.name or "Spine" in b.name)][:60])
props = P["Properties_IKFK"]; props["ik_arm_left"] = 0.0; props["ik_arm_right"] = 0.0
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 12; S.cycles.use_denoising = True
S.render.resolution_x, S.render.resolution_y = 400, 400
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.abspath("assets/studio.hdr"))
nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0])
cam = bpy.data.objects.new("camP", bpy.data.cameras.new("camP")); S.collection.objects.link(cam); S.camera = cam
S.render.image_settings.file_format = "JPEG"
def shot(nombre, loc, mira, lens=50):
    cam.location = loc; cam.data.lens = lens; d = mathutils.Vector(mira) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update(); S.render.filepath = f"out/{nombre}.jpg"; bpy.ops.render.render(write_still=True); print("render", nombre, flush=True)
def reset():
    for b in P:
        b.location = (0,0,0); b.rotation_quaternion = (1,0,0,0); b.rotation_euler = (0,0,0); b.scale = (1,1,1)
for b in P: b.rotation_mode = b.rotation_mode
# brazos abajo
for lado, sgn in (("L", 1), ("R", -1)):
    b = P.get("FK-Upperarm." + lado)
    if b: b.rotation_mode = "XYZ"; b.rotation_euler = (0, 0, math.radians(-70 * sgn))
shot("brazos_z", (0, -4.2, 0.9), (0, 0, 0.85))
for lado, sgn in (("L", 1), ("R", -1)):
    b = P.get("FK-Upperarm." + lado); b.rotation_euler = (math.radians(-70 * sgn), 0, 0)
shot("brazos_x", (0, -4.2, 0.9), (0, 0, 0.85))
cara = ((0, -1.0, 1.48), (0, 0, 1.45), 60)
tests = [("Lips_up", "ACT-Lips_Corner.L", "location", (0, 0, 0.02)), ("Lips_out", "ACT-Lips_Corner.L", "location", (0.02, 0, 0)),
         ("Lid_down", "ACT-Eyelid_Upper.L", "location", (0, 0, -0.02)), ("Lid_y", "ACT-Eyelid_Upper.L", "location", (0, -0.02, 0))]
for n, bn, prop, val in tests:
    b = P.get(bn)
    if not b: print("NO", bn); continue
    old = getattr(b, prop)[:]; setattr(b, prop, val); shot(n, *cara); setattr(b, prop, old)
for bn in ["MSTR-Mouth", "MSTR-Jaw", "Jaw", "MSTR-Head_Lower"]:
    b = P.get(bn)
    if b:
        b.rotation_mode = "XYZ"; b.rotation_euler = (math.radians(15), 0, 0); shot("abre_" + bn, *cara); b.rotation_euler = (0, 0, 0)
