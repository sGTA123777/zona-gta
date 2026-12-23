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
if ED and D.get("lado_ref"): import diffusers.pipelines.qwenimage.pipeline_qwenimage_edit_plus as pep; pep.VAE_IMAGE_SIZE = D["lado_ref"] ** 2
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
# 2. el modelo repartido entre las dos tarjetas (mitad y mitad), con atención por trozos para que quepa
import torch.nn.functional as Fn; _sdpa = Fn.scaled_dot_product_attention
def sdpa(query, key, value, attn_mask=None, dropout_p=0.0, is_causal=False, **k):
    n = query.shape[-2]
    if n < 1500 or is_causal: return _sdpa(query, key, value, attn_mask=attn_mask, dropout_p=dropout_p, is_causal=is_causal, **k)
    c = 600; return torch.cat([_sdpa(query[..., i:i + c, :], key, value, attn_mask=attn_mask if attn_mask is None or attn_mask.shape[-2] == 1 else attn_mask[..., i:i + c, :], **k) for i in range(0, n, c)], -2)
torch.nn.functional.scaled_dot_product_attention = sdpa
gg = hf_hub_download(GG, next(f for q in ("Q5_K_M", "Q5_K_S", "Q4_K_M") for f in list_repo_files(GG) if q.lower() in f.lower()))
fl = [f for f in list_repo_files(LO) if f.endswith(".safetensors") and "lightning" in f.lower() and "fp8" not in f.lower()]; fl.sort(key=lambda f: ("4step" not in f, "bf16" not in f)); lora = hf_hub_download(LO, fl[0]); print(gg, lora, flush=True); PASOS = D.get("pasos", 4)
SC = dict(base_image_seq_len=256, base_shift=math.log(3), invert_sigmas=False, max_image_seq_len=8192, max_shift=math.log(3), num_train_timesteps=1000, shift=1.0, shift_terminal=None, stochastic_sampling=False, time_shift_type="exponential", use_beta_sigmas=False, use_dynamic_shifting=True, use_exponential_sigmas=False, use_karras_sigmas=False)
tr = QwenImageTransformer2DModel.from_single_file(gg, quantization_config=GGUFQuantizationConfig(compute_dtype=bf), config=BASE, subfolder="transformer", torch_dtype=bf); vae = AutoencoderKLQwenImage.from_pretrained(BASE, subfolder="vae", torch_dtype=torch.float32)
q = P.from_pretrained(BASE, transformer=tr, vae=vae, text_encoder=None, scheduler=FlowMatchEulerDiscreteScheduler.from_config(SC), torch_dtype=bf); q.load_lora_weights(lora); q.set_progress_bar_config(disable=True)
dos = torch.cuda.device_count() > 1; N = len(tr.transformer_blocks); C = N // 2 if dos else N
def mueve(x, d): return x.to(d) if torch.is_tensor(x) else type(x)(mueve(y, d) for y in x) if isinstance(x, (list, tuple)) else {k: mueve(v, d) for k, v in x.items()} if isinstance(x, dict) else x
def gancho(m, d): m.register_forward_pre_hook(lambda m_, a, k: (mueve(a, d), mueve(k, d)), with_kwargs=True)
for n_, m_ in tr.named_children():
    if n_ != "transformer_blocks": m_.to("cuda:0"); gancho(m_, "cuda:0") if n_ in ("norm_out", "proj_out") else None
for i, b in enumerate(tr.transformer_blocks): d_ = "cuda:0" if i < C else "cuda:1"; b.to(d_); gancho(b, d_)
type(tr).device = property(lambda s: torch.device("cuda:0")); type(q)._execution_device = property(lambda s: torch.device("cuda:0"))
# el decodificador vive en la segunda tarjeta; se le mandan y se le piden los datos por la puerta
vd = "cuda:1" if dos else "cuda:0"; vae.to(vd); vae.enable_tiling(); de0, en0 = vae.decode, vae.encode; vae.decode = lambda z, *a, **k: mueve(de0(z.to(vd, torch.float32), *a, **k), "cuda:0")
class Lat:
    def __init__(s, r): s.latent_dist = r.latent_dist; s.latent_dist.mean = s.latent_dist.mean.to("cuda:0", bf); s.latent_dist.mode = lambda: s.latent_dist.mean
vae.encode = lambda x, *a, **k: Lat(en0(x.to(vd, torch.float32), *a, **k))
gc.collect(); print("memoria", [round(torch.cuda.memory_allocated(g) / 1e9, 1) for g in range(torch.cuda.device_count())], flush=True); mal = 0
for t, s in [(t, s) for i in range(9) for t in T for s in t["semillas"][i:i + 1]]:
    t0 = time.time()
    try:
        kw = dict(prompt_embeds=t["e"].to("cuda:0"), prompt_embeds_mask=None if t["m"] is None else t["m"].to("cuda:0"), num_inference_steps=PASOS, true_cfg_scale=1.0, generator=torch.Generator("cpu").manual_seed(s))
        if ED: kw["image"] = t["im"]
        if t.get("de") and os.path.exists(f"{SAL}/{t['de']}_{s}.png"): kw["image"] = [load_image(f"{SAL}/{t['de']}_{s}.png")]   # parte de la versión ya mejorada
        if "ancho" in t or not ED: kw.update(width=t.get("ancho", 832), height=t.get("alto", 1216))
        with torch.no_grad(): q(**kw).images[0].save(f"{SAL}/{t['nombre']}_{s}.png")
        print("ok", t["nombre"], s, round(time.time() - t0), flush=True)
    except Exception as e:
        print("falla", t["nombre"], s, repr(e)[:400], flush=True); traceback.print_exc(); gc.collect(); torch.cuda.empty_cache(); mal += 1
        if mal > 2: raise SystemExit("demasiadas fallas")
