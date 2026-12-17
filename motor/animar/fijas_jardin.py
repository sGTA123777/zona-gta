# Imágenes fijas del primer video (silla en el jardín brillante): hoyo, pila, lluvia, muchas sillas.
import os, runpy
os.environ["FIJAS"] = "1"
os.environ.setdefault("SOLO", "fija1_hoyo,fija3_lluvia")  # solo las tomas que se corrigieron
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jardin_silla.py"), run_name="__main__")
