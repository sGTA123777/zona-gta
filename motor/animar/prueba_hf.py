import os, requests
t=os.environ.get("HF_TOKEN","")
print("HF_TOKEN presente:", bool(t))
if t:
    r=requests.get("https://huggingface.co/api/whoami-v2",headers={"Authorization":f"Bearer {t}"},timeout=30)
    print("whoami:", r.status_code, (r.json().get("auth",{}).get("accessToken",{}) or {}).get("role") if r.ok else r.text[:200])
