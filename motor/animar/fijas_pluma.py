# Rehace solo algunas fijas del video de la pluma (SOLO = nombres separados por coma).
import os, runpy
os.environ.setdefault("SOLO", "pluma1_tapa,pluma3_costado")
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "escritorio_pluma.py"), run_name="__main__")
