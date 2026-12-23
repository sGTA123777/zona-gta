# Personajes nuevos: dibujo del personaje (varios modelos de imagen libres) -> se elige -> TRELLIS.2 lo vuelve 3D con textura.
# jobs/concepto.txt: una línea por personaje "nombre|descripción". Si la línea empieza con "3d:" se convierte la imagen ya elegida: "3d:nombre|ruta.png"
import os, shutil, sys, time, traceback, urllib.parse, requests
from gradio_client import Client, handle_file
os.makedirs("out", exist_ok=True); TOK = os.environ.get("HF_TOKEN")
def cli(sp):
    try: return Client(sp, token=TOK, verbose=False)
    except TypeError: return Client(sp, hf_token=TOK, verbose=False)
def archivo(x, ext):
    if isinstance(x, str) and os.path.exists(x) and x.lower().endswith(ext): return x
    for v in (x.values() if isinstance(x, dict) else x if isinstance(x, (list, tuple)) else ()):
        r = archivo(v, ext)
        if r: return r
IM = (".png", ".jpg", ".jpeg", ".webp"); EST = ("Full body character turnaround reference, FRONT VIEW ONLY, one single character, standing upright in a symmetrical A-pose, arms straight and held away from the body at 45 degrees, legs slightly apart, whole body visible from head to shoes, centered. "
  "Style: premium stylized 3D animation character, hand-painted textures with soft cel-shaded light and shadow, slightly exaggerated heroic proportions, strong readable face, crisp details. Plain flat light grey background, even studio light, no text, no props, no floor shadow. ")
def llama(sp, prompt, sem):
    c = cli(sp); api = c.view_api(return_format="dict", print_info=False)["named_endpoints"]
    for ep in [e for e in api if any(k in e for k in ("infer", "generate", "run", "predict"))] or list(api):
        kw = {}
        for p in api[ep]["parameters"]:
            n = p["parameter_name"]
            if n in ("prompt", "text", "prompt_input"): kw[n] = prompt
            elif n == "seed": kw[n] = sem
            elif n in ("randomize_seed", "random_seed", "prompt_enhance", "enhance_prompt"): kw[n] = False
            elif n == "width": kw[n] = 832
            elif n == "height": kw[n] = 1216
            elif n == "aspect_ratio": kw[n] = p.get("parameter_default")
        if not any(k in kw for k in ("prompt", "text", "prompt_input")): continue
        r = c.predict(api_name=ep, **kw); a = archivo(r, IM)
        if a: return a
    raise RuntimeError("sin imagen " + str(list(api)))
for l in open("jobs/concepto.txt", encoding="utf-8").read().strip().split("\n"):
    if l.startswith("#") or "|" not in l: continue
    nom, d = l.split("|", 1)
    if nom.startswith("3d:"):
        nom = nom[3:]
        for i in range(4):
            try:
                c = cli("microsoft/TRELLIS.2")
                try: c.predict(api_name="/start_session")
                except Exception as e: print("sesión", e)
                pre = c.predict(handle_file(d.strip()), api_name="/preprocess_image"); pre = archivo(pre, IM) or pre
                api = c.view_api(return_format="dict", print_info=False)["named_endpoints"]; print(list(api)); print([(p["parameter_name"], p.get("parameter_default")) for p in api.get("/generate_glb", {}).get("parameters", [])])
                g = c.predict(handle_file(pre), 0, "1024", api_name="/generate_glb", decimation_target=200000, texture_size=4096); g = archivo(g, ".glb"); shutil.copy(g, f"out/{nom}.glb"); print("3D LISTO", nom, os.path.getsize(g), flush=True); break
            except Exception as e: print("3d falla", nom, i, repr(e)[:400], flush=True); time.sleep(45)
        continue
    P = EST + d.strip()
    for sp in ("Tongyi-MAI/Z-Image-Turbo", "Qwen/Qwen-Image-2512", "Qwen/Qwen-Image", "black-forest-labs/FLUX.1-schnell"):
        try: a = llama(sp, P, 7); shutil.copy(a, f"out/{nom}__{sp.split('/')[1]}{os.path.splitext(a)[1]}"); print("ok", nom, sp, flush=True)
        except Exception as e: print("falla", nom, sp, repr(e)[:260], flush=True)
