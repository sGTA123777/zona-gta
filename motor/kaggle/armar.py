"""Mete las tomas de jobs/<id>/tomas_ia.json en el script de Kaggle (línea 3 de jobs/kaggle.txt; si no hay, no hace nada)."""
import json
l = open("jobs/kaggle.txt").read().split()
if len(l) > 2:
    p = "motor/kaggle/" + l[0]; s = open(p).read(); open(p, "w").write(s.replace("__TOMAS__", json.dumps(json.load(open(f"jobs/{l[2]}/tomas_ia.json")))))
