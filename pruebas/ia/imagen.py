# Prueba: ¿la llave gratis de Gemini genera imágenes 9:16? Un solo retrato.
import os, base64, requests, json
K = os.environ["GEMINI_KEY"].strip()
P = ("Photorealistic cinematic vertical portrait photo: a 58 year old african american man with grey stubble beard and short grey hair, "
     "faded white tank top under an open green plaid flannel shirt, thin gold chain, standing on the porch of a worn green house in a 90s "
     "Los Angeles style neighborhood at golden hour, lowrider cars blurred behind, nostalgic warm film grain, shallow depth of field, "
     "emotional mood, original fictional face, no text.")
for m in ["gemini-3.1-flash-image", "gemini-3.1-flash-image-preview", "gemini-2.5-flash-image", "gemini-3-pro-image-preview", "imagen-4.0-fast-generate-001"]:
    if m.startswith("imagen"):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:predict", headers={"x-goog-api-key": K},
                          json={"instances": [{"prompt": P}], "parameters": {"sampleCount": 1, "aspectRatio": "9:16"}}, timeout=300)
    else:
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": K},
                          json={"contents": [{"parts": [{"text": P}]}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "9:16"}}}, timeout=300)
    print(m, r.status_code, r.text[:300].replace("\n", " ") if not r.ok else "OK", flush=True)
    if r.ok:
        j = r.json(); b = None
        if "predictions" in j: b = j["predictions"][0].get("bytesBase64Encoded")
        else:
            for p in j.get("candidates", [{}])[0].get("content", {}).get("parts", []):
                if "inlineData" in p: b = p["inlineData"]["data"]
        if b: open("out/" + m + ".png", "wb").write(base64.b64decode(b)); print("guardada", m); break
