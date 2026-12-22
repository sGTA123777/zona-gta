# Video con IA GRATIS en Kaggle (2 x T4): Wan 2.2 TI2V-5B, licencia Apache 2.0. Un proceso por tarjeta.
# Uso: jobs/kaggle.txt = "wan.py", "<slug>", "<id del job>"; las tomas salen de jobs/<id>/tomas_ia.json [{"n","p","f","pasos","s"}] -> release kaggle-<slug>
import subprocess, sys, os
TOMAS = r"""__TOMAS__"""
NEG = "cartoon, 3d render, video game, text, watermark, logo, subtitles, deformed, extra legs, extra limbs, two heads, morphing, blurry, low quality, static, oversaturated"
HIJO = r"""
import sys, os, json, time, traceback, gc, torch
TOMAS = json.load(open("/tmp/tomas.json")); SAL = "/kaggle/working"; M = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"; NEG = open("/tmp/neg.txt").read()
g, paso = int(sys.argv[1]), sys.argv[2]
if paso == "textos":
    from transformers import AutoTokenizer, UMT5EncoderModel
    tk = AutoTokenizer.from_pretrained(M, subfolder="tokenizer"); te = UMT5EncoderModel.from_pretrained(M, subfolder="text_encoder", torch_dtype=torch.bfloat16, device_map="auto")
    def cod(t):
        e = tk([t], padding="max_length", max_length=512, truncation=True, return_tensors="pt"); n = int(e.attention_mask.sum())
        with torch.no_grad(): h = te(e.input_ids.to(te.device), e.attention_mask.to(te.device)).last_hidden_state.float().cpu()
        h[:, n:] = 0; return h
    torch.save({"neg": cod(NEG), **{t["n"]: cod(t["p"]) for t in TOMAS}}, "/tmp/textos.pt"); print("textos listos", flush=True); sys.exit(0)
from diffusers import WanPipeline, AutoencoderKLWan, WanTransformer3DModel
from diffusers.utils import export_to_video
if g: time.sleep(150)   # para que las dos cargas no llenen la RAM a la vez
E = torch.load("/tmp/textos.pt"); mias = [t for i, t in enumerate(TOMAS) if i % 2 == g]
tr = WanTransformer3DModel.from_pretrained(M, subfolder="transformer", torch_dtype=torch.float16).to("cuda"); vae = AutoencoderKLWan.from_pretrained(M, subfolder="vae", torch_dtype=torch.float32)
pipe = WanPipeline.from_pretrained(M, vae=vae, transformer=tr, text_encoder=None, tokenizer=None); L = {}
for t in mias:
    try:
        t0 = time.time(); lat = pipe(prompt_embeds=E[t["n"]].to("cuda", torch.float16), negative_prompt_embeds=E["neg"].to("cuda", torch.float16), height=1280, width=704, num_frames=t.get("f", 73), num_inference_steps=t.get("pasos", 30),
            guidance_scale=5.0, generator=torch.Generator("cpu").manual_seed(t.get("s", 7)), output_type="latent").frames
        L[t["n"]] = lat.float().cpu(); print(t["n"], "latente", round(time.time() - t0), "s nan:", bool(torch.isnan(lat).any()), tuple(lat.shape), flush=True)
    except Exception: traceback.print_exc()
vp = pipe.video_processor; del pipe, tr; gc.collect(); torch.cuda.empty_cache(); vae.to("cuda"); vae.enable_tiling()
m = torch.tensor(vae.config.latents_mean).view(1, -1, 1, 1, 1).cuda(); s = torch.tensor(vae.config.latents_std).view(1, -1, 1, 1, 1).cuda()
for n, z in L.items():
    try:
        with torch.no_grad(): v = vae.decode(z.cuda() * s + m, return_dict=False)[0].cpu()
        export_to_video(vp.postprocess_video(v, output_type="np")[0], f"{SAL}/{n}.mp4", fps=24, quality=9); print(n, "LISTO", flush=True)
    except Exception: traceback.print_exc()
    torch.cuda.empty_cache()
"""
open("/tmp/tomas.json", "w").write(TOMAS); open("/tmp/neg.txt", "w").write(NEG); open("/tmp/wan_run.py", "w").write(HIJO)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.35", "transformers<5", "accelerate", "ftfy", "imageio-ffmpeg", "huggingface_hub"], check=True)
E = {**os.environ, "HF_HOME": "/tmp/hf", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
subprocess.run([sys.executable, "/tmp/wan_run.py", "0", "textos"], check=True, env=E)
ps = [subprocess.Popen([sys.executable, "/tmp/wan_run.py", str(g), "video"], env={**E, "CUDA_VISIBLE_DEVICES": str(g)}) for g in (0, 1)]
[q.wait() for q in ps]; print(os.listdir("/kaggle/working"))
