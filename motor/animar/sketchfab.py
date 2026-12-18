# Baja modelos de Sketchfab (CC-BY) con SKETCHFAB_TOKEN y los importa a Blender. Guarda el crédito del autor.
import os, io, zipfile, glob, json, requests, bpy
CACHE = "/tmp/skf"; os.makedirs(CACHE, exist_ok=True); CREDITOS = []
def bajar(uid):
    d = os.path.join(CACHE, uid)
    if not os.path.isdir(d):
        H = {"Authorization": "Token " + os.environ["SKETCHFAB_TOKEN"].strip()}
        info = requests.get(f"https://api.sketchfab.com/v3/models/{uid}", timeout=60).json()
        r = requests.get(f"https://api.sketchfab.com/v3/models/{uid}/download", headers=H, timeout=60); r.raise_for_status()
        z = requests.get(r.json()["gltf"]["url"], timeout=600).content; zipfile.ZipFile(io.BytesIO(z)).extractall(d)
        json.dump({"name": info.get("name"), "autor": (info.get("user") or {}).get("displayName"), "lic": (info.get("license") or {}).get("label"), "url": info.get("viewerUrl")}, open(d + "/credito.json", "w"))
    c = json.load(open(d + "/credito.json")); CREDITOS.append(c)
    return glob.glob(d + "/**/*.gltf", recursive=True)[0]
def importar(uid):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=bajar(uid))
    return [o for o in bpy.data.objects if o not in antes]
