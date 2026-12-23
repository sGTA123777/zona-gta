# Arma el script de Kaggle que vuelve dibujos en modelos 3D con textura (Hunyuan3D 2.1, dos T4).
# Uso: python armar_hunyuan.py cuaderno.ipynb salida.py ruta_en_el_repo1.png ruta2.png ...   (los dibujos se bajan del repo público, a la vista)
# Basado en https://github.com/Gaurav-Kumar98/hunyuan3d-2.1-kaggle (MIT). Pesos: licencia Tencent Hunyuan 3D 2.1 (uso comercial permitido; no cubre UE, Reino Unido ni Corea del Sur).
import json, sys, os
TARIMA = """        # quita la tarima que a veces inventa bajo los zapatos, para que la textura sea toda del personaje
        import numpy as np
        V_ = np.asarray(mesh.vertices); h_ = np.ptp(V_[:, 1]); k_ = (V_[:, 1] - V_[:, 1].min()) / h_; piso = 0
        for b_ in np.arange(0, .12, .002):
            q_ = V_[(k_ >= b_) & (k_ < b_ + .004)]
            if len(q_) and (np.ptp(q_[:, 0]) > 1.0 * h_ or np.ptp(q_[:, 2]) > .6 * h_): piso = b_ + .005
        if piso:
            mesh.update_faces((k_[np.asarray(mesh.faces)] >= piso).all(1)); mesh.remove_unreferenced_vertices(); log(f"{name}: tarima quitada {piso:.3f}")
            p_ = mesh.split(only_watertight=False); mesh = max(p_, key=lambda m: len(m.faces)) if len(p_) else mesh
        mesh = face_reducer(mesh,"""
d = json.load(open(sys.argv[1])); RAW = "https://raw.githubusercontent.com/sGTA123777/zona-gta/agente/bolts/"
S = ["import os, sys, subprocess, glob, shutil, urllib.request\nfor c in ('/tmp/hy3d', '/tmp/entradas'): os.makedirs(c, exist_ok=True)\n# dibujos de entrada"] + [f"urllib.request.urlretrieve({RAW + f!r}, '/tmp/entradas/{os.path.basename(f)}')" for f in sys.argv[3:]]
for c in d["cells"]:
    if c["cell_type"] != "code": continue
    t = "".join(c["source"])
    if "FileLink" in t or "model-viewer" in t: continue
    if t.startswith("%%writefile"):
        r, _, b = t.partition("\n"); b = b.replace("        mesh = face_reducer(mesh,", TARIMA); q = "'''" if "'''" not in b else None; assert q; S.append(f"open({r.split()[1]!r}, 'w').write(r'''{b}''')"); continue
    t = "\n".join(f"os.system({l[1:]!r})" if l.startswith("!") else l for l in t.split("\n"))
    for a, b in (("steps=30,", "steps=50,"), ("octree_resolution=256,", "octree_resolution=384,"), ("max_faces=40000,", "max_faces=110000,"), ('glob.glob("/kaggle/input/**/*", recursive=True)', 'glob.glob("/tmp/entradas/*")')): t = t.replace(a, b)
    S.append(t)
S.append('''# deja en la salida solo los modelos terminados y los registros
for p in glob.glob(OUT_DIR + "/*"):
    n = os.path.basename(p)
    for a in ("textured_mesh.glb", "white_mesh.glb", "input.png"):
        if os.path.exists(f"{p}/{a}"): shutil.copy(f"{p}/{a}", f"/kaggle/working/{n}__{a}")
shutil.rmtree(OUT_DIR, ignore_errors=True)
for l in ("shape_worker", "paint_worker"):
    if os.path.exists(f"/tmp/hy3d/{l}.log"): shutil.copy(f"/tmp/hy3d/{l}.log", "/kaggle/working/")''')
open(sys.argv[2], "w").write("\n\n".join(S))
