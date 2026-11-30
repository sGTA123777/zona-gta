# Hoja de cuadros de cada fuente (cada 1 s) para escoger los cortes:  python ver.py <id>
import sys, os, json, subprocess, pathlib
vid = sys.argv[1]; R = pathlib.Path(__file__).resolve().parent.parent
job = json.load(open(R / "jobs" / vid / "job.json", encoding="utf-8")); out = R / "out"; out.mkdir(exist_ok=True)
os.makedirs("/tmp/src", exist_ok=True)
for nombre, url in job["fuentes"].items():
    dst = f"/tmp/src/{nombre}"
    if "storage.googleapis.com" in url or url.endswith(".mp4"): subprocess.run(["curl", "-sSfL", "-o", dst, url], check=True)
    else: subprocess.run(["yt-dlp", "-q", "-f", "bv*+ba/b", "--merge-output-format", "mp4", "-o", dst, url], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst], capture_output=True, text=True).stdout.strip() or 0)
    base = nombre.rsplit(".", 1)[0]; paso = 1 if dur <= 120 else 2
    vf = f"fps=1/{paso},scale=320:-2,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{{eif\\:t\\:d}}s':x=6:y=6:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.6"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-vf", vf + ",tile=6x5", f"{out}/hoja_{base}_%02d.jpg"], check=True)
    print(nombre, round(dur, 1), "s")
# Opcional: cuadros sueltos en resolución completa (para miniaturas): "fotos": [["archivo.mp4", segundo], ...]
for nombre, seg in job.get("fotos", []):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(seg), "-i", f"/tmp/src/{nombre}", "-frames:v", "1", "-q:v", "1",
                    f"{out}/foto_{nombre.rsplit('.', 1)[0]}_{seg}.jpg"], check=True)
    print("foto", nombre, seg)
# Opcional: volumen por segundo de una canción (para escoger song_start): "audio": ["archivo.mp4", ...]
for nombre in job.get("audio", []):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"/tmp/src/{nombre}", "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True)
    import array, math
    a = array.array("h", r.stdout); n = 8000; filas = []
    for s in range(len(a) // n):
        seg = a[s*n:(s+1)*n]; rms = math.sqrt(sum(x*x for x in seg[::4]) / (n/4)) or 1
        filas.append(f"{s:4d}s {20*math.log10(rms/32768):6.1f} dB " + "#" * max(0, int(60 + 20*math.log10(rms/32768))))
    open(f"{out}/audio_{nombre.rsplit('.', 1)[0]}.txt", "w").write("\n".join(filas)); print("audio", nombre, len(filas), "s")
# Opcional: transcribir lo que se dice (voz/diálogos) con marca de tiempo: "transcribir": ["archivo.mp4", ...]
if job.get("transcribir"):
    import sys as _s; _s.path.insert(0, str(R / "motor"))
    import asr, numpy as np, soundfile as sf
    for nombre in job["transcribir"]:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"/tmp/src/{nombre}", "-vn", "-ac", "1", "-ar", "16000", "/tmp/a.wav"], check=True)
        a, sr = sf.read("/tmp/a.wav", dtype="float32"); filas = []
        for i0 in range(0, len(a), sr * 20):   # trozos de 20 s
            txt, tok, ts = asr.transcribe(a[i0:i0 + sr * 20], sr)
            if txt.strip(): filas.append(f"[{i0 // sr:4d}s] {txt.strip()}")
        open(f"{out}/texto_{nombre.rsplit('.', 1)[0]}.txt", "w").write("\n".join(filas) or "(sin voz)"); print("texto", nombre, len(filas))
