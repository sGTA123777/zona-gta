# Fijas del elevador: corre la escena normal y la del corte de cables
import os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
for fase in ("normal", "corte"):
    subprocess.run([sys.executable, os.path.join(AQUI, "elevador.py")], env=dict(os.environ, FASE=fase), check=True)
