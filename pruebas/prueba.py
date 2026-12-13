# 13-dic: bajar arte oficial de GTA VI (referencia de caras para Gemini)
import subprocess, os
os.makedirs("out", exist_ok=True)
for n, u in [("poster", "https://www.rockstargames.com/VI/_next/static/media/poster_full.0az_iud2g3y4j.jpg"),
             ("trailer", "https://www.rockstargames.com/VI/_next/static/media/launch-trailer.0.fbrrtu5j-9_.jpg")]:
    print(n, subprocess.run(["curl", "-sSL", "-A", "Mozilla/5.0", "-o", f"out/{n}.jpg", u]).returncode, os.path.getsize(f"out/{n}.jpg") if os.path.exists(f"out/{n}.jpg") else 0)
