# Prueba: modelo 3D de la silla generado por IA desde una foto real (Hunyuan3D / TRELLIS en Hugging Face Spaces).
# Usa HF_TOKEN (cuota gratis de ZeroGPU). Guarda out/silla_ia.glb y el log de cada Space probado.
import os, shutil, traceback, requests
from gradio_client import Client, handle_file
os.makedirs("out", exist_ok=True)
H = {"User-Agent": "ZonaGtaRenderBot/1.0 (https://github.com/sGTA123777/zona-gta) python-requests"}
FOTO = "out/foto_silla.jpg"
u = "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/White_Monobloc_chair.jpg/960px-White_Monobloc_chair.jpg"
open(FOTO, "wb").write(requests.get(u, headers=H, timeout=60).content)
TOK = os.environ.get("HF_TOKEN")

def guardar(res, nombre):
    def buscar(x):
        if isinstance(x, str) and os.path.exists(x) and x.lower().endswith((".glb", ".obj", ".ply")): return x
        if isinstance(x, dict):
            for v in x.values():
                r = buscar(v)
                if r: return r
        if isinstance(x, (list, tuple)):
            for v in x:
                r = buscar(v)
                if r: return r
    p = buscar(res)
    if p:
        shutil.copy(p, f"out/{nombre}{os.path.splitext(p)[1]}"); print("GUARDADO", nombre, p, os.path.getsize(p)); return True
    print("sin archivo 3D en", str(res)[:500]); return False

SPACES = ["tencent/Hunyuan3D-2.1", "tencent/Hunyuan3D-2", "trellis-community/TRELLIS", "microsoft/TRELLIS.2", "stabilityai/stable-fast-3d"]
for sp in SPACES:
    print("\n=====", sp)
    try:
        try: c = Client(sp, token=TOK, verbose=False)
        except TypeError: c = Client(sp, hf_token=TOK, verbose=False)
        api = c.view_api(return_format="dict", print_info=False)
        eps = list(api.get("named_endpoints", {}).keys()); print("endpoints", eps)
        for ep in eps:
            print(" ", ep, [(p["parameter_name"], p.get("python_type", {}).get("type"), p.get("parameter_default")) for p in api["named_endpoints"][ep]["parameters"]][:14])
        hecho = False
        if "hunyuan" in sp.lower():
            for ep in ("/shape_generation", "/generation_all"):
                if ep in eps:
                    try:
                        params = api["named_endpoints"][ep]["parameters"]; kw = {}
                        for p in params:
                            n = p["parameter_name"]
                            if n in ("image", "input_image", "caption_image"): kw[n] = handle_file(FOTO)
                        r = c.predict(api_name=ep, **kw); hecho = guardar(r, "silla_hunyuan" + ep.replace("/", "_"))
                    except Exception as e: print("falló", ep, repr(e)[:400])
        elif "trellis" in sp.lower():
            try:
                if "/start_session" in eps: c.predict(api_name="/start_session")
                ep_pre = next((e for e in eps if "preprocess_image" in e), None)
                img = handle_file(FOTO)
                if ep_pre: img_p = c.predict(handle_file(FOTO), api_name=ep_pre); img = handle_file(img_p) if isinstance(img_p, str) else img
                ep_gen = next((e for e in eps if "image_to_3d" in e), None)
                if ep_gen:
                    params = api["named_endpoints"][ep_gen]["parameters"]; kw = {}
                    for p in params:
                        n = p["parameter_name"]
                        if "image" in n and "multi" not in n: kw[n] = img
                    r = c.predict(api_name=ep_gen, **kw); print("gen", str(r)[:300])
                ep_glb = next((e for e in eps if "extract_glb" in e), None)
                if ep_glb: r = c.predict(api_name=ep_glb); hecho = guardar(r, "silla_trellis")
            except Exception as e: print("falló trellis", repr(e)[:400])
        else:
            ep = eps[0] if eps else None
            if ep:
                try:
                    params = api["named_endpoints"][ep]["parameters"]; kw = {}
                    for p in params:
                        if "image" in p["parameter_name"]: kw[p["parameter_name"]] = handle_file(FOTO)
                    r = c.predict(api_name=ep, **kw); hecho = guardar(r, "silla_sf3d")
                except Exception as e: print("falló", repr(e)[:400])
        print("RESULTADO", sp, hecho)
    except Exception as e:
        print("no se pudo abrir", sp, repr(e)[:300])
