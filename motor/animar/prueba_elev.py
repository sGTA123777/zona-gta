# Prueba rápida del video del elevador: tiempos falsos (3 s por plano) y un cuadro clave de cada plano en out/
import json, os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); os.makedirs("out", exist_ok=True)
json.dump({"inicios": [3.0 * i for i in range(10)], "total": 30.5, "duraciones": [2.6] * 10}, open("out/tiempos.json", "w"))
# cuadros: rieles a medias, polea, contrapeso armándose, balanza, cables, justo después del corte, frenado, Otis, puertas abiertas
F = [int(t * 24) for t in (1.0, 5.0, 8.0, 10.2, 13.5, 16.5, 18.75, 22.6, 25.5, 29.6)]
subprocess.run([sys.executable, os.path.join(AQUI, "escena_elev.py")], env=dict(os.environ, FRAMES=",".join(map(str, F)), OUT="out", SAMPLES="32"), check=True)
