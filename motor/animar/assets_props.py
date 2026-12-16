# Baja modelos y HDRIs de Poly Haven (CC0) en 1k y los empaca para el render
import os, requests, zipfile
H = {"User-Agent": "Mozilla/5.0"}; os.makedirs("out", exist_ok=True); os.makedirs("ph", exist_ok=True)
for m in ["SchoolDesk_01", "binder_notebook", "book_encyclopedia_set_01", "SchoolChair_01", "potted_plant_01", "desk_lamp_arm_01"]:
    try:
        g = requests.get(f"https://api.polyhaven.com/files/{m}", headers=H, timeout=60).json()["gltf"]["1k"]["gltf"]
        os.makedirs(f"ph/{m}", exist_ok=True)
        open(f"ph/{m}/{m}.gltf", "wb").write(requests.get(g["url"], headers=H, timeout=300).content)
        for rel, inc in g.get("include", {}).items():
            os.makedirs(os.path.dirname(f"ph/{m}/{rel}"), exist_ok=True)
            open(f"ph/{m}/{rel}", "wb").write(requests.get(inc["url"], headers=H, timeout=300).content)
        print("OK", m)
    except Exception as e: print("FALLA", m, e)
for h in ["school_hall", "comfy_cafe", "art_studio"]:
    u = requests.get(f"https://api.polyhaven.com/files/{h}", headers=H).json()["hdri"]["2k"]["hdr"]["url"]
    open(f"ph/{h}.hdr", "wb").write(requests.get(u, headers=H, timeout=300).content); print("OK", h)
with zipfile.ZipFile("out/polyhaven.zip", "w") as z:
    for root, _, fs in os.walk("ph"):
        for f in fs: z.write(os.path.join(root, f))
