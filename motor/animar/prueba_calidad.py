# 21-dic: prueba de CALIDAD para Professor Bolts. 1) Titanic e iceberg en 3D con Hunyuan3D-2.1 (con textura) desde fotos
# de dominio público de Wikimedia; 2) un cuadro "hero" con HDRI de Poly Haven (CC0), mar con modificador Ocean y render bonito.
import os, sys, json, shutil, subprocess, requests
os.makedirs("out", exist_ok=True)
H = {"User-Agent": "ZonaGtaRenderBot/1.0 (https://github.com/sGTA123777/zona-gta)"}
def foto(busca, nombre):
    r = requests.get("https://commons.wikimedia.org/w/api.php", headers=H, params={"action": "query", "generator": "search", "gsrsearch": busca, "gsrnamespace": 6,
        "gsrlimit": 15, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 1024, "format": "json"}, timeout=60).json()
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 99)):
        ii = p["imageinfo"][0]; lic = ii.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "")
        if ("public domain" in lic.lower() or "cc0" in lic.lower() or lic.upper() == "PD") and ii.get("thumburl", "").lower().endswith((".jpg", ".jpeg", ".png")):
            open(f"out/{nombre}.jpg", "wb").write(requests.get(ii["thumburl"], headers=H, timeout=60).content)
            print("FOTO", nombre, p["title"], lic); return f"out/{nombre}.jpg"
    print("sin foto PD para", busca)
def hunyuan(img, nombre):
    from gradio_client import Client, handle_file
    for sp in ("tencent/Hunyuan3D-2.1", "tencent/Hunyuan3D-2"):
        try:
            c = Client(sp, token=os.environ.get("HF_TOKEN"), verbose=False)
            api = c.view_api(return_format="dict", print_info=False)["named_endpoints"]
            ep = "/generation_all" if "/generation_all" in api else "/shape_generation"
            kw = {p["parameter_name"]: handle_file(img) for p in api[ep]["parameters"] if p["parameter_name"] in ("image", "input_image", "caption_image")}
            r = c.predict(api_name=ep, **kw)
            def buscar(x):
                if isinstance(x, str) and os.path.exists(x) and x.lower().endswith(".glb"): return x
                for v in (x.values() if isinstance(x, dict) else x if isinstance(x, (list, tuple)) else []):
                    q = buscar(v)
                    if q: return q
            glbs = []
            def todos(x):
                if isinstance(x, str) and os.path.exists(x) and x.lower().endswith(".glb"): glbs.append(x)
                for v in (x.values() if isinstance(x, dict) else x if isinstance(x, (list, tuple)) else []): todos(v)
            todos(r); print(sp, ep, "glbs:", glbs)
            if glbs:
                g = max(glbs, key=os.path.getsize) if len(glbs) > 1 else glbs[0]   # el texturizado suele ser el más pesado
                shutil.copy(g, f"out/{nombre}.glb"); return f"out/{nombre}.glb"
        except Exception as e: print("falló", sp, repr(e)[:300])
if "--render" not in sys.argv:
    def directa(archivo, nombre):
        r = requests.get(f"https://commons.wikimedia.org/wiki/Special:FilePath/{archivo}?width=1024", headers=H, timeout=60)
        print("FOTO", nombre, r.status_code, len(r.content), r.headers.get("content-type"))
        if r.ok and "image" in r.headers.get("content-type", ""): open(f"out/{nombre}.jpg", "wb").write(r.content); return f"out/{nombre}.jpg"
    t = directa("RMS_Titanic_3.jpg", "foto_titanic") or foto("RMS Titanic 1912", "foto_titanic")
    i = directa("Iceberg_in_the_Arctic_with_its_underside_exposed.jpg", "foto_iceberg") or foto("iceberg", "foto_iceberg")
    if t: hunyuan(t, "titanic")
    if i: hunyuan(i, "iceberg")
    hdr = requests.get("https://api.polyhaven.com/files/moonless_golf", timeout=60).json()["hdri"]["2k"]["hdr"]["url"]
    open("out/noche.hdr", "wb").write(requests.get(hdr, timeout=120).content)
    subprocess.run([sys.executable, __file__, "--render"], check=False); sys.exit(0)

# ----------------- render del cuadro hero -----------------
import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 64; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.abspath("out/noche.hdr"))
nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = 2.5
def importar(p, largo):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); nuevos = [o for o in bpy.data.objects if o not in antes]
    raiz = bpy.data.objects.new("raiz", None); sc.collection.objects.link(raiz)
    for o in nuevos:
        if o.parent is None: o.parent = raiz
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in nuevos if o.type == 'MESH' for c in o.bound_box]
    mn = Vector([min(p[k] for p in pts) for k in range(3)]); mx = Vector([max(p[k] for p in pts) for k in range(3)])
    s = largo / max(mx - mn); raiz.scale = (s, s, s); raiz.location = -((mn + mx) / 2) * s; raiz.location.z = -mn.z * s - 0.15 * largo * 0.1
    return raiz
B = importar("out/titanic.glb", 16.0) if os.path.exists("out/titanic.glb") else None
I = importar("out/iceberg.glb", 7.0) if os.path.exists("out/iceberg.glb") else None
if I: I.location.x += 14; I.location.y -= 3; I.location.z -= 1.0
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0)); mar = bpy.context.object
oc = mar.modifiers.new("ocean", "OCEAN"); oc.size = 6; oc.spatial_size = 120; oc.resolution = 14; oc.wave_scale = 0.6; oc.choppiness = 1.2; oc.repeat_x = oc.repeat_y = 1
m = bpy.data.materials.new("agua"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.004, 0.02, 0.05, 1); b.inputs["Roughness"].default_value = 0.05; mar.data.materials.append(m)
bpy.ops.object.light_add(type='SUN'); L = bpy.context.object; L.data.energy = 2.0; L.data.color = (0.6, 0.75, 1.0); L.rotation_euler = (math.radians(55), 0, math.radians(140))
bpy.ops.object.light_add(type='AREA', location=(10, -14, 8)); A = bpy.context.object; A.data.energy = 8000; A.data.size = 12; A.data.color = (1, 0.85, 0.7)
A.rotation_euler = (Vector((2, 0, 1)) - A.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(location=(22, -9, 3.0)); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 28
cam.rotation_euler = (Vector((4, 0, 2.5)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 19; cam.data.dof.aperture_fstop = 4
sc.render.filepath = os.path.abspath("out/hero.jpg"); sc.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
cam.location = (6, -16, 5); cam.rotation_euler = (Vector((0, 0, 2)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.dof.focus_distance = 17
sc.render.filepath = os.path.abspath("out/hero2.jpg"); bpy.ops.render.render(write_still=True)
print("RENDER OK")
