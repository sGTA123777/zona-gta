# Sondeo 4: cómo se maneja la cara y los brazos del rig Rain (drivers, propiedades IK/FK) + pose de prueba
import bpy, os, math, mathutils, requests
H = {"User-Agent": "Mozilla/5.0"}; os.makedirs("assets", exist_ok=True); os.makedirs("out", exist_ok=True)
def baja(url, path):
    if not os.path.exists(path):
        r = requests.get(url, headers=H, timeout=600); r.raise_for_status(); open(path, "wb").write(r.content)
    return path
baja("https://studio.blender.org/download-source/files/ec/a3/eca33a5611bd4ac174e6e03c4e5f4c7d-4.blend", "assets/rain.blend")
baja(requests.get("https://api.polyhaven.com/files/studio_small_09", headers=H).json()["hdri"]["2k"]["hdr"]["url"], "assets/studio.hdr")
bpy.ops.wm.open_mainfile(filepath="assets/rain.blend")
S = bpy.context.scene; R = bpy.data.objects["RIG-rain"]
head = bpy.data.objects["GEO-rain-head"]
ad = head.data.shape_keys.animation_data
print("DRIVERS head shapekeys:", [ (d.data_path, [ (v.targets[0].bone_target, v.targets[0].data_path) for v in d.driver.variables]) for d in (ad.drivers if ad else [])][:30])
for b in R.pose.bones:
    if b.keys() and ("Propert" in b.name or "Prop" in b.name or len(b.keys())>2):
        print("PROPBONE", b.name, {k: (b[k] if isinstance(b[k], (int,float,str)) else "?") for k in b.keys() if not k.startswith("_")})
vis_bones = [b.name for b in R.pose.bones if not b.bone.hide and any(c.is_visible for c in b.bone.collections)] if hasattr(R.pose.bones[0].bone, "collections") else []
print("VISIBLES", len(vis_bones), vis_bones[:400])
print("COLECCIONES HUESOS", [(c.name, c.is_visible) for c in R.data.collections_all][:60])
