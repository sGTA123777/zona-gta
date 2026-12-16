# Baja los assets gratis: rig Rain (Blender Studio, CC-BY) y HDRI de estudio (Poly Haven, CC0)
import os, requests
H = {"User-Agent": "Mozilla/5.0"}; os.makedirs("assets", exist_ok=True)
def baja(url, path):
    if not os.path.exists(path):
        r = requests.get(url, headers=H, timeout=600); r.raise_for_status(); open(path, "wb").write(r.content)
    return path
baja("https://studio.blender.org/download-source/files/ec/a3/eca33a5611bd4ac174e6e03c4e5f4c7d-4.blend", "assets/rain.blend")
baja(requests.get("https://api.polyhaven.com/files/studio_small_09", headers=H).json()["hdri"]["2k"]["hdr"]["url"], "assets/studio.hdr")
