# Busca en Wikimedia Commons una imagen de DOMINIO PÚBLICO (sin créditos obligatorios) y la baja.
# Uso: python imagen_pd.py "búsqueda" palabra_obligatoria salida.jpg
import sys, requests
qs, clave, sal = sys.argv[1].split("|"), sys.argv[2].lower(), sys.argv[3]
S = requests.Session(); S.headers["User-Agent"] = "ZonaGtaRenderBot/1.0 (https://github.com/sGTA123777/zona-gta)"
cands = []
for q in qs:
  r = S.get("https://commons.wikimedia.org/w/api.php", params={"action": "query", "format": "json", "generator": "search",
            "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": 6, "gsrlimit": 30, "prop": "imageinfo",
            "iiprop": "url|extmetadata|size", "iiurlwidth": 1400}, timeout=60).json()
  for p in r.get("query", {}).get("pages", {}).values():
      ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
      lic = md.get("LicenseShortName", {}).get("value", ""); titulo = p["title"]
      print(f"- {titulo} | {lic} | {ii.get('width')}x{ii.get('height')}")
      if "public domain" in lic.lower() and clave in titulo.lower() and ii.get("width", 0) >= 500:
          cands.append((p.get("index", 99), titulo, ii["thumburl"], lic))
if not cands: raise SystemExit("sin imagen de dominio público")
cands.sort(); _, titulo, url, lic = cands[0]
open(sal, "wb").write(S.get(url, timeout=120).content)
open(sal + ".txt", "w").write(f"{titulo}\n{lic}\n{url}\n"); print("elegida:", titulo, lic)
