# Imágenes fijas del primer video (silla en el jardín brillante): hoyo, pila, lluvia, muchas sillas.
import os, runpy
os.environ["FIJAS"] = "1"
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jardin_silla.py"), run_name="__main__")
