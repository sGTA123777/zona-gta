#!/usr/bin/env python3
"""Pre-recorta tomas 9:16 nítidas y las sube a la rama ref-videos. UN comando.

Uso:  python3 motor/tomas.py tomas.json [nombre ...]
tomas.json = {"dir": "p51", "fuentes": {"v1": "/ruta/v1.mp4"},
              "tomas": {"hook": ["v1", 49.6, 1180, 0, 900, 4]}}
  toma = [fuente, segundo, centro_x_px, y0, alto, duracion, "seguir"|"", "panel"|"full"]
  REGLA encuadre: "full" (vertical completo) para primeros planos / una persona que llena el cuadro;
  "panel" (4:5 con fondo desenfocado, menos zoom) para escenas abiertas, grupos, vehículos, mapas.
Salida: /tmp/tomas/<dir>/hoja.jpg (hoja de cuadros) + URLs listas para job.json
"""
import json, os, subprocess, sys

cfg = json.load(open(sys.argv[1])); solo = sys.argv[2:]
d = cfg["dir"]; out = f"/tmp/tomas/{d}"; os.makedirs(out, exist_ok=True)
Q = "hqdn3d=1.5:1.5:4:4,cas=0.65"
BORR = []
LUZ = float(cfg.get("luz", 92))   # 23-dic: brillo al que se aclaran solas las tomas oscuras (revisar.py marca OSCURO abajo de 85). "luz": 0 = apagado
def a_mano(b): return f"eq=brightness={b * 0.35:.3f}:contrast={1 + b * 0.5:.3f}:saturation={1 + b * 0.6:.3f}:gamma={1 + b:.3f},"
def filtro_luz(b): return f"curves=all='0/0 0.07/0.055 0.28/{.28 + .26 * b:.3f} 0.6/{.6 + .2 * b:.3f} 1/1',eq=saturation={1 + b * 0.15:.2f}," if b else ""   # sube los medios y deja el negro negro (sin velo gris)
def medir_luz(src, t, dur, rec, b=0):   # brillo medio de la parte que se va a ver, en 4 cuadros repartidos
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-t", str(dur), "-i", src, "-vf", f"fps={4 / dur:.4f},crop={rec},scale=90:90," + filtro_luz(b) + "format=gray",
                        "-f", "rawvideo", "-"], capture_output=True).stdout
    return sum(r) / max(1, len(r))
def aclarar(src, t, dur, rec):
    """Cuánto subir los medios (0-1). Si ni con 1 llega, la toma no sirve: mejor cambiarla."""
    y0_ = medir_luz(src, t, dur, rec)
    if not LUZ or y0_ >= 85: return 0, y0_, y0_
    for b in (.15, .3, .45, .6, .75, .9, 1):
        y = medir_luz(src, t, dur, rec, b)
        if y >= LUZ: break
    return b, y0_, y
