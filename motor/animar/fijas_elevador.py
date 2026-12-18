# Fijas del elevador: corre la escena normal y la del corte de cables
import os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
for fase in os.environ.get("FASES", "normal,corte").split(","):
    subprocess.run([sys.executable, os.path.join(AQUI, "elevador.py")], env=dict(os.environ, FASE=fase, SOLO=os.environ.get("SOLO", "elev3_contrapeso,elev4_freno")), check=True)
