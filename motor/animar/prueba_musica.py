import subprocess, sys, os
os.makedirs("out", exist_ok=True)
subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "musica_cc0.py"), "out/musica.mp3"])
open("out/ok.txt", "w").write("ok")
