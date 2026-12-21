# Junta las voces en inglés y español en los mismos tiempos de plano (el más largo de los dos por frase).
import json, subprocess
import os
E = json.load(open("out_en/tiempos.json"))
# sin voz en español todavía: se deja espacio para meterla después (el español es ~15 % más largo)
S = json.load(open("out_es/tiempos.json")) if os.path.exists("out_es/tiempos.json") else {"inicios": E["inicios"], "duraciones": [d * 1.15 for d in E["duraciones"]]}
n = len(E["inicios"])
AL = {L: json.load(open(f"out_{L}/alineado.json")) for L in ("en", "es") if os.path.exists(f"out_{L}/alineado.json")}
def habla(L, T, i):   # duración real de la frase: de la primera a la última palabra
    if L in AL: return AL[L]["palabras"][i][-1][1] - AL[L]["palabras"][i][0][0]
    return T["duraciones"][i]
slots = []; t = float(os.environ.get("INICIO", 0))   # INICIO: respiro antes de la primera palabra
for i in range(n):
    slots.append(round(t, 3)); t += max(habla("en", E, i), habla("es", S, i)) + 0.35
total = round(t + 0.5, 3)
json.dump({"inicios": slots, "total": total, "duraciones": [max(habla("en", E, i), habla("es", S, i)) for i in range(n)]}, open("out/tiempos.json", "w"))
for L, T in [(l, t) for l, t in (("en", E), ("es", S)) if os.path.exists(f"out_{l}/voz.wav")]:
    ins, fil, pal = "", "", []
    for i in range(n):
        if L in AL:   # cortes en el punto más silencioso entre frases (alinear.py): nunca dentro de una palabra
            c0, c1 = AL[L]["cortes"][i], AL[L]["cortes"][i + 1]; fw = AL[L]["palabras"][i][0][0]
            # si este idioma es más corto que el otro, no dejar un hueco mudo al final: se habla hasta 8% más lento
            # y se reparte lo que sobra antes y después (máx. 0.3 s antes, para no desfasarse de la imagen)
            h = habla(L, T, i); dmax = max(habla("en", E, i), habla("es", S, i)); st = min(1.087, dmax / h) if h > 0 else 1.0
            off = min(0.3, max(0.0, (dmax - h * st) / 2)) if dmax - h > 0.3 else 0.0
            if st < 1.02: st = 1.0
            ini = slots[i] + off; pre = (fw - c0) * st
            a, d = c0, c1 - c0; dl = max(0, int((ini - pre) * 1000))
            if ini - pre < 0: a = fw - ini / st; d = c1 - a
            pal.append([[round(ini + (x - fw) * st, 3), round(ini + (y - fw) * st, 3)] for x, y in AL[L]["palabras"][i]])
            ds = d * st
            fade = (f"atempo={1 / st:.4f}," if st != 1.0 else "") + f"afade=t=in:d=0.01,afade=t=out:st={max(0, ds - 0.01)}:d=0.01"
        else:
            a = max(0.0, T["inicios"][i] - 0.08)
            fin = T["inicios"][i + 1] - 0.08 if i + 1 < n else T["inicios"][i] + T["duraciones"][i] + 0.6
            d = max(0.2, (T["inicios"][i] + T["duraciones"][i] + fin) / 2 - a) if i + 1 < n else fin - a
            dl = max(0, int((slots[i] - 0.08) * 1000)); fade = f"afade=t=in:d=0.02,afade=t=out:st={max(0, d - 0.04)}:d=0.04"
        ins += f" -ss {a} -t {d} -i out_{L}/voz.wav"
        fil += f"[{i}:a]{fade},adelay={dl}|{dl}[a{i}];"
    fil += "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total}[o]"
    subprocess.run(f"ffmpeg -v error -y{ins} -filter_complex '{fil}' -map '[o]' -ar 48000 -ac 1 out_{L}/voz_fit.wav", shell=True, check=True)
    tf = {"inicios": slots, "total": total, "duraciones": [habla(L, T, i) for i in range(n)]}
    if pal: tf["palabras"] = pal
    json.dump(tf, open(f"out_{L}/tiempos_fit.json", "w"))
print("planos", slots, "total", total)
# golpes y pops sincronizados con la animación de escena3.py
I = slots; D = [(I[i + 1] if i + 1 < n else total) - I[i] for i in range(n)]
GS = os.environ.get("GUION_SFX")   # genérico: el guion trae "sfx": [[tipo, plano, fracción del plano], ...]
if GS and json.load(open(GS)).get("sfx"):
    json.dump([[tp, round(I[p] + fr * D[p], 3)] for tp, p, fr in json.load(open(GS))["sfx"]], open("out/sfx.json", "w")); raise SystemExit
if os.environ.get("SFX") == "elev":   # mismos tiempos que escena_elev.py
    paso = max(0.12, (D[3] - 0.7) / 12)
    sfx = [["golpe", I[1] + 1.5]] + [["tac", I[3] + 0.3 + k * paso + 0.55 * paso] for k in range(12)] + [["golpe", I[6] + 0.55 * D[6]], ["golpe", I[7] + 0.72 * D[7]]]
    json.dump(sfx, open("out/sfx.json", "w")); raise SystemExit
sfx = [["golpe", I[0] + 0.32]]
gap = max(0.28, (D[2] - 0.6) / 5); sfx += [["golpe", I[2] + k * gap + 0.3] for k in range(5)]
sfx += [["pop", I[4] + 0.45], ["pop", I[6] + 0.35], ["golpe", I[6] + 1.05], ["golpe", I[6] + D[6] * 0.55 + 0.45]]
sfx += [["golpe", I[7] + 0.36 + 0.12 * k] for k in range(4)]
json.dump(sfx, open("out/sfx.json", "w"))
