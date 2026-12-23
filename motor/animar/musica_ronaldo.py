# Música original con instrumentos reales grabados (FluidR3, MIT), compuesta a la medida: cada línea del guion empieza en el tiempo fuerte. Uso: python musica_ronaldo.py tiempos.json salida.wav
import json, sys, subprocess, random, mido
T = json.load(open(sys.argv[1])); I = T["inicios"] + [T["total"] + .4]; R = random.Random(3); EV = []
P, ST, PZ, CE, CJ, CO, GU, CH, BA = range(9); PROG = {P: 0, ST: 48, PZ: 45, CE: 42, CJ: 10, CO: 61, GU: 24, CH: 52, 10: 32}; CHN = {P: 0, ST: 1, PZ: 2, CE: 3, CJ: 4, CO: 5, GU: 6, CH: 7, 10: 10}
N = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11); AC = dict(C=(0, 4, 7), G=(7, 11, 14), Am=(9, 12, 16), F=(5, 9, 12), Dm=(2, 5, 9), E=(4, 8, 11), Em=(4, 7, 11), Gb=(-1, 2, 7))
def no(i, t, n, d, v): EV.append((t + R.uniform(-.006, .006), CHN[i], n, max(.05, d), max(1, min(127, int(v + R.uniform(-4, 4))))))
def dr(t, n, v): EV.append((t + R.uniform(-.004, .004), 9, n, .1, int(v)))
def seg(i, ac, f, frac=(0, 1), bpm=92):
    """reparte los acordes en el tramo y llama f(t, beat, acorde, duración, k)"""
    a, b = I[i] + (I[i + 1] - I[i]) * frac[0], I[i] + (I[i + 1] - I[i]) * frac[1]; n = max(2, round((b - a) * bpm / 60)); q = (b - a) / n
    for k in range(n): f(a + k * q, k, AC[ac[min(len(ac) - 1, k * len(ac) // n)]], q, k / n, k == 0 or k * len(ac) // n != (k - 1) * len(ac) // n)
def arp(oct=60, v=60, pat=(0, 1, 2, 1), prog=P, sub=2):
    def f(t, k, a, q, u, nuevo):
        for j in range(sub): no(prog, t + j * q / sub, oct + a[pat[(k * sub + j) % len(pat)] % 3] + (12 if pat[(k * sub + j) % len(pat)] > 2 else 0), q * 1.6, v + (8 if j == 0 else 0))
        if nuevo: no(prog, t, oct - 24 + a[0] % 12, q * 3, v + 4)
    return f
def pad(prog=ST, oct=60, v=50):
    def f(t, k, a, q, u, nuevo):
        if nuevo: [no(prog, t, oct + x, q * PAD[0] * 1.03, v) for x in a]
    return f
PAD = [4]
def mel(i, notas, prog, v, frac=(0, 1), oct=72):
    a, b = I[i] + (I[i + 1] - I[i]) * frac[0], I[i] + (I[i + 1] - I[i]) * frac[1]; tot = sum(d for _, d in notas); t = a
    for n, d in notas:
        q = d * (b - a) / tot
        if n is not None: no(prog, t, oct + n, q * .98, v)
        t += q
def bat(v=70, fuerte=False):
    def f(t, k, a, q, u, nuevo): dr(t, 36, v if k % 2 == 0 else 0) if k % 2 == 0 else dr(t, 38 if fuerte else 37, v * .8); [dr(t + j * q / 2, 42, v * (.45 if j else .55)) for j in (0, 1)]
    return f
# 0-2 chisme juguetón
seg(0, ["C", "Am", "F", "G"], arp(60, 62, (0, 2, 1, 2), PZ)); seg(0, ["C", "Am", "F", "G"], pad(GU, 48, 42)); mel(0, [(4, 1), (7, 1), (9, .5), (7, .5), (4, 1), (2, 1), (4, 1)], CJ, 58)
seg(1, ["F", "G"], arp(60, 66, (0, 2, 1, 2), PZ)); [no(PZ, I[2] - .42 + j * .14, 67 - j * 3, .12, 74) for j in range(3)]; PAD[0] = 2; seg(2, ["Gb"], pad(ST, 60, 44))
# 3-4 niño solo
PAD[0] = 3; seg(3, ["Am", "F", "C", "G"], arp(57, 50, (0, 2, 3, 2)), bpm=76); seg(3, ["Am", "F", "C", "G"], pad(ST, 48, 34), bpm=76); mel(3, [(4, 2), (0, 1), (2, 1), (4, 2), (-1, 2)], CE, 62, oct=60)
PAD[0] = 4; seg(4, ["Am", "Em"], pad(ST, 48, 38)); seg(4, ["Am", "Em"], lambda t, k, a, q, u, n: (dr(t, 76, 40), dr(t + q / 2, 77, 30), no(P, t, 57 + a[(0, 2, 1, 2)[k % 4]], q * 2, 46)))
# 5-6 van a la puerta
seg(5, ["Dm", "Am", "E"], arp(57, 58, (0, 1, 2, 1), PZ), (0, .84)); seg(5, ["Dm", "Am", "E"], pad(CE, 45, 48), (0, .84)); seg(6, ["F", "C", "Dm", "G"], arp(72, 46, (2, 1, 0, 1), CJ)); PAD[0] = 2; seg(6, ["F", "C", "Dm", "G"], pad(ST, 60, 36))
# 7-9 se abre la puerta
seg(7, ["C", "Gb", "Am", "G"], pad(ST, 60, 56)); seg(7, ["C", "Gb", "Am", "G"], arp(60, 58, (0, 1, 2, 3))); mel(7, [(7, 1.5), (4, .5), (7, 1), (12, 2), (11, 1)], CH, 48)
seg(8, ["F", "G", "C", "C"], pad(ST, 60, 68)); seg(8, ["F", "G", "C", "C"], arp(60, 74, (0, 1, 2, 3))); seg(8, ["F", "G", "C", "C"], bat(62)); mel(8, [(9, 1), (12, 1), (11, 1), (14, 1), (12, 2), (16, 1.6)], ST, 72); seg(9, ["Am", "F", "G"], arp(60, 76, (0, 2, 1, 2), GU)); seg(9, ["Am", "F", "G"], bat(74, True)); seg(9, ["Am", "F", "G"], pad(ST, 60, 58))
# 10 el mejor momento
seg(10, ["F", "G"], pad(ST, 60, 74), (0, .42)); seg(10, ["F", "G"], lambda t, k, a, q, u, n: [dr(t + j * q / 4, 38, 40 + 60 * (u + j / 40)) for j in range(4)], (0, .42)); dr(I[10] + .42 * (I[11] - I[10]), 49, 105); seg(10, ["C", "G", "Am", "F"], pad(ST, 60, 90), (.42, 1)); seg(10, ["C", "G", "Am", "F"], pad(CO, 48, 82), (.42, 1)); seg(10, ["C", "G", "Am", "F"], bat(96, True), (.42, 1)); mel(10, [(12, 1), (14, 1), (16, 1.5), (14, .5), (12, 1)], CO, 90, (.42, 1), 60)
# 11 las busca... y cerrado
seg(11, ["Am", "F"], arp(60, 58), (0, .48)); seg(11, ["Am", "F"], pad(ST, 60, 48), (0, .48)); seg(11, ["Dm", "E"], pad(ST, 48, 40), (.48, 1)); mel(11, [(9, 2), (5, 1), (4, 2.5)], P, 54, (.48, 1), 60)
# 12-15 esperanza y cierre
seg(12, ["F", "C", "G", "Am"], arp(60, 58, (0, 1, 2, 3))); seg(12, ["F", "C", "G", "Am"], pad(ST, 60, 50)); mel(12, [(9, 1), (7, 1), (4, 1), (7, 1), (11, 1), (12, 2)], CE, 60, oct=60); PAD[0] = 2.5; seg(13, ["G"], pad(ST, 60, 66)); seg(13, ["G"], arp(67, 66, (0, 1, 2, 3), sub=4)); PAD[0] = 2; seg(14, ["C", "F"], pad(ST, 60, 74)); seg(14, ["C", "F"], pad(CH, 60, 58)); seg(14, ["C", "F"], arp(60, 66, (0, 1, 2, 3))); mel(14, [(16, 1), (14, .5), (12, .5), (9, 2)], ST, 74)
seg(15, ["G", "C"], arp(60, 54, (0, 1, 2, 3))); seg(15, ["G", "C"], pad(ST, 60, 48)); mel(15, [(4, 1), (7, 1), (12, 2)], CJ, 56)
mf = mido.MidiFile(ticks_per_beat=1000); tk = mido.MidiTrack(); mf.tracks.append(tk); tk.append(mido.MetaMessage("set_tempo", tempo=1000000)); [tk.append(mido.Message("program_change", channel=c, program=PROG[i])) for i, c in CHN.items() if i in PROG]
for c, r in ((0, 50), (1, 80), (3, 70), (4, 70), (5, 70), (7, 90)): tk.append(mido.Message("control_change", channel=c, control=91, value=r))
M = []
for t, c, n, d, v in EV:
    if v > 0: M += [(max(0, t), 1, c, n, v), (max(0, t + d), 0, c, n, 0)]
M.sort(); u = 0
for t, on, c, n, v in M: k = int(t * 1000); tk.append(mido.Message("note_on" if on else "note_off", channel=c, note=int(n), velocity=v, time=max(0, k - u))); u = max(u, k)
mf.save("/tmp/m.mid"); subprocess.run(f"fluidsynth -ni -g .7 -r 48000 -F /tmp/m.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 /tmp/m.mid >/dev/null 2>&1; ffmpeg -v error -y -i /tmp/m.wav -af 'highpass=f=45,loudnorm=I=-16:TP=-2:LRA=14,afade=t=out:st={T['total'] - .5}:d=0.8,atrim=0:{T['total'] + .3}' -ar 48000 {sys.argv[2]}", shell=True, check=True); print("música lista", len(EV))
