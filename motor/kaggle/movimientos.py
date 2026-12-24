# Movimiento humano a partir de texto con Kimodo (NVIDIA, 700 h de captura óptica; código Apache 2.0, pesos con licencia abierta de NVIDIA que permite uso comercial).
# Lista: motor/kaggle/movimientos.json {"trabajos":[{"nombre","prompt","dur"(s, "2 3" si hay varias frases),"n","semilla"}]} -> <nombre>_<i>.npz
import os, sys, json, subprocess, urllib.request, time
RAW = "https://raw.githubusercontent.com/sGTA123777/zona-gta/agente/bolts/"; W = "/tmp/w"; os.makedirs(W, exist_ok=True); os.chdir(W); t0 = time.time(); PY = "/tmp/v/bin/python"
def sh(c):
    print(f"[{round(time.time()-t0)}s] $", c[:200], flush=True); r = subprocess.run(c, shell=True, capture_output=True, text=True, executable="/bin/bash"); print((r.stdout + r.stderr)[-1500 if r.returncode else -200:], flush=True)
    if r.returncode: raise SystemExit("falló")
sh("pip install -q uv; uv python install 3.11; uv venv -p 3.11 /tmp/v"); sh(f"uv pip install -p {PY} torch --index-url https://download.pytorch.org/whl/cu126"); sh(f"uv pip install -p {PY} accelerate 'git+https://github.com/nv-tlabs/kimodo.git'")
open("j.json", "wb").write(urllib.request.urlopen(RAW + "motor/kaggle/movimientos.json").read())
open("g.py", "w").write('''
import os, json, glob, torch, numpy as np, time
from huggingface_hub import snapshot_download
# el codificador de texto se arma con la copia pública de Llama 3 (licencia comunitaria de Meta, que permite redistribuirla)
B = "/tmp/te"; base = snapshot_download("NousResearch/Meta-Llama-3-8B-Instruct", ignore_patterns=["original/*", "*.pth", "*.gguf"])
for r in ("McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp", "McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised"):
    d = snapshot_download(r, local_dir=f"{B}/{r}")
    for f in glob.glob(d + "/*.json"):
        t = open(f).read()
        if "meta-llama/Meta-Llama-3-8B-Instruct" in t: open(f, "w").write(t.replace("meta-llama/Meta-Llama-3-8B-Instruct", base)); print("cambiado", f)
os.environ["TEXT_ENCODERS_DIR"] = B; os.environ["TEXT_ENCODER_DEVICE"] = "cpu"
from kimodo.scripts.generate import load_model, get_texts_and_num_frames_from_prompt, seed_everything
m, n = load_model("Kimodo-SOMA-RP-v1.2", device="cuda:0", default_family="Kimodo", return_resolved_name=True); print("modelo", n, m.fps, flush=True); hecho = 0
for j in json.load(open("/tmp/w/j.json"))["trabajos"]:
    t0 = time.time(); tx, nf = get_texts_and_num_frames_from_prompt(j["prompt"], str(j["dur"]), m.fps); seed_everything(j.get("semilla", 1))
    o = m(tx, nf, constraint_lst=[], num_denoising_steps=100, num_samples=j.get("n", 3), multi_prompt=True, num_transition_frames=5, post_processing=True, return_numpy=True); s = m.skeleton; s = getattr(s, "somaskel77", s)
    for i in range(len(o["posed_joints"])): np.savez_compressed(f"/kaggle/working/{j['nombre']}_{i}.npz", pos=o["posed_joints"][i].astype(np.float32), rot=o["global_rot_mats"][i].astype(np.float32), pies=o["foot_contacts"][i], fps=m.fps, huesos=np.array(s.bone_order_names), padres=np.array(s.joint_parents.cpu()), reposo=np.array(getattr(s, "neutral_joints").cpu()))
    print("ok", j["nombre"], tx, nf, round(time.time() - t0), flush=True)
''')
r = subprocess.run(f"CUDA_VISIBLE_DEVICES=0 HF_HOME=/tmp/hf {PY} g.py 2>&1 | tr '\\r' '\\n' | grep -v 'it/s\\|s/it\\|B/s' | tail -80", shell=True)
