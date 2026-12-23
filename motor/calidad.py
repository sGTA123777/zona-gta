#!/usr/bin/env python3
"""python3 calidad.py <short.mp4> [informe.md]  -> avisos medibles antes de publicar. No bloquea nada.
Umbrales: medición del 23-dic-2026 (17 Shorts propios contra 32 virales de GTA). Son alarmas, no promesas de vistas."""
import sys, re, subprocess, pathlib
import numpy as np
AN, AL, FPS = 108, 192, 10

def medir(f):
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"fps={FPS},scale={AN}:{AL},format=gray", "-f", "rawvideo", "-"],
                           capture_output=True, check=True).stdout
    g = np.frombuffer(crudo, np.uint8).reshape(-1, AL, AN).astype(np.int16)
    luz = g.mean(axis=(1, 2))
    quieto, peor = 0, 0
    for d in np.abs(np.diff(g, axis=0)).mean(axis=(1, 2)):
        quieto = quieto + 1 if d < .6 else 0
        peor = max(peor, quieto)
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vn", "-af", "ebur128,silencedetect=n=-35dB:d=0.6", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    ultimo = lambda patron: float(re.findall(patron, e)[-1]) if re.findall(patron, e) else None
    return dict(dur=len(g) / FPS, luz0=float(luz[:FPS // 2].mean()), luz=float(luz.mean()), quieto=peor / FPS,
                lufs=ultimo(r"I:\s+(-?[\d.]+) LUFS"), lra=ultimo(r"LRA:\s+([\d.]+) LU"),
                silencio=max([float(x) for x in re.findall(r"silence_duration: ([\d.]+)", e)] or [0]))

def avisos(m):
    a = []
    if m["dur"] > 30: a.append(f"Dura {m['dur']:.0f} s: tus Shorts de más de 30 s no han pasado de 2,302 vistas.")
    if m["luz0"] < 60: a.append(f"El arranque está oscuro (brillo {m['luz0']:.0f} de 255; virales: mediana 130, con imágenes de juego 89).")
    if m["luz"] < 55: a.append(f"Todo el video está oscuro (brillo {m['luz']:.0f}; virales con imágenes de juego: 83).")
    if m["quieto"] > 2.5: a.append(f"Hay {m['quieto']:.1f} s con la imagen casi quieta.")
    if m["silencio"] > 1: a.append(f"Hay un silencio de {m['silencio']:.1f} s.")
    if m["lufs"] is not None and not -17 <= m["lufs"] <= -9: a.append(f"Volumen {m['lufs']:.1f} LUFS (normal: entre -15 y -10).")
    if m["lra"] is not None and m["lra"] < 2: a.append(f"Audio plano (rango {m['lra']:.1f} LU; virales: mediana 3.6). Baja la música para que golpes y remate se noten.")
    return a

def main():
    f = sys.argv[1]
    m = medir(f); a = avisos(m)
    txt = "# Control de calidad\n\n" + ", ".join(f"{k}={v:.1f}" for k, v in m.items() if v is not None) + "\n\n"
    txt += "\n".join(f"- AVISO: {x}" for x in a) if a else "- Sin avisos medibles."
    txt += "\n\nRevisa a ojo cuadro_inicial.jpg: ¿se entiende de qué va sin sonido y sin esperar?\n"
    if len(sys.argv) > 2:
        sal = pathlib.Path(sys.argv[2]); sal.write_text(txt, encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3", str(sal.with_name("cuadro_inicial.jpg"))])
    print(txt)

if __name__ == "__main__": main()
