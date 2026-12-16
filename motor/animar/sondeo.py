# Sondeo: qué modelos de imagen tiene la llave Gemini y qué API exponen los Spaces de TRELLIS.
import os, requests, json
K=os.environ["GEMINI_KEY"].strip()
r=requests.get("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200",headers={"x-goog-api-key":K}).json()
for m in r.get("models",[]):
    n=m["name"]
    if any(x in n for x in ["image","imagen","veo","3d"]): print("MODELO",n,m.get("supportedGenerationMethods"))
from gradio_client import Client
for sp in ["microsoft/TRELLIS.2","trellis-community/TRELLIS","JeffreyXiang/TRELLIS"]:
    try:
        c=Client(sp,verbose=False); print("SPACE",sp); c.view_api(print_info=True)
    except Exception as e: print("SPACE",sp,"FALLA",str(e)[:200])
