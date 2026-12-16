import requests, re, json
H = {"User-Agent": "Mozilla/5.0"}
for n in ["pip/v3", "phil/v1", "victoria/v1", "gabby/v3", "cat/v1", "rex/v1", "jay/v1", "lunte/v4", "phileas/v3", "vincent/v2", "einar/v1", "rain/v4", "snow/v4"]:
    u = "https://studio.blender.org/characters/" + n + "/"
    r = requests.get(u, headers=H, timeout=60); t = r.text
    d = re.findall(r'/download-source/files/[^"]+', t)
    desc = re.search(r'<meta name="description" content="([^"]*)"', t); img = re.search(r'<meta property="og:image" content="([^"]*)"', t)
    size = re.findall(r'Download \(([^)]+)\)', t)
    ver = re.findall(r'Blender (\d\.\d+)', t)[:3]
    print("PJ", n, r.status_code, d[:2], size[:2], ver, (desc.group(1)[:200] if desc else ""), (img.group(1) if img else ""))
try:
    r = requests.get("https://api.polyhaven.com/assets?t=models", headers=H, timeout=60); print("POLY", r.status_code); m = r.json()
    print("POLYHAVEN modelos", len(m)); print(", ".join(sorted(m)))
except Exception as e: print("POLY falla", e)
