# Empaqueta escena_elev.py, elevador.py y out/tiempos.json en un solo script para Kaggle (correr.py).
# Uso: W=720 H=1280 SAMPLES=64 MOTOR=cycles python motor/kaggle/render_elev.py /tmp/kaggle_elev.py
import base64, json, os, sys, zlib

salida = sys.argv[1] if len(sys.argv) > 1 else "/tmp/kaggle_elev.py"
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))

def empacar(ruta):
    datos = open(ruta, "rb").read()
    return base64.b64encode(zlib.compress(datos, 9)).decode("ascii")

archivos = {
    "motor/animar/escena_elev.py": empacar(os.path.join(RAIZ, "motor", "animar", "escena_elev.py")),
    "motor/animar/elevador.py": empacar(os.path.join(RAIZ, "motor", "animar", "elevador.py")),
    "out/tiempos.json": empacar(os.path.abspath("out/tiempos.json")),
}
cfg = {
    "W": os.environ.get("W", "720"),
    "H": os.environ.get("H", "1280"),
    "SAMPLES": os.environ.get("SAMPLES", "64"),
    "MOTOR": os.environ.get("MOTOR", "cycles"),
}

plantilla = f'''# Corre DENTRO de Kaggle (GPU): renderiza motor/animar/escena_elev.py con Cycles GPU (OPTIX) y empaqueta frames.zip.
import base64, glob, json, os, shutil, subprocess, sys, time, zipfile, zlib

print(subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv", shell=True, capture_output=True, text=True).stdout, flush=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "bpy==5.3.1", "pillow", "requests"], check=True)

ARCHIVOS = {json.dumps(archivos)}
CFG = {json.dumps(cfg)}
WORK = "/tmp/zona_elev"
OUT_FRAMES = os.path.join(WORK, "frames")
os.makedirs("/kaggle/working", exist_ok=True)
shutil.rmtree(WORK, ignore_errors=True)
for rel, b64 in ARCHIVOS.items():
    p = os.path.join(WORK, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(zlib.decompress(base64.b64decode(b64)))
os.makedirs(OUT_FRAMES, exist_ok=True)

total = json.load(open(os.path.join(WORK, "out", "tiempos.json")))["total"]
N = int(round(total * 24)) + 1
print(f"Renderizando {{N}} cuadros ({{CFG['W']}}x{{CFG['H']}}, {{CFG['MOTOR']}}, {{CFG['SAMPLES']}} muestras)", flush=True)

env = os.environ.copy()
env.update({{"A": "0", "B": str(N - 1), "OUT": OUT_FRAMES, **CFG}})

t0 = time.time()
log_path = "/kaggle/working/render.log"
with open(log_path, "w", encoding="utf-8") as log:
    proc = subprocess.Popen(
        [sys.executable, "motor/animar/escena_elev.py"],
        cwd=WORK, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
    )
    for line in proc.stdout:
        log.write(line)
        if any(k in line for k in ("Saved ", "CYCLES GPU", "sin OPTIX", "sin CUDA", "Error", "Traceback", "INFO ")):
            print(line, end="", flush=True)
    rc = proc.wait()

dt = time.time() - t0
print(f"Fin render rc={{rc}} en {{round(dt, 1)}} s ({{round(dt / max(N, 1), 2)}} s/cuadro)", flush=True)
if rc != 0:
    raise SystemExit(f"escena_elev.py falló con código {{rc}}")

faltan = [f for f in range(N) if not os.path.exists(os.path.join(OUT_FRAMES, f"f_{{f:04d}}.jpg"))]
if faltan:
    raise SystemExit(f"Faltan {{len(faltan)}} cuadros: {{faltan[:10]}}")

zip_path = "/kaggle/working/frames.zip"
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as zf:
    for patron in ("f_*.jpg", "fl_*.json"):
        for p in sorted(glob.glob(os.path.join(OUT_FRAMES, patron))):
            zf.write(p, arcname=os.path.basename(p))
print(f"Empaquetado {{zip_path}} ({{round(os.path.getsize(zip_path) / 1e6, 2)}} MB, {{N}} cuadros)", flush=True)
'''

os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
open(salida, "w", encoding="utf-8").write(plantilla)
print(f"Script de Kaggle escrito en {salida} ({len(plantilla)} bytes)")
