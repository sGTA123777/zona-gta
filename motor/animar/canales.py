# 21-dic: ¿qué modelos de imagen/video puede usar la llave GEMINI_KEY gratis?
import os, requests, base64, json, time
from PIL import Image
K = os.environ["GEMINI_KEY"]; os.makedirs("out", exist_ok=True); L = []
ms = requests.get("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", headers={"x-goog-api-key": K}, timeout=60).json().get("models", [])
for m in ms:
    n = m["name"]
    if any(x in n for x in ("image", "imagen", "veo", "flash", "pro")): L.append(f"{n} | {','.join(m.get('supportedGenerationMethods', []))}")
P = "Cinematic 3D render, Pixar-style but realistic lighting: the RMS Titanic at night sailing toward a huge glowing iceberg, dramatic moonlight, vertical 9:16 composition, highly detailed, no text"
res = []
for m in [x["name"] for x in ms if "image" in x["name"] and "generateContent" in x.get("supportedGenerationMethods", [])][:4]:
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/{m}:generateContent", headers={"x-goog-api-key": K},
                      json={"contents": [{"parts": [{"text": P}]}], "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}}, timeout=300).json()
    ok = False
    for c in r.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            if "inlineData" in p:
                open(f"out/{m.split('/')[-1]}.png", "wb").write(base64.b64decode(p["inlineData"]["data"])); ok = True
    res.append(f"{m}: {'IMAGEN OK' if ok else str(r)[:300]}"); time.sleep(3)
for m in [x["name"] for x in ms if "imagen" in x["name"]][:2]:
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/{m}:predict", headers={"x-goog-api-key": K}, json={"instances": [{"prompt": P}], "parameters": {"sampleCount": 1}}, timeout=300).json()
    res.append(f"{m}: {str(r)[:200]}")
for m in [x["name"] for x in ms if "veo" in x["name"]][:2]:
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/{m}:predictLongRunning", headers={"x-goog-api-key": K}, json={"instances": [{"prompt": P}]}, timeout=300).json()
    res.append(f"{m}: {str(r)[:300]}")
open("out/estudio.md", "w").write("## modelos\n" + "\n".join(L) + "\n\n## pruebas\n" + "\n".join(res))
im = [f for f in os.listdir("out") if f.endswith(".png")]
(Image.open("out/" + im[0]).convert("RGB") if im else Image.new("RGB", (10, 10))).save("out/miniaturas.jpg")
