# Clips del trabajo actual (ZG_JOB): jobs/<id>/job.json -> "clips": {nombre: [archivo, inicio, centro_x, zoom, (modo), (cortar_abajo 0-0.3)]}
# cortar_abajo (opcional, solo videos horizontales en banda): fracción de la altura que se quita abajo (p. ej. subtítulos de otro canal).
import subprocess, os, sys, json
from concurrent.futures import ThreadPoolExecutor
S = "src_in/"
_j = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "jobs", os.environ["ZG_JOB"], "job.json"), encoding="utf-8"))
C = {k: tuple(v) for k, v in _j["clips"].items()}
ENC = _j.get("encuadre", "auto")   # auto | banda | recorte
_asp = {}
def horizontal(src):
    if src not in _asp:
        wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", S + src], capture_output=True, text=True).stdout.strip().split(",")
        _asp[src] = int(wh[0]) > int(wh[1])
    return _asp[src]
TAPAR = _j.get("tapar", {})   # {archivo: [[y0,y1],...]} franjas (0-1 de alto) que se desenfocan: textos de otros canales
QUITAR = _j.get("quitar_texto", {})   # {archivo: [[y0,y1],...]} borra con IA (inpainting) subtítulos de otros canales
LIMPIO = set(_j.get("audio_juego", []))   # fuentes sin música encima (se usa su audio bajito)
def run(name):
    src, st, cx, z = C[name][:4]; modo = C[name][4] if len(C[name]) > 4 else ENC; d = f"clips/{name}"; os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    cb0 = float(C[name][5]) if len(C[name]) > 5 else 0.0
    vf = (f"fps=30,{'crop=iw:trunc(ih*%.3f/2)*2:0:0,' % (1 - cb0) if cb0 > 0 else ''}scale=-2:{int(1920*z)}:flags=lanczos,crop=1080:1920:'max(0,min(iw-1080,iw*{cx}-540))':'(ih-1920)/2',"
          f"tpad=stop_mode=clone:stop_duration=9,eq=contrast=1.04:saturation=1.06" + (",eq=gamma=%.2f:brightness=0.03" % float(C[name][6]) if len(C[name]) > 6 else ""))
    if modo == "banda" or (modo == "auto" and horizontal(src)):
        # Video horizontal: NO se agranda. Franja nítida (se reduce 1920->1440, se ven 3/4 del ancho) sobre fondo desenfocado.
        cb = float(C[name][5]) if len(C[name]) > 5 else 0.0
        pre = f"crop=iw:trunc(ih*{1 - cb:.3f}/2)*2:0:0," if cb > 0 else ""
        vf = (f"fps=30,{pre}split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=36:2,eq=brightness=-0.13:saturation=1.15[bg];"
              f"[b]scale={int(1600*z)}:-2:flags=lanczos,crop=1080:ih:'max(0,min(iw-1080,iw*{cx}-540))':0,eq=contrast=1.04:saturation=1.06[fg];"
              f"[bg][fg]overlay=0:(H-h)/2,tpad=stop_mode=clone:stop_duration=9")
    bandas = TAPAR.get(src, []) if "[bg]" not in vf else []
    if bandas:
        g = f"[0:v]{vf}[v0]"
        for i, (y0, y1) in enumerate(bandas):
            Y, Hh = int(1920 * y0) // 2 * 2, max(2, int(1920 * (y1 - y0)) // 2 * 2)
            g += f";[v{i}]split[m{i}][c{i}];[c{i}]crop=1080:{Hh}:0:{Y},boxblur=28:3[b{i}];[m{i}][b{i}]overlay=0:{Y}[v{i+1}]"
        vf = g + f";[v{len(bandas)}]null"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(st), "-i", S + src, "-t", "9", "-filter_complex" if ("[bg]" in vf or bandas) else "-vf", vf, "-frames:v", "270", "-q:v", "2", f"{d}/f%04d.jpg"], check=True)
    if QUITAR.get(src):
        import cv2; from limpiar import limpiar
        for f in sorted(os.listdir(d)):
            fp = os.path.join(d, f); cv2.imwrite(fp, limpiar(cv2.imread(fp), QUITAR[src]), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(name, len(os.listdir(d)))
if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex: list(ex.map(run, sys.argv[1:] or list(C)))
