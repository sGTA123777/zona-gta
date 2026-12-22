# Baja los paquetes CC0 de MakeHuman (ropa, pelo, ojos, bigotes) -> release anim-bajar_mh
import re, requests, os, zipfile, io
os.makedirs("out", exist_ok=True); H = {"User-Agent": "Mozilla/5.0"}; L = []
B = "https://static.makehumancommunity.org/assets/"
s = requests.get(B + "assetpacks.html", headers=H, timeout=60).text; open("out/packs.txt", "w").write(re.sub(r"<[^>]+>", " ", s))
P = sorted(set(re.findall(r'href="([^"]*assetpacks/[^"]+\.html)"', s))); Z = {}
for p in P:
    u = requests.compat.urljoin(B, p)
    try:
        t = requests.get(u, headers=H, timeout=60).text; z = re.findall(r'href="([^"]+\.zip)"', t); L.append(f"## {p}\n" + "\n".join(z) + "\n" + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))[:1500]); 
        for x in z: Z[x.split("/")[-1]] = requests.compat.urljoin(u, x)
    except Exception as e: L.append(repr(e))
open("out/estudio.md", "w").write("\n".join(L)); print(Z)
for n, u in Z.items():
    if re.search(r"system_assets|bodyparts05|hats|suits|shirts|hair0[1-3]|shoes|pants|dress|skirts|equipment", n) and "ccby" not in n.lower():
        try:
            r = requests.get(u, headers=H, timeout=600); print(n, len(r.content)); 
            i = zipfile.ZipFile(io.BytesIO(r.content)); o = zipfile.ZipFile("out/" + n, "w", zipfile.ZIP_DEFLATED)
            for f in i.namelist():
                if re.search(r"\.(obj|mhclo|mhmat|txt|json|md|thumb)$", f): o.writestr(f, i.read(f))
            o.close()
        except Exception as e: print(n, repr(e))
