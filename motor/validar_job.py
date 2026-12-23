"""Revisa un job.json ANTES de gastar 5-20 min de nube. Las 6 corridas que fallaron del 19 al 21-dic fueron tomas borrosas y frases que no
coincidían con el guion; lo segundo se detecta aquí. Uso: python motor/validar_job.py <id>"""
import json, sys, re, subprocess, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; j = json.load(open(R / "jobs" / sys.argv[1] / "job.json", encoding="utf-8")); E = []; A = []
n = lambda t: re.sub(r"[^\wáéíóúñü]+", " ", t.lower()).strip(); m = j.get("motor")
if j.get("id") != sys.argv[1]: E.append(f'"id" dice {j.get("id")} y la carpeta es {sys.argv[1]}')
if m == "cine":
    if not (R / "jobs" / sys.argv[1] / "edicion.py").exists(): E.append("falta jobs/<id>/edicion.py")
elif m == "caricatura":
    if not (R / "motor/caricatura" / j.get("episodio", "?")).exists(): E.append("no existe el episodio " + str(j.get("episodio")))
    if j.get("duracion", 0) > 25: A.append("dura más de 25 s")
elif m == "escena":
    for c in j.get("cortes", []):
        if c[0] not in j.get("brutas", {}) or c[0] not in j.get("recorte", {}): E.append(f"corte usa {c[0]}, que no está en brutas/recorte")
else:
    txt = n(j.get("texto", "")); pos = 0
    for s in j.get("shots", []):
        k = txt.find(n(s[0]), pos)
        if k < 0: E.append(f'la frase del shot no está en el texto, en ese orden: "{s[0]}"')
        else: pos = k + len(n(s[0]))
        c = s[1].split(":")[1].split("@")[0] if s[1].startswith("clip:") else None
        if c and c not in {**j.get("tomas", {}), **j.get("clips", {})}: E.append(f"la toma '{c}' no existe")
    for t, v in j.get("tomas", {}).items():
        if v[0] not in j.get("brutas", {}) and v[0] not in j.get("fuentes_locales", []): E.append(f"la toma '{t}' usa la fuente '{v[0]}', que no está en brutas")
    p = len(txt.split())
    if p > 65: A.append(f"{p} palabras: pasará de 20 s")
ti = j.get("titulo", "")
if m in (None, "cine", "escena") and not ti: A.append('sin "titulo": el primer cuadro no dice de qué va (una línea corta en minúsculas)')
if len(ti) > 32: A.append(f'el titulo tiene {len(ti)} letras y saldrá chico: déjalo en 32 o menos')
for k, u in {**j.get("brutas", {}), **{f"voz {i}": l["wav"] for i, l in enumerate(j.get("lineas", [])) if l.get("wav")}}.items():
    u = u if isinstance(u, str) else u[0]
    if "github.com" in u and subprocess.run(["curl", "-sfL", "-r", "0-0", "-o", "/dev/null", u]).returncode: E.append(f"no se puede bajar {k}: {u}")
for a in A: print("AVISO:", a)
for e in E: print("ERROR EN JOB:", e)
sys.exit(bool(E))
