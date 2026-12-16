# Sondeo 2: links de descarga de personajes de Blender Studio (CC-BY) y Poly Haven (CC0)
import requests, re, json
H = {"User-Agent": "Mozilla/5.0"}
for u in ["https://studio.blender.org/characters/", "https://studio.blender.org/characters/snow/v3/", "https://studio.blender.org/characters/rain/v2/",
          "https://studio.blender.org/characters/critter/", "https://studio.blender.org/characters/dog/v1/", "https://studio.blender.org/characters/ellie/"]:
    try:
        r = requests.get(u, headers=H, timeout=60); print("PAGINA", u, r.status_code, len(r.text))
        links = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
        for l in links:
            if any(k in l.lower() for k in ["download", ".blend", ".zip", "characters/", "files/"]): print("   ", l)
    except Exception as e: print("PAGINA", u, "falla", e)
r = requests.get("https://api.polyhaven.com/assets?t=models", headers=H, timeout=60).json()
print("POLYHAVEN modelos", len(r)); print(", ".join(sorted(r)[:400]))
r = requests.get("https://api.polyhaven.com/assets?t=hdris&c=studio", headers=H, timeout=60).json()
print("HDRIS studio", ", ".join(sorted(r)[:60]))
print(json.dumps(requests.get("https://api.polyhaven.com/files/rubber_duck_toy", headers=H, timeout=60).json().get("gltf", {}), indent=0)[:800])
