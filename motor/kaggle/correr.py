# Sube un script a Kaggle como notebook con GPU, espera a que termine y baja la salida. Uso: python correr.py script.py slug carpeta_salida
import json, os, subprocess, sys, time, shutil
script, slug, salida = sys.argv[1], sys.argv[2], sys.argv[3]
U = os.environ.get("KAGGLE_USERNAME", "donko99")
d = "/tmp/kk_" + slug; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
q = open(script, encoding="utf-8").read(); q = q.replace("zona-gta/agente/bolts/", f"zona-gta/{os.environ['GITHUB_SHA']}/") if os.environ.get("GITHUB_SHA") else q; open(os.path.join(d, "main.py"), "w", encoding="utf-8").write(q)   # cada corrida lee los archivos de SU versión, aunque luego se suba otra cosa
json.dump({"id": f"{U}/{slug}", "title": slug, "code_file": "main.py", "language": "python", "kernel_type": "script", "is_private": True,
           "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
          open(os.path.join(d, "kernel-metadata.json"), "w"))
def k(*a): r = subprocess.run(["kaggle", *a], capture_output=True, text=True); print(" ".join(a[:2]), "->", (r.stdout + r.stderr).strip()[-600:], flush=True); return r.stdout + r.stderr
j = open("jobs/kaggle.txt").read().split("\n")
for l in j[2:]:   # "borra:slug" quita una corrida propia que se lanzó mal, para liberar la tarjeta
    if l.startswith("borra:"): k("kernels", "delete", "-y", f"{U}/{l[6:].strip()}"); time.sleep(20)
for _ in range(100):   # si las dos tarjetas están ocupadas, espera su turno
    r = k("kernels", "push", "-p", d)
    if "maximum batch" not in r.lower(): break
    time.sleep(60)
if "error" in r.lower(): raise SystemExit("no se pudo subir a Kaggle")
for i in range(240):
    time.sleep(30); s = k("kernels", "status", f"{U}/{slug}").lower()
    if "complete" in s or "error" in s or "cancel" in s: break
os.makedirs(salida, exist_ok=True); k("kernels", "output", f"{U}/{slug}", "-p", salida)
