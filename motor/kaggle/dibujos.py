# Dibuja o edita imágenes con Qwen-Image (Apache 2.0) en las dos T4 gratis de Kaggle, sin depender del cupo de Hugging Face.
# Lee la lista de trabajos de motor/kaggle/dibujos.json (repo público): {"modo": "crear"|"editar", "trabajos": [{"nombre", "prompt", "semillas", "imagenes"?, "ancho"?, "alto"?}]}
import os, sys, json, math, time, gc, threading, queue, subprocess, traceback, urllib.request
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "gguf", "peft", "bitsandbytes", "huggingface_hub"], check=False)
os.environ["HF_HOME"] = "/tmp/hf"; os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
import torch
from huggingface_hub import hf_hub_download, list_repo_files
from diffusers import QwenImagePipeline, QwenImageEditPlusPipeline, QwenImageTransformer2DModel, GGUFQuantizationConfig, FlowMatchEulerDiscreteScheduler, AutoencoderKLQwenImage
from diffusers.utils import load_image
from transformers import Qwen2_5_VLForConditionalGeneration, BitsAndBytesConfig
RAW = "https://raw.githubusercontent.com/sGTA123777/zona-gta/agente/bolts/"; D = json.loads(urllib.request.urlopen(RAW + "motor/kaggle/dibujos.json").read()); ED = D["modo"] == "editar"; SAL = "/kaggle/working"
BASE, GG, LO = ("Qwen/Qwen-Image-Edit-2511", "unsloth/Qwen-Image-Edit-2511-GGUF", "lightx2v/Qwen-Image-Edit-2511-Lightning") if ED else ("Qwen/Qwen-Image-2512", "unsloth/Qwen-Image-2512-GGUF", "lightx2v/Qwen-Image-2512-Lightning")
P = QwenImageEditPlusPipeline if ED else QwenImagePipeline; bf = torch.bfloat16
# 1. textos (codificador en 4 bits, luego se suelta)
te = Qwen2_5_VLForConditionalGeneration.from_pretrained(BASE, subfolder="text_encoder", quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16), torch_dtype=torch.float16, device_map={"": 0})
p = P.from_pretrained(BASE, transformer=None, vae=None, text_encoder=te, torch_dtype=bf); T = []
for t in D["trabajos"]:
    kw = {}
    if ED:
        t["im"] = [load_image(RAW + f).convert("RGB") for f in t["imagenes"]]; ci = []
        for im in t["im"]: r = im.width / im.height; w = round(math.sqrt(384 * 384 * r) / 32) * 32; ci.append(im.resize((w, round(w / r / 32) * 32)))
        kw = {"image": ci}
    with torch.no_grad(): e, m = p.encode_prompt(prompt=t["prompt"], device="cuda:0", **kw)
    t["e"] = e.to("cpu", bf); t["m"] = None if m is None else m.cpu(); T.append(t)
del te; p.text_encoder = None; gc.collect(); torch.cuda.empty_cache(); print("textos listos", len(T), torch.cuda.memory_allocated() / 1e9, flush=True)
# 2. un pintor por tarjeta
gg = hf_hub_download(GG, next(f for q in ("Q4_K_M", "Q4_K_S", "Q4_0") for f in list_repo_files(GG) if q.lower() in f.lower()))
fl = [f for f in list_repo_files(LO) if f.endswith(".safetensors") and "lightning" in f.lower() and "fp8" not in f.lower()]; fl.sort(key=lambda f: ("8step" not in f, "bf16" not in f)); lora = hf_hub_download(LO, fl[0]); print(gg, lora, flush=True); PASOS = D.get("pasos", 8)
SC = dict(base_image_seq_len=256, base_shift=math.log(3), invert_sigmas=False, max_image_seq_len=8192, max_shift=math.log(3), num_train_timesteps=1000, shift=1.0, shift_terminal=None, stochastic_sampling=False, time_shift_type="exponential", use_beta_sigmas=False, use_dynamic_shifting=True, use_exponential_sigmas=False, use_karras_sigmas=False)
Q = queue.Queue(); [Q.put((t, s)) for i in range(9) for t in T for s in t["semillas"][i:i + 1]]
def pintor(tr, g):
    dv = f"cuda:{g}"; vae = AutoencoderKLQwenImage.from_pretrained(BASE, subfolder="vae", torch_dtype=torch.float16 if False else bf).to(dv); vae.enable_tiling()
    q = P.from_pretrained(BASE, transformer=tr, vae=vae, text_encoder=None, scheduler=FlowMatchEulerDiscreteScheduler.from_config(SC), torch_dtype=bf); q.load_lora_weights(lora); q.set_progress_bar_config(disable=True)
    while True:
        try: t, s = Q.get_nowait()
        except queue.Empty: return
        t0 = time.time()
        for intento in range(2):
            try:
                kw = dict(prompt_embeds=t["e"].to(dv), prompt_embeds_mask=None if t["m"] is None else t["m"].to(dv), num_inference_steps=PASOS, true_cfg_scale=1.0, generator=torch.Generator("cpu").manual_seed(s))
                if ED: kw["image"] = t["im"]
                if "ancho" in t or not ED: kw.update(width=t.get("ancho", 928), height=t.get("alto", 1328))
                with torch.no_grad(): q(**kw).images[0].save(f"{SAL}/{t['nombre']}_{s}.png")
                print("ok", t["nombre"], s, g, round(time.time() - t0), flush=True); break
            except Exception as e: print("falla", t["nombre"], s, repr(e)[:500], flush=True); traceback.print_exc(); gc.collect(); torch.cuda.empty_cache()
hs = []
for g in range(torch.cuda.device_count()):
    tr = QwenImageTransformer2DModel.from_single_file(gg, quantization_config=GGUFQuantizationConfig(compute_dtype=bf), config=BASE, subfolder="transformer", torch_dtype=bf).to(f"cuda:{g}"); gc.collect(); print("tarjeta", g, torch.cuda.memory_allocated(g) / 1e9, flush=True)
    h = threading.Thread(target=pintor, args=(tr, g)); h.start(); hs.append(h); time.sleep(60)
[h.join() for h in hs]
