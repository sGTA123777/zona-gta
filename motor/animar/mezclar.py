# Junta las voces en inglés y español en los mismos tiempos de plano (el más largo de los dos por frase).
import json, subprocess
import os
E = json.load(open("out_en/tiempos.json"))
# sin voz en español todavía: se deja espacio para meterla después (el español es ~15 % más largo)
S = json.load(open("out_es/tiempos.json")) if os.path.exists("out_es/tiempos.json") else {"inicios": E["inicios"], "duraciones": [d * 1.15 for d in E["duraciones"]]}
n = len(E["inicios"]); slots = []; t = 0.0
for i in range(n):
    slots.append(round(t, 3)); t += max(E["duraciones"][i], S["duraciones"][i]) + 0.3
total = round(t + 0.5, 3)
json.dump({"inicios": slots, "total": total, "duraciones": [max(a, b) for a, b in zip(E["duraciones"], S["duraciones"])]}, open("out/tiempos.json", "w"))
for L, T in [(l, t) for l, t in (("en", E), ("es", S)) if os.path.exists(f"out_{l}/voz.wav")]:
    ins, fil = "", ""
    for i in range(n):
        # se corta en medio del silencio que sigue a la frase (nunca al ras de la última palabra)
        a = max(0.0, T["inicios"][i] - 0.08)
        fin = T["inicios"][i + 1] - 0.08 if i + 1 < n else T["inicios"][i] + T["duraciones"][i] + 0.6
        d = max(0.2, (T["inicios"][i] + T["duraciones"][i] + fin) / 2 - a) if i + 1 < n else fin - a
        dl = max(0, int((slots[i] - 0.08) * 1000))
        ins += f" -ss {a} -t {d} -i out_{L}/voz.wav"
        fil += f"[{i}:a]afade=t=in:d=0.02,afade=t=out:st={max(0, d - 0.04)}:d=0.04,adelay={dl}|{dl}[a{i}];"
    fil += "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total}[o]"
    subprocess.run(f"ffmpeg -v error -y{ins} -filter_complex '{fil}' -map '[o]' -ar 48000 -ac 1 out_{L}/voz_fit.wav", shell=True, check=True)
    json.dump({"inicios": slots, "total": total, "duraciones": T["duraciones"]}, open(f"out_{L}/tiempos_fit.json", "w"))
print("planos", slots, "total", total)
# golpes y pops sincronizados con la animación de escena3.py
I = slots; D = [(I[i + 1] if i + 1 < n else total) - I[i] for i in range(n)]
if os.environ.get("SFX") == "elev":   # mismos tiempos que escena_elev.py
    paso = max(0.12, (D[3] - 0.7) / 12)
    sfx = [["golpe", I[1] + 1.5]] + [["pop", I[3] + 0.3 + k * paso + 0.18] for k in range(0, 12, 3)] + [["golpe", I[6] + 0.55 * D[6]], ["golpe", I[7] + 0.72 * D[7]]]
    json.dump(sfx, open("out/sfx.json", "w")); raise SystemExit
sfx = [["golpe", I[0] + 0.32]]
gap = max(0.28, (D[2] - 0.6) / 5); sfx += [["golpe", I[2] + k * gap + 0.3] for k in range(5)]
sfx += [["pop", I[4] + 0.45], ["pop", I[6] + 0.35], ["golpe", I[6] + 1.05], ["golpe", I[6] + D[6] * 0.55 + 0.45]]
sfx += [["golpe", I[7] + 0.36 + 0.12 * k] for k in range(4)]
json.dump(sfx, open("out/sfx.json", "w"))
