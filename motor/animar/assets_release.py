# Sube a un release los assets gratis (rig Rain, HDRIs, modelos de Poly Haven, música CC0) para reusarlos rápido
import os, requests, json, re
exec(open("motor/animar/bajar_assets.py").read())
H = {"User-Agent": "Mozilla/5.0"}
hd = requests.get("https://api.polyhaven.com/assets?t=hdris&c=indoor", headers=H).json()
print("HDRI_INDOOR", ", ".join(sorted(hd)[:300]))
m = requests.get("https://api.polyhaven.com/assets?t=models", headers=H).json()
print("MODELOS", ", ".join(f"{k}[{'/'.join(v.get('categories',[]))}]" for k, v in sorted(m.items())))
for name in ["classroom", "school", "office", "desk", "study"]:
    print("BUSCA", name, [k for k in hd if name in k], [k for k in m if name in k])
r = requests.get("https://freepd.com/upbeat.php", headers=H, timeout=60)
print("FREEPD", r.status_code, sorted(set(re.findall(r'(?:href|src)="([^"]+\.mp3)"', r.text)))[:80])
for f in ["rain.blend", "studio.hdr"]: os.rename("assets/" + f, "out/" + f)
