# Pixal3D (MIT, SIGGRAPH 2026) en una T4 de Kaggle: imagen con fondo transparente -> modelo 3D con textura, alineado píxel a píxel con la imagen.
# Lista: motor/kaggle/pixal.json {"trabajos":[{"nombre","imagen","fov"(rad),"semilla","res"}]}
import os, sys, json, subprocess, urllib.request, time, threading, shutil
RAW = "https://raw.githubusercontent.com/sGTA123777/zona-gta/agente/bolts/"; W = "/tmp/w"; os.makedirs(W, exist_ok=True); os.chdir(W); SAL = "/kaggle/working"; t0 = time.time()
def sh(c, ok=False):
    print(f"[{round(time.time()-t0)}s] $", c[:200], flush=True); r = subprocess.run(c, shell=True, capture_output=True, text=True, executable="/bin/bash"); s = (r.stdout + r.stderr); print(s[-1800:] if r.returncode else s[-300:], flush=True)
    if r.returncode and not ok: raise SystemExit("falló: " + c[:120])
    return r.returncode == 0
sh("nvidia-smi --query-gpu=index,name,memory.total,driver_version --format=csv; nproc; free -g | head -2")
sh("pip install -q uv; uv python install 3.10; uv venv -p 3.10 /tmp/v; git clone -q --depth 1 https://github.com/TencentARC/Pixal3D")
PIP = "uv pip install -p /tmp/v/bin/python "; PY = "/tmp/v/bin/python"
req = [l.strip() for l in open("Pixal3D/requirements-hfdemo.txt").read().replace(".whlgit+", ".whl\ngit+").split("\n") if l.strip()]
rue = [l for l in req if l.endswith(".whl")]; nor = [l for l in req if not l.endswith(".whl") and l != "gradio" and "MoGe" not in l and not l.startswith("--")]
sh(PIP + "torch==2.6.0 torchvision==0.21.0 --index-url https://download.pytorch.org/whl/cu124"); sh(PIP + "setuptools wheel ninja scipy " + " ".join(f"'{l}'" for l in nor if not l.startswith(("torch==", "torchvision==")))); sh(PIP + "https://github.com/LDYang694/Storages/releases/download/20260430/utils3d-0.0.2-py3-none-any.whl", True)
for r in rue:
    if "flash_attn" not in r: sh(PIP + f"--no-deps '{r}'", True)
P = {"natten": "import torch,natten;m=natten.NeighborhoodAttention2D(64,4,kernel_size=5).cuda();print(m(torch.rand(1,16,16,64).cuda()).shape)",
     "nvdiffrast": "import torch,nvdiffrast.torch as dr;c=dr.RasterizeCudaContext();v=torch.tensor([[[-1,-1,0,1],[1,-1,0,1],[0,1,0,1.]]]).cuda();print(dr.rasterize(c,v,torch.tensor([[0,1,2]],dtype=torch.int32).cuda(),(64,64))[0].sum())",
     "cumesh": "import torch,cumesh;m=cumesh.CuMesh();v=torch.rand(4,3).cuda();m.init(v,torch.tensor([[0,1,2],[0,2,3],[0,3,1],[1,3,2]],dtype=torch.int32).cuda());m.fill_holes();print(m.num_faces)",
     "flex_gemm": "import torch,flex_gemm;from flex_gemm.ops.spmm import *;print(flex_gemm.__file__)", "o_voxel": "import torch,o_voxel;print(o_voxel.__file__)"}
SRC = {"natten": ("natten==0.21.0", "NATTEN_CUDA_ARCH=7.5 NATTEN_N_WORKERS=4 "), "nvdiffrast": ("git+https://github.com/NVlabs/nvdiffrast.git@v0.4.0", ""), "cumesh": ("git+https://github.com/JeffreyXiang/CuMesh.git", ""), "flex_gemm": ("git+https://github.com/JeffreyXiang/FlexGEMM.git", ""), "o_voxel": ("/tmp/w/T2/o-voxel", "")}
os.environ["TORCH_CUDA_ARCH_LIST"] = "7.5"; listo = False
for k, c in P.items():
    if sh(f'{PY} -c "{c}"', True): print("OK", k, flush=True); continue
    if not listo:
        sh("curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj bin/micromamba && ./bin/micromamba create -y -q -p /tmp/cu -c nvidia/label/cuda-12.4.1 -c conda-forge cuda-toolkit gxx=11"); os.environ.update(CUDA_HOME="/tmp/cu", PATH="/tmp/cu/bin:/tmp/v/bin:" + os.environ["PATH"], CC="/tmp/cu/bin/gcc", CXX="/tmp/cu/bin/g++"); sh("git clone -q --depth 1 https://github.com/microsoft/TRELLIS.2 T2 --recursive"); listo = True
    sh(SRC[k][1] + PIP + "--no-build-isolation --no-deps --force-reinstall '" + SRC[k][0] + "'"); sh(f'{PY} -c "{c}"'); print("COMPILADO", k, flush=True)
# el recorte de fondo ya viene hecho: no se carga ese modelo
f = "Pixal3D/pixal3d/pipelines/pixal3d_image_to_3d.py"; s = open(f).read(); s = s.replace("pipeline.rembg_model = getattr(rembg, args['rembg_model']['name'])(**args['rembg_model']['args'])", "pipeline.rembg_model = None"); open(f, "w").write(s)
D = json.loads(urllib.request.urlopen(RAW + "motor/kaggle/pixal.json").read()); os.environ.update(ATTN_BACKEND="sdpa", HF_HOME="/tmp/hf")
for j in D["trabajos"]:
    urllib.request.urlretrieve(RAW + j["imagen"], f"{W}/{j['nombre']}.png"); r = subprocess.Popen(f"cd Pixal3D && {PY} inference.py --image {W}/{j['nombre']}.png --output {SAL}/{j['nombre']}.glb --low_vram --seed {j.get('semilla', 42)} --resolution {j.get('res', 1024)} --fov {j.get('fov', -1)} 2>&1 | tr '\\r' '\\n' | grep -v 'it/s\\|s/it' | tail -60", shell=True); r.wait(); print(f"[{round(time.time()-t0)}s]", j["nombre"], os.path.exists(f"{SAL}/{j['nombre']}.glb"), flush=True)
