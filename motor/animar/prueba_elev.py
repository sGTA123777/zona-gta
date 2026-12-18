# Prueba rápida del video del elevador: tiempos falsos (3 s por plano) y un cuadro clave de cada plano en out/
import json, os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); os.makedirs("out", exist_ok=True)
json.dump({"inicios": [3.0 * i for i in range(10)], "total": 30.5, "duraciones": [2.6] * 10}, open("out/tiempos.json", "w"))  # 3 s por plano
# cuadros: rieles a medias, polea, contrapeso armándose, balanza, cables, justo después del corte, frenado, Otis, puertas abiertas
F = [int(t * 24) for t in (4.5, 10.8, 11.5, 22.8)]
subprocess.run([sys.executable, os.path.join(AQUI, "escena_elev.py")], env=dict(os.environ, FRAMES=",".join(map(str, F)), OUT="out", SAMPLES="32"), check=True)
