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
        a = T["inicios"][i]; d = T["duraciones"][i] + 0.06
        ins += f" -ss {a} -t {d} -i out_{L}/voz.wav"
        fil += f"[{i}:a]afade=t=out:st={max(0, d - 0.05)}:d=0.05,adelay={int(slots[i] * 1000)}|{int(slots[i] * 1000)}[a{i}];"
    fil += "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total}[o]"
    subprocess.run(f"ffmpeg -v error -y{ins} -filter_complex '{fil}' -map '[o]' -ar 48000 -ac 1 out_{L}/voz_fit.wav", shell=True, check=True)
    json.dump({"inicios": slots, "total": total, "duraciones": T["duraciones"]}, open(f"out_{L}/tiempos_fit.json", "w"))
print("planos", slots, "total", total)
# golpes y pops sincronizados con la animación de escena3.py
I = slots; D = [(I[i + 1] if i + 1 < n else total) - I[i] for i in range(n)]
sfx = [["golpe", I[0] + 0.32]]
gap = max(0.28, (D[2] - 0.6) / 5); sfx += [["golpe", I[2] + k * gap + 0.3] for k in range(5)]
sfx += [["pop", I[4] + 0.45], ["pop", I[6] + 0.35], ["golpe", I[6] + 1.05], ["golpe", I[6] + D[6] * 0.55 + 0.45]]
sfx += [["golpe", I[7] + 0.36 + 0.12 * k] for k in range(4)]
json.dump(sfx, open("out/sfx.json", "w"))
