# Objetos 3D con IA gratis: Gemini dibuja el objeto (imagen) -> TRELLIS.2 (Hugging Face) lo vuelve modelo 3D .glb con textura.
# jobs/animar.txt: línea 1 = "props", siguientes = nombre|descripción
import os, base64, requests, shutil, time
from gradio_client import Client, handle_file
K = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True)
L = [l.split("|", 1) for l in open("jobs/animar.txt", encoding="utf-8").read().strip().split("\n")[1:] if "|" in l]
def imagen(desc, path):
    P = ("Product render of a single " + desc + ". Stylized 3D cartoon look like a Pixar prop, clean shapes, saturated colors, soft studio light, "
         "3/4 view, whole object visible and centered, plain pure white background, no text, no shadow, no other objects.")
    for m in ["gemini-3.1-flash-image", "gemini-3.1-flash-image-preview", "gemini-2.5-flash-image", "gemini-3-pro-image"]:
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K},
                          json={"contents": [{"parts": [{"text": P}]}], "generationConfig": {"responseModalities": ["IMAGE"]}}, timeout=300)
        print("imagen", m, r.status_code, flush=True)
        if r.ok:
            for p in r.json()["candidates"][0]["content"]["parts"]:
                if "inlineData" in p: open(path, "wb").write(base64.b64decode(p["inlineData"]["data"])); return True
        else: print(r.text[:300])
    return False
for nombre, desc in L:
    png = f"out/{nombre}.png"
    if not imagen(desc.strip(), png): continue
    for sp in ["microsoft/TRELLIS.2"]:
        for intento in range(3):
            try:
                c = Client(sp, verbose=False)
                try: c.predict(api_name="/start_session")
                except Exception as e: print("start_session", e)
                pre = c.predict(handle_file(png), api_name="/preprocess_image")
                glb = c.predict(handle_file(pre), 0, "1024", api_name="/generate_glb", decimation_target=150000, texture_size=2048)
                shutil.copy(glb, f"out/{nombre}.glb"); print("GLB OK", nombre, os.path.getsize(f"out/{nombre}.glb"), flush=True); break
            except Exception as e:
                print("TRELLIS falla", nombre, intento, str(e)[:300], flush=True); time.sleep(60)
        if os.path.exists(f"out/{nombre}.glb"): break