for n, v in cfg["tomas"].items():
    if solo and n not in solo: continue
    s, t, cx, y0, h = v[:5]; dur = v[5] if len(v) > 5 else 4
    src = cfg["fuentes"][s]
    W, H = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                     "stream=width,height", "-of", "csv=p=0", src]).decode().split()[0].split(",")[:2])
    w = int(h * 9 / 16) // 2 * 2; h = h // 2 * 2; x = max(0, min(W - w, int(cx - w / 2)))
    xs = str(x)
    if len(v) > 6 and v[6] == "seguir":   # encuadre que sigue la acción (movimiento), suave
        import numpy as np
        pts = []
        for k in np.arange(0, dur + 0.01, 0.5):
            r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t + k:.2f}", "-i", src, "-frames:v", "2",
                                "-vf", "scale=320:-2,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
            hh = len(r) // 640
            if hh < 4: continue
            a = np.frombuffer(r[:320 * hh * 2], np.uint8).reshape(2, hh, 320).astype(float)
            e = np.abs(a[1] - a[0]).sum(0); e = np.convolve(e, np.ones(25) / 25, "same")
            if e.sum() < 50: pts.append((k, cx)); continue
            mx = float((e * np.arange(320)).sum() / e.sum()) * W / 320
            pts.append((k, 0.6 * mx + 0.4 * cx))   # mezcla con el centro que escogí
        if len(pts) > 1:
            sm = [pts[0][1]]
            for _, val in pts[1:]: sm.append(sm[-1] * 0.6 + val * 0.4)   # suavizado tipo camarógrafo
            xs_ = [max(0, min(W - w, int(c - w / 2))) for c in sm]
            ex = str(xs_[-1])
            for (k, _), xa, xb in reversed(list(zip(pts[:-1], xs_[:-1], xs_[1:]))):
                ex = f"if(lt(t,{k + 0.5:.2f}),{xa}+({xb}-{xa})*(t-{k:.2f})/0.5,{ex})"
            xs = f"'{ex}'"
    Q2 = Q
    modo = v[7] if len(v) > 7 else ("panel" if cfg.get("panel") else "full")
    vis = {"panel": int(h * 4 / 5), "ancho": min(W, int(h * 16 / 9))}.get(modo, w) // 2 * 2   # ancho que se ve de verdad
    if len(v) > 8 and v[8] is not None: b = float(v[8]); Q2 = (a_mano(b) if b else "") + Q   # 20-dic: 9º valor = aclarar a mano (0 = déjala oscura a propósito)
    else:
        b, ya, yb = aclarar(src, t, dur, f"{vis}:{h}:{max(0, min(W - vis, int(cx - vis / 2)))}:{y0}")
        if b: print(f"luz {n}: {ya:.0f} -> {yb:.0f}" + ("  SIGUE OSCURA: cambia la toma" if yb < 85 else ""))
        Q2 = filtro_luz(b) + Q
    vf = f"crop={w}:{h}:{xs}:{y0},scale=1080:1920:flags=lanczos,{Q2},setsar=1,fps=30,format=yuv420p"
    if modo == "panel":   # menos zoom: panel 4:5 nítido al centro + fondo del mismo clip desenfocado
        pw = int(h * 4 / 5) // 2 * 2; px = max(0, min(W - pw, int(cx - pw / 2)))
        vf = (f"split[a][b];[a]crop={pw}:{h}:{px}:{y0},scale=1080:1350:flags=lanczos,{Q2}[fg];"
              f"[b]crop={w}:{h}:{x}:{y0},scale=1080:1920,boxblur=30:3,eq=brightness=-0.12[bg];"
              f"[bg][fg]overlay=0:285,setsar=1,fps=30,format=yuv420p,tpad=stop_mode=clone:stop_duration=2")
    if modo == "ancho":   # 20-dic: cuadro 16:9 completo al centro (reducido, nítido aunque la fuente sea 720p) + fondo desenfocado
        aw = min(W, int(h * 16 / 9)) // 2 * 2; ax = max(0, min(W - aw, int(cx - aw / 2)))   # alto < fuente = recorta (p. ej. quitar una marca de agua)
        fh = int(1080 * h / aw) // 2 * 2
        vf = (f"split[a][b];[a]crop={aw}:{h}:{ax}:{y0},scale=1080:{fh}:flags=lanczos,{Q2}[fg];"
              f"[b]crop={w}:{h}:{x}:{y0},scale=1080:1920,boxblur=30:3,eq=brightness=-0.12[bg];"
              f"[bg][fg]overlay=0:{(1920 - fh) // 2},setsar=1,fps=30,format=yuv420p,tpad=stop_mode=clone:stop_duration=2")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-t", str(dur), "-i", src, "-filter_complex" if modo in ("panel", "ancho") else "-vf", vf,
                    "-c:a", "aac", "-b:a", "160k", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                    f"{out}/{n}.mp4"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "1", "-i", f"{out}/{n}.mp4", "-frames:v", "1",
                    "-vf", f"scale=160:-1,drawtext=text={n}:fontcolor=yellow:fontsize=16:x=3:y=3",
                    f"{out}/p_{n}.jpg"], check=True)
    # control de nitidez: fuente chica o recorte muy ampliado = borroso
    fr = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "1.5", "-i", f"{out}/{n}.mp4", "-frames:v", "1",
                         "-vf", "scale=1080:1920,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    try:  # detalle fino real: cuánto se pierde al reducir 4x (lo borroso/reescalado casi no pierde)
        import numpy as np
        a = np.frombuffer(fr, np.uint8).reshape(1920, 1080).astype(float)
        u = np.repeat(np.repeat(a.reshape(480, 4, 270, 4).mean(axis=(1, 3)), 4, 0), 4, 1)
        nit = float(np.abs(a - u).mean() / (a.std() + 1e-6) * 100)
    except Exception:
        nit = -1
    if modo == "ancho": malo = W < 1000 or h < 540   # se ve reducido (ancho ≤ fuente): nítido aunque la fuente sea 720p
    else: malo = H < 1080 or h < 700 or (0 <= nit < 2.4 and not b)   # aclarado: la medida de detalle baja aunque la fuente sea 1080p
    print(f"{'BORROSO' if malo else 'ok'} {n}: fuente {W}x{H}, recorte alto {h}, nitidez {nit:.1f} (min 2.4)")
    if malo: BORR.append(n)
if BORR: print("REEMPLAZAR estas tomas (buscar clip 1080p+ o recortar menos):", " ".join(BORR))
ps = sorted(f for f in os.listdir(out) if f.startswith("p_"))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-pattern_type", "glob", "-i", f"{out}/p_*.jpg",
                "-vf", f"tile={len(ps)}x1", "-frames:v", "1", f"{out}/hoja.jpg"])
if os.environ.get("TOMAS_LOCAL"):   # 11-dic: dentro del workflow short (preparar_job.py) no se sube nada
    print(f"hoja: {out}/hoja.jpg"); sys.exit(0)
rv = "/tmp/rv"
if not os.path.isdir(rv):
    subprocess.run(["git", "-C", os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "worktree", "add", "-f", rv, "origin/ref-videos"], capture_output=True)
os.makedirs(f"{rv}/{d}", exist_ok=True)
subprocess.run(f"cp {out}/*.mp4 {rv}/{d}/ && cd {rv} && git add {d} && git commit -qm 'tomas {d}' && git pull -q --rebase origin ref-videos "
               f"&& git push -q origin HEAD:ref-videos", shell=True)
print(f"hoja: {out}/hoja.jpg")
for n in cfg["tomas"]:
    print(f'"https://github.com/sGTA123777/zona-gta/raw/ref-videos/{d}/{n}.mp4"')
