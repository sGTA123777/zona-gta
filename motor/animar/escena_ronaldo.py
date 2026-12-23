"""Ronaldo y las hamburguesas. Uso: A=0 B=59 OUT=frames python escena_ronaldo.py  |  FIJAS="0:.3,5:.7" OUT=dir python escena_ronaldo.py
   Estilo cómic (set_comic) + personajes 3D con gestos (actor). Tomas = una por línea del guion; CORTES = cambios de cámara dentro de la toma (fracción)."""
import os, sys, json, math, random, bpy, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import actor; from actor import Actor, mezcla, RELOJ; from set_comic import *; import set_comic as C
DOBLE = os.environ.get("DOBLE"); sen = math.sin
def A_(n, **k): return Actor(n if os.path.isdir(os.path.join(actor.PER, n)) else DOBLE or n)
def parp(t, f=0., e="normal", c="parpado"): q = (t * .9 + f) % 3.1; return c if q < .10 else e
def habla(t, f=0., a="habla", b="normal"): q = sen(t * 13 + f) + sen(t * 7.7 + f * 2) + .3; return a if q > .1 else b
CORTES = {0: [(0,), (.62,)], 3: [(0,), (.36,), (.72,)], 5: [(0,), (.70,)], 6: [(0,), (.42,)], 8: [(0,), (.42,)], 10: [(0,), (.42,)], 11: [(0,), (.48,)], 14: [(0,), (.45,)]}
# ---------- utilería
def hamburguesa(p=(0, 0, 0), r=.085, padre=None, envuelta=True, mordida=False):
    n = nodo(p, padre=padre); t = .005
    torno([(.001, 0), (r * .92, 0), (r, r * .10), (r * .96, r * .22), (.001, r * .24)], (0, 0, -r * .52), "e8a44a", n, tinta=t); torno([(.001, 0), (r * 1.05, 0), (r * 1.06, r * .22), (.001, r * .24)], (0, 0, -r * .26), "6b3420", n, tinta=t)
    vs = [];  k = 26; [vs.append((math.cos(a) * r * (1.10 + .07 * (i % 2)), math.sin(a) * r * (1.10 + .07 * (i % 2)), r * (.02 + .05 * (i % 2)))) for i in range(k) for a in (2 * math.pi * i / k,)]; obj("lechuga", vs + [(x, y, z + r * .10) for x, y, z in vs], [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], mat("7ed13a"), n, t); caja((0, 0, r * .13), (r * .84, r * .84, r * .035), "ffc531", n, tinta=t)
    torno([(.001, 0), (r, 0), (r * 1.02, r * .10)] + [(r * math.cos(a), r * .10 + r * .62 * math.sin(a)) for a in (.35, .7, 1.05, 1.35)] + [(.001, r * .73)], (0, 0, r * .19), "efac50", n, tinta=t); rr = random.Random(5)
    for _ in range(22): a, b = rr.uniform(0, 6.28), rr.uniform(.15, .8); q = math.sqrt(max(0, 1 - b * b)); bola((math.cos(a) * r * b, math.sin(a) * r * b, r * .19 + r * .10 + r * .64 * q), r * .045, "fff2cf", n, 0)
    if envuelta: torno([(r * .55, -r * .72), (r * 1.06, -r * .60), (r * 1.16, -r * .15), (r * 1.10, r * .02), (r * 1.06, -r * .1), (r * .5, -r * .70)], (0, 0, 0), "fbf4e4", n, tinta=t, n=14)
    return n
def bolsa(p=(0, 0, 0), padre=None):
    n = nodo(p, padre=padre); caja((0, 0, 0), (.115, .075, .15), "c98f55", n, tinta=.006, bisel=.004); k = 14; ps = []
    for i in range(k): ps += [(-.115 + .23 * i / (k - 1), -.0755, .15 - (.022 if i % 2 else 0))]
    plano((0, -.079, .01), .05, .05, "f6e3c0", n); return n
def balon(p, r=.11, padre=None):
    n = nodo(p, padre=padre); bola((0, 0, 0), r, "f5f2ea", n, .006)
    for v in ((0, -1, 0), (.85, -.35, .4), (-.85, -.35, .4), (0, -.35, .93), (.55, -.35, -.75), (-.55, -.35, -.75), (0, .9, .4)): v = V(v).normalized(); o = torno([(.001, 0), (r * .36, 0), (r * .36, .004), (.001, .004)], (0, 0, 0), "232030", n, 5, 0); o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.location = v * (r - .0015)
    return n
def pon(o, m, off=(0, 0, 0)): o.matrix_world = Mx.Translation(m) if isinstance(m, V) else m @ Mx.Translation(V(off))
def entre_manos(o, a, off=(0, 0, 0)): bpy.context.view_layer.update(); w = a.n.matrix_world; p = (w @ (a.M["hand_r"] @ a.J["dedos_r"]) + w @ (a.M["hand_l"] @ a.J["dedos_l"])) / 2; o.location = p + (w.to_3x3() @ V(off)); o.rotation_euler = a.n.rotation_euler
def sostiene(a, y=.27, z=.62, sep=.085, sube=0.): A = a.alto; return dict(mi=(-sep, -y, z * A + sube), md=(sep, -y, z * A + sube), ci=(-.9, .5, -.6), cd=(.9, .5, -.6), di=(.25, -1, .15), dd=(-.25, -1, .15), gi=20, gd=-20)
# ---------- callejón: puerta de atrás del restaurante, de noche
def callejon(abre=0., lluv=False):
    """la puerta está en x=0, y=0 (muro mira a -y)"""
    n = nodo(); ladrillos((0, 0, 1.9), 4.2, 1.9, padre=n, huecos=((-.62, .62, 0, 2.3),)); plano((0, -3.5, 0), 4.6, 3.6, "4a4560", n, 'z')
    for x, y, rx, ry in ((-.9, -1.5, .7, .28), (1.4, -2.4, .9, .3), (.2, -3.2, .5, .16)): vs = [(x + rx * math.cos(a) * (1 + .12 * sen(3 * a)), y + ry * sen(a), .004) for a in [i * 2 * math.pi / 26 for i in range(26)]]; obj("charco", vs, [tuple(range(26))], mat("6f7fb8"), n, 0)
    m = "3f6d63"; [caja(c, r, "2c2838", n) for c, r in (((-.60, -.04, 1.14), (.05, .07, 1.17)), ((.60, -.04, 1.14), (.05, .07, 1.17)), ((0, -.04, 2.30), (.65, .07, .05)))]
    p = nodo((-.55, -.03, 0), 0, n); caja((.55, 0, 1.13), (.55, .03, 1.12), m, p, bisel=.006); caja((.55, -.035, .22), (.50, .008, .16), "9fb0b8", p, tinta=.005); caja((.96, -.07, 1.08), (.018, .03, .11), "d8dde0", p, tinta=.005); [caja((.55, -.034, z), (.42, .006, .012), "2f544c", p, 0) for z in (.75, 1.55)]
    d = nodo((0, 0, 0), 0, n); plano((0, 1.6, 1.4), 2.4, 1.5, mat("ffc766", .85), d); plano((0, .8, .003), 1.6, .85, mat("e0a050", .8), d, "z")   # la cocina, puro resplandor
    caja((.78, 1.2, 1.0), (.35, .2, .9), "c98a4a", d); caja((-.9, 1.3, .55), (.45, .25, .5), "d8d4cc", d); [cil((-1.0 + .22 * i, 1.2, 1.15), .07, .16, "e9e4da", d) for i in range(3)]
    f = nodo((0, 0, 0), 0, n); caja((0, -.10, 2.56), (.16, .10, .05), "2c2838", f); cil((0, -.16, 2.48), .07, .07, mat("fff0b0", 1.3), f, tinta=.006)
    caja((-1.75, -.42, .62), (.62, .36, .55), "3b6a8c", n); caja((-1.75, -.44, 1.21), (.66, .40, .05), "2c4f6b", n); [cil((-1.75 + a * .5, -.72, .07), .07, .06, "1f1c28", n, eje='x') for a in (-1, 1)]; [caja((-1.75 + a, -.79, .62), (.015, .015, .5), "2f5672", n, 0) for a in (-.35, 0, .35)]
    caja((1.28, -.32, .22), (.26, .22, .21), "b98350", n); caja((1.36, -.32, .60), (.22, .19, .16), "cf9a62", n); caja((1.30, -.545, .24), (.05, .004, .20), "e8cfa0", n, 0)
    tubo([(1.95, -.09, 3.8), (1.95, -.09, .4), (1.95, -.3, .15)], .055, "6a6378", n); caja((-1.1, -.10, 2.9), (.45, .10, .28), "8b8798", n); [caja((-1.1, -.205, 2.72 + .09 * i), (.38, .004, .015), "55506a", n, 0) for i in range(5)]
    luz = punto((0, -.75, 2.25), 46, (1, .80, .50), .06); gl = foco((0, .95, 1.75), (0, -2.6, .55), 0, (1, .74, .40), 95, .04); s = sol((42, 0, -38), 1.7, (.60, .72, 1.)); rell = sol((62, 0, 8), .75, (1, .90, .80)); rell.data.use_shadow = False
    def puerta(k): p.rotation_euler = (0, 0, math.radians(-104 * k)); gl.data.energy = 620 * k; [setattr(o, "hide_render", k < .02) for o in d.children]
    puerta(abre); return n, puerta
def cielo_noche(estadio=True, t=0.):
    f = grad("1a1446", "5a3a9a", .8); r = random.Random(4)
    for _ in range(70): cv2.circle(f, (int(r.random() * W), int(r.random() * H * .5)), max(1, int(r.choice((1, 1, 2)) * E_)), (255, 240, 225), -1, cv2.LINE_AA)
    if estadio:
        yb = int(H * .33)
        for cx in (.16, .84):
            x = int(cx * W); cv2.line(f, (x, yb + int(H * .3)), (x, yb), (40, 22, 30), int(9 * E_), cv2.LINE_AA)
            for i in range(3):
                for j in range(4): cv2.circle(f, (x + int((j - 1.5) * 24 * E_), yb - int((i - .5) * 24 * E_)), int(10 * E_), (235, 255, 255), -1, cv2.LINE_AA)
        f = brillo(f, 215, .8, 26)
    return trama(f, "2a1c62", .0, .55, 18, inv=True)
def noche(todo=(1.02, 1.04, 1.24)): ambiente((.40, .36, .66), (1., .62, .25), (-.75, .3, .5), todo)
def bajo_gradas():
    """cuarto debajo de las gradas del estadio: escalones por dentro, catre, reloj"""
    n = nodo(); plano((0, 1.5, 2), 4, 2.4, "5c5580", n); plano((0, -1, 0), 4, 3, "6d5a78", n, 'z')
    for i in range(7): caja((0, 1.35 - .42 * i, 3.3 - 0 + .22 * (i - 2)), (4, .24, .13), "7d76a0", n)
    [caja((x, 1.42, 1.6), (.16, .10, 1.8), "4a4470", n) for x in (-1.9, 1.9)]
    caja((.1, .55, .30), (1.05, .42, .06), "8a5a3c", n); [caja((.1 + a * .95, .55 + b * .34, .14), (.04, .04, .14), "5d3a28", n) for a in (-1, 1) for b in (-1, 1)]; caja((.1, .55, .43), (1.0, .40, .09), "e9e2d2", n, bisel=.05); caja((.45, .55, .50), (.65, .42, .06), "3c8f5f", n, bisel=.04); caja((-.72, .60, .56), (.24, .28, .07), "f7f3ea", n, bisel=.05)
    plano((-1.05, 1.48, 1.75), .42, .36, mat("a9c4ff", .9), n); [caja((-1.05, 1.46, 1.75), r, "2c2838", n, 0) for r in ((.44, .01, .018), (.018, .01, .38))]; [caja((-1.05 + a, 1.45, 1.75 + b), r, "2c2838", n, 0) for a, b, r in ((-.43, 0, (.02, .02, .39)), (.43, 0, (.02, .02, .39)), (0, .37, (.45, .02, .02)), (0, -.37, (.45, .02, .02)))]
    return n
def reloj(p, r=.24, padre=None, h=10, m=54):
    n = nodo(p, padre=padre); cil((0, 0, 0), r, .06, "c9313a", n, eje='y'); cil((0, -.032, 0), r * .84, .012, "fbf6e8", n, 0, 'y')
    for i in range(12): a = math.pi * i / 6; caja((math.sin(a) * r * .70, -.042, math.cos(a) * r * .70), (r * .03, .003, r * .03) if i % 3 else (r * .05, .003, r * .05), "2c2838", n, 0)
    for an, l, g in ((2 * math.pi * (h + m / 60) / 12, .42, .045), (2 * math.pi * m / 60, .62, .03)): o = caja((0, 0, l * r / 2), (g * r, .004, l * r / 2), "1b1726", n, 0); o.location = (0, -.048, 0); o.rotation_euler = (0, an, 0)
    cil((0, -.055, 0), r * .07, .01, "c9313a", n, 0, 'y'); return n
def sala():
    """la casa de Paula, de noche, con tele y mesa"""
    n = nodo(); plano((0, 1.4, 1.5), 3.2, 1.7, "f0a860", n); plano((0, -1.2, 0), 3.2, 2.8, "a8623c", n, 'z'); caja((0, 1.36, .09), (3.2, .03, .09), "fff1da", n, 0)
    plano((1.05, 1.36, 1.95), .46, .52, mat("3a4a9a", .9), n); [caja((1.05 + a, 1.34, 1.95 + b), r, "fff1da", n, tinta=.006) for a, b, r in ((-.47, 0, (.035, .03, .56)), (.47, 0, (.035, .03, .56)), (0, .54, (.50, .03, .035)), (0, -.54, (.50, .03, .035)), (0, 0, (.018, .02, .53)))]
    caja((-1.15, 1.34, 1.95), (.30, .02, .24), "7a3f28", n); plano((-1.15, 1.315, 1.95), .25, .19, "ffe9b8", n); bola((-1.15, 1.33, 1.93), .09, "4f9a62", n, 0, .8)
    caja((-.02, 1.24, 1.98), (.42, .12, .018), "7a3f28", n); rl = random.Random(6); xl = -.40
    for i in range(9): w_ = rl.uniform(.018, .030); h_ = rl.uniform(.09, .14); caja((xl + w_, 1.24, 2.0 + h_), (w_, .08, h_), rl.choice(("c9313a", "2f6fb0", "3c8f5f", "f2c14a", "8a4ac0")), n, tinta=.006); xl += 2 * w_ + .006
    torno([(.001, 0), (.05, 0), (.075, .12), (.001, .12)], (.28, 1.22, 2.0), "e07a4a", n, tinta=.006); [bola((.28 + .07 * math.cos(a), 1.22 + .05 * math.sin(a), 2.17 + .03 * (i % 2)), .055, "4f9a62", n, .006) for i, a in enumerate([k_ * 1.05 for k_ in range(6)])]
    caja((0, -.16, .58), (1.05, .31, .03), "c9803f", n); [caja((a * .95, -.16 + b * .25, .28), (.035, .035, .28), "8a5226", n) for a in (-1, 1) for b in (-1, 1)]
    cil((-.62, -.22, .67), .05, .11, "e8efe9", n); torno([(.001, 0), (.10, 0), (.16, .035), (.001, .035)], (.52, -.27, .612), "f6f2ea", n); hamburguesa((.52, -.27, .69), .07, n, False); return n
def cancha():
    f = grad("120f3c", "3b2a8a", .7); r = random.Random(9); y0 = .60
    for i in range(26):
        y = .22 + i * .0148
        for j in range(46): x = (j + .5 * (i % 2)) / 45; c = r.choice(("e24a52", "f2d2a8", "3c8f5f", "f5f2ea", "3a3a78", "c23a44", "8a5a3c")); cv2.circle(f, (int(x * W), int(y * H)), int(9.5 * E_), tuple(map(float, BGR(c) * (.35 + .5 * i / 26))), -1, cv2.LINE_AA)
    for cx in (.10, .50, .90):
        for i in range(3):
            for j in range(5): cv2.circle(f, (int((cx + (j - 2) * .04) * W), int((.075 + i * .024) * H)), int(12 * E_), (240, 255, 255), -1, cv2.LINE_AA)
    cv2.rectangle(f, (0, int(y0 * H)), (W, H), tuple(map(float, BGR("2f9a4c"))), -1)
    for i in range(6):
        a, b = y0 + (1 - y0) * (i / 6) ** 1.5, y0 + (1 - y0) * ((i + 1) / 6) ** 1.5
        if i % 2: cv2.rectangle(f, (0, int(a * H)), (W, int(b * H)), tuple(map(float, BGR("38ad57"))), -1)
    cv2.rectangle(f, (0, int((y0 - .025) * H)), (W, int(y0 * H)), tuple(map(float, BGR("241c50"))), -1); return brillo(f, 220, .9, 30)
def confeti(f, t, n=70):
    r = random.Random(1)
    for _ in range(n): x, v, a = r.random(), r.uniform(.10, .3), r.uniform(0, 6); y = (r.random() + t * v) % 1; c = cv2.boxPoints((((x + .02 * sen(t * 3 + a)) * W, y * H), (14 * E_, 8 * E_ * abs(sen(t * 5 + a)) + 2), a * 57 + t * 200)); cv2.fillPoly(f, [np.int32(c)], tuple(map(float, BGR(r.choice(("ffd23a", "e8343f", "35b26a", "ffffff"))))), cv2.LINE_AA)
    return f
# ---------- tomas: cada función arma el escenario y devuelve cuadro(e, t, d, k) -> imagen; e = segundos dentro del corte, d = duración, k = e/d
def t0a():   # página de cómic: arriba Cristiano comiendo, abajo la mamá contándolo
    cr = A_("cr_futbol"); b = hamburguesa(r=.10); limp = [cr.n]; ps, hj = A_("paula"), A_("hijo"); sa = sala(); s = sol((52, 0, -34), 3.0); ambiente(); fo = cancha(); T1 = [o for o in bpy.data.objects if o.parent in (cr.n, b)]; T2 = [o for o in bpy.data.objects if o.type == 'MESH' and o not in T1]
    def cuadro(e, t, d, k):
        q = ss(e, .0, .28)
        for o in T1: o.hide_render = False
        for o in T2: o.hide_render = True
        m = ss(e, .9, 1.25) - ss(e, 1.7, 2.1); cr.pose(yaw=-8 + 4 * sen(t), **sostiene(cr, .30 - .08 * m, .735 + .035 * m, .10), tr=(4 + 4 * m, 0, 3), cab=(-2 + 7 * m, 5, 4), expr=parp(t, .6, "feliz")); entre_manos(b, cr, (0, -.02, .02)); z = cr.alto; camara((.05, -1.42 + .10 * k, z * .90), (.0, 0, z * .855), 36, -3); f1 = junta(rayos(trama(fo.copy() * .9, "ff7a2a", .3, 1.1, 20), .5, .30, 11, .16, t * .25), render(), int(7 * E_)); f1 = brillo(f1, 235, .25)
        for o in T1: o.hide_render = True
        for o in T2: o.hide_render = False
        g = .5 + .5 * sen(t * 4.2); ps.pose(pos=(-.40, .02 + .30, 0), yaw=24, cad=(0, 0, 0), mi=(-.24, -.36, 1.12 + .10 * g), md=(.20, -.36, 1.05 + .08 * (1 - g)), gi=-50, gd=50, cab=(2 + 2 * sen(t * 5), 0, 6), tr=(5, 0, 4), expr=habla(t)); hj.pose(pos=(.42, .42, .10), yaw=-30, mi=(-.17, -.14, .58), md=(.17, -.14, .58), cab=(-6, 6, -4), expr=parp(t, 1.4)); camara((.05, -2.5, 1.34), (.03, .2, 1.12), 38); f2 = junta(np.full((H, W, 3), 60, np.float32), render()); f2 = acaba(f2, .25); f2 = np.roll(f2, int(.245 * H), 0)
        dy = (1 - q) * .0; f = np.full((H, W, 3), 250, np.float32); f1 = np.roll(f1, int(-.075 * H), 0); f = vineta_comic(f, f1, ((-.02, -.02), (1.02, -.02), (1.02, .455), (-.02, .545)), 12); f = vineta_comic(f, f2, ((-.02, .565), (1.02, .475), (1.02, 1.02), (-.02, 1.02)), 12); return acaba(f, .12)
    return cuadro
def t0b():   # acercamiento a la mamá cuando dice el nombre: globo con la hamburguesa
    ps, hj = A_("paula"), A_("hijo"); sala(); sol((52, 0, -34), 3.0); ambiente()
    def cuadro(e, t, d, k):
        ps.pose(pos=(-.40, .32, 0), yaw=30, mi=(-.10, -.34, 1.22), md=(.30, -.32, 1.24), gi=-60, gd=60, tr=(8, 0, 6), cab=(2, 0, 8), expr=habla(t, 1)); hj.pose(pos=(.42, .42, .10), yaw=-34, mi=(-.17, -.14, .58), md=(.17, -.14, .58), cab=(-8 * ss(e, .2, .6), -8, -4), expr="asombro"); camara((.02, -1.95 + .22 * k, 1.30), (.0, .2, 1.13), 43, 4 - 5 * k); return acaba(junta(np.full((H, W, 3), 60, np.float32), render()), .3)
    return cuadro
def t1():   # no le cree: risa
    ps, hj = A_("paula"), A_("hijo"); sala(); sol((52, 0, 34), 3.0); ambiente()
    def cuadro(e, t, d, k):
        q = ss(e, .0, .25); r = sen(t * 21) * .5 + .5; hj.pose(pos=(.10, .42, .10 + .012 * r), yaw=6, mi=(-.10, -.20, .56 + .02 * r), md=(.09, -.20, .54 + .02 * r), tr=(-5 + 9 * r * q, 0, 0), cab=(-10 * q + 5 * r, 5, 0), expr="risa"); ps.pose(pos=(-.52, .66, 0), yaw=26, mi=(-.26, -.10, .98), md=(.26, -.10, .98), ci=(-1, .4, -.2), cd=(1, .4, -.2), cab=(0, 8, 14), expr=parp(t, 1.1)); camara((.12, -1.50 + .18 * k, 1.16), (-.05, .4, 1.13), 41, -4); f = junta(np.full((H, W, 3), 60, np.float32), render()); f = lineas_vel(f, .5, .5, 40, .50, int(t * 12), (120, 230, 255), .5 * q); return letrero(acaba(f, .28), "¡SÍ, CLARO!", .5, .17, 150, "ffe14a", giro=-7, k=(e - .15) * 6)
    return cuadro
def t2():   # guiño: pero escuchen
    ps = A_("paula"); sol((52, 0, -34), 3.0); ambiente(borde=(1, .55, .2))
    def cuadro(e, t, d, k):
        q = ss(e, .05, .3); ps.pose(yaw=-6, mi=(-.24, -.17, 1.05 + .22 * q), di=(.05, -.15, 1), ci=(-1, .2, -.7), puno=(.9, .3), tr=(6, 0, -4), cab=(4, -6 * q, 4), expr=habla(t, 2) if e < .75 * d else "parpado"); z = ps.alto; camara((.03, -1.25 + .28 * k, z * .90), (-.02, 0, z * .885), 36, -4 + 6 * k); f = trama(grad("ff9a3c", "e2382e"), "ffd23a", .2, 1.05, 22, inv=True); f = rayos(f, .5, .42, 12, .12, t * .4); f = junta(f, render(), int(8 * E_)); return acaba(f, .3)
    return cuadro
def t3a():   # el estadio de noche y el niño solo con su balón
    ni = A_("nino"); b = balon((.36, -.16, .11)); sol((46, 0, -36), 2.4, (.62, .74, 1.)); punto((-.9, -1.1, 1.9), 30, (1, .8, .5)); plano((0, 0, 0), 8, 5, "3c3466", eje='z')
    for i in range(6): caja((0, 1.3 + .55 * i, .18 + .36 * i), (6, .28, .20), "6d64a4")
    [caja((x, 1.0, .5), (.03, .03, .5), "e8e4f4") for x in (-2.4, -1.6, 1.6, 2.4)]; noche()
    def cuadro(e, t, d, k): ni.pose(yaw=10, mi=(-.20, -.06, .62), md=(.22, -.12, .66), cab=(12 - 10 * ss(e, .5, 1.1), 0, 14 * ss(e, .5, 1.1) - 4), tr=(5, 0, 0), expr=parp(t, .4, "triste")); b.rotation_euler = (0, 0, t * .2); camara((.25 - .2 * k, -3.6 + .55 * k, .62), (.05, 0, .98), 34); f = cielo_noche(); f = junta(f, render()); return acaba(f, .35)
    return cuadro
def t3b():   # lejos de su mamá: foto en las manos
    ni = A_("nino"); bajo_gradas(); fo = nodo(); caja((0, 0, 0), (.085, .006, .065), "fffaf0", fo, tinta=.004); plano((0, -.008, 0), .072, .052, "f4b25a", fo); bola((-.018, -.010, .008), .020, "f0c8a0", fo, 0); bola((-.018, -.006, .018), .024, "3a2230", fo, 0); bola((.024, -.010, -.012), .016, "f0c8a0", fo, 0); bola((.024, -.006, -.004), .019, "3a2230", fo, 0); caja((-.018, -.0095, -.034), (.022, .002, .016), "d8404a", fo, 0); caja((.024, -.0095, -.038), (.016, .002, .012), "3c8f5f", fo, 0); sol((44, 0, 40), 2.3, (.66, .76, 1.)); punto((.7, -.8, 1.7), 18, (1, .78, .5)); noche()
    def cuadro(e, t, d, k): ni.pose(pos=(.1, .05, -.36), yaw=4, mi=(-.10, -.30, .84), md=(.10, -.30, .84), ci=(-.9, .4, -.6), cd=(.9, .4, -.6), di=(.3, -1, .4), dd=(-.3, -1, .4), pi=(-.10, -.42, .07), pd=(.10, -.44, .07), tr=(10, 0, 0), cab=(20, 0, 4), expr=parp(t, .2, "triste")); entre_manos(fo, ni, (0, -.02, .03)); fo.rotation_euler = (math.radians(-42), 0, math.radians(4)); camara((.42 - .15 * k, -1.35 + .18 * k, 1.02), (.09, 0, .70), 34, 3); return acaba(junta(np.full((H, W, 3), 40, np.float32), render()), .4)
    return cuadro
def t3c():   # bolsillos vacíos
    ni = A_("nino"); sol((48, 0, -40), 2.6, (.75, .82, 1.)); noche((.92, .92, 1.05)); [caja((sg * .19, -.10, .62), (.045, .02, .075), "f2ead8", ni.n, tinta=.005) for sg in (-1, 1)]
    def cuadro(e, t, d, k): q = ss(e, .0, .22); ni.pose(yaw=0, mi=(-.34 - .06 * q, -.12, .72 + .08 * q), md=(.34 + .06 * q, -.12, .72 + .08 * q), gi=-70, gd=70, tr=(-3, 0, 0), cab=(-3, 9 * q, 0), expr="triste"); camara((0, -2.15 + .2 * k, .92), (0, 0, .86), 32, 3 * sen(t)); f = trama(grad("4a3aa8", "8a4ac0"), "2c1f78", .25, 1., 22); f = rayos(f, .5, .5, 12, .10, t * .3); f = junta(f, render(), int(8 * E_)); return letrero(acaba(f, .3), "SIN DINERO", .5, .17, 130, "ffffff", giro=5, k=(e - .12) * 7, sombra="6a3ad0")
    return cuadro
def t4():   # 10:54 y le gruñe la panza
    ni = A_("nino"); bajo_gradas(); reloj((.62, 1.40, 1.72), .30); sol((46, 0, 38), 2.3, (.66, .76, 1.)); noche()
    def cuadro(e, t, d, k):
        q = ss(e, d * .52, d * .52 + .25); v = sen(t * 34) * .006 * q; ni.pose(pos=(.1 + v, .05, -.36), yaw=6, mi=(-.05, -.17, .70), md=(.07, -.18, .73), ci=(-1, .3, -.2), cd=(1, .3, -.2), di=(1, -.2, .0), dd=(-1, -.2, .0), pi=(-.10, -.42, .07), pd=(.10, -.44, .07), tr=(6 + 8 * q, 0, 0), cab=(-14 + 26 * q, 0, -18 + 20 * q), expr="hambre" if q > .5 else parp(t, 2)); camara((-.30 + .12 * k, -2.1 + .35 * k, 1.12), (.24, .3, 1.02 - .06 * q), 32); f = acaba(junta(np.full((H, W, 3), 40, np.float32), render()), .4); return letrero(f, "¡GRRR!", .33, .64, 150, "ff8a2a", giro=-10 + 3 * sen(t * 30), k=(e - d * .54) * 7)
    return cuadro
def t5a():   # caminan hacia la puerta de atrás
    n, pu = callejon(0); G = [A_("amigo"), A_("nino"), A_("amigo2")]; noche(); X = (-.42, .52, .05); Y = (0, .95, .42); v = [g.vel("caminar1") for g in G]
    def cuadro(e, t, d, k):
        for g, x, y, vv, f, c in zip(G, X, Y, v, (0, .45, .2), ("caminar1", "caminar2", "caminar3")): vv = g.vel(c); g.pose(pos=(x, -3.1 - y + vv * .92 * e, 0), yaw=180 + (6 if x < 0 else -4), ritmo=1, **{**g.paso(c, e, f, .92), "expr": "normal"})
        camara((-1.15 + .35 * k, -5.6 + 1.0 * k, .55 + .25 * k), (.05, -.8, 1.35), 33); f = junta(cielo_noche(), render()); return acaba(brillo(f, 225, .5), .38)
    return cuadro
def t5b():   # toc toc toc
    n, pu = callejon(0); g = A_("amigo"); noche()
    def cuadro(e, t, d, k):
        p = .16; f_ = e / p; j = int(f_); golpe = max(0, sen(math.pi * min(1, (f_ - j) * 1.0))) if j < 5 else 0; g.pose(pos=(.10, -.62, 0), yaw=168, md=(.13, -.36 - .10 * (1 - golpe), 1.17), cd=(.8, .3, -.7), dd=(.0, -.4, 1), puno=(.3, 1.), tr=(4, 0, 0), cab=(-6, 0, 8), expr="normal"); camara((.95 - .1 * k, -1.35, 1.38), (-.06, -.1, 1.22), 32, 6); f = junta(cielo_noche(), render()); f = acaba(brillo(f, 225, .5), .35); q = [.36, .60, .44]
        for i, (x, y) in enumerate(((.30, .20), (.62, .29), (.34, .38))): f = letrero(f, "¡TOC!", x, y, 135 + 12 * i, "ffe14a", giro=(-10, 7, -5)[i], k=(e - .05 - i * 2 * p) * 9)
        return f
    return cuadro
def t6(b=False):   # el tímido, escondido
    n, pu = callejon(0); ni, am, a2 = A_("nino"), A_("amigo"), A_("amigo2"); noche()
    def ca(e, t, d, k):
        am.pose(pos=(.05, -.75, 0), yaw=172, cab=(-5, 0, 0), expr="normal"); a2.pose(pos=(.62, -.95, 0), yaw=196, expr="normal"); q = ss(e, .1, .5); ni.pose(pos=(-1.30, -1.15, 0), yaw=48 - 10 * q, mi=(-.10, -.20, .86), md=(.16, -.20, .92), ci=(-1, .4, -.4), cd=(1, .4, -.4), tr=(6, 0, 6), cab=(6, 6, 16 * sen(t * 1.6)), expr=parp(t, .5, "timido")); camara((-2.0 + .15 * k, -3.0 + .25 * k, .95), (-.50, -.7, .98), 31, -3); f = junta(cielo_noche(), render()); return acaba(brillo(f, 225, .5), .4)
    def cb(e, t, d, k): am.pose(pos=(.9, -.5, 0), yaw=170); a2.pose(pos=(1.4, -.7, 0), yaw=196); ni.pose(pos=(-.85, -1.2, 0), yaw=14, mi=(-.05, -.17, .98), md=(.07, -.17, .99), ci=(-1, .3, -.5), cd=(1, .3, -.5), di=(.8, -.3, .5), dd=(-.8, -.3, .5), tr=(4, 0, 0), cab=(10 - 6 * ss(e, d * .5, d * .7), 7, 10 - 22 * ss(e, d * .5, d * .7)), expr=parp(t, 1.2, "timido")); camara((-.72, -2.42 + .22 * k, 1.20), (-.82, -1.2, 1.17), 38, 2); f = junta(cielo_noche(), render()); return acaba(brillo(f, 225, .5), .42)
    return cb if b else ca
def t7():   # se abre la puerta: Edna y las otras dos
    n, pu = callejon(0); ed, p1, p2, am, ni = A_("edna"), A_("chica2"), A_("chica3"), A_("amigo"), A_("nino"); noche((1.14, 1.10, 1.2))
    def cuadro(e, t, d, k):
        a = ss(e, .08, .42); pu(a); s = ss(e, d * .62, d * .62 + .25); ed.pose(pos=(-.04, .06 - .36 * a, 0), yaw=2, mi=(-.24, -.10, .82), ci=(-1, .4, -.2), md=(.27, -.18, 1.08 + .04 * sen(t * 8)), cd=(1, .2, -.6), dd=(.15, -.2, 1), cab=(8, 0, -3), tr=(4, 0, 0), expr=parp(t, .3, "sorpresa" if e < .9 else "feliz")); q = ss(e, .55, .95); p1.pose(pos=(.30, .22 + .5 * (1 - q), .0), yaw=-8, tr=(0, 0, 0), cab=(4, -8, 0), md=(.20, -.22, .95 + .25 * s), cd=(1, .2, -.6), dd=(.1, -.2, 1), expr=parp(t, .9, "feliz")); p2.pose(pos=(-.34, .25 + .5 * (1 - q), .05), yaw=10, cab=(4, 8, 0), expr=parp(t, 1.7, "feliz")); am.pose(pos=(-.62, -1.55, 0), yaw=160, cab=(-8, 0, 0)); ni.pose(pos=(.82, -1.75, 0), yaw=192, cab=(-6, 0, 0)); camara((.12 - .1 * k, -3.35 + .62 * k, 1.36), (.02, 0, 1.34), 33); f = junta(cielo_noche(), render()); f = brillo(f, 215, .7, 18); f = acaba(f, .35)
        return letrero(f, "PAULA", .74, .235, 84, "ffffff", giro=-4, k=(e - d * .80) * 7, sombra="e2382e")
    return cuadro
def t8a():   # les regala la bolsa
    n, pu = callejon(1.); ed, ni, am = A_("edna"), A_("nino"), A_("amigo"); bo = bolsa(); h1 = hamburguesa((0, 0, .15), .075, bo); h1.location = (-.04, 0, .16); h2 = hamburguesa((0, 0, 0), .07, bo); h2.location = (.05, .01, .17); noche((1.18, 1.12, 1.18))
    def cuadro(e, t, d, k):
        q = ss(e, .10, .60); ed.pose(pos=(-.30, -.35, 0), yaw=62, tr=(17 * q + 3, 0, 0), cab=(10, 0, 0), **sostiene(ed, .30 + .20 * q, .60 - .02 * q, .11), expr=parp(t, .3, "feliz")); entre_manos(bo, ed, (0, -.05, .02)); r = ss(e, .45, .85); ni.pose(pos=(.68, -.80, 0), yaw=-118, mi=(-.12, -.20 - .16 * r, .72 + .16 * r), md=(.12, -.20 - .16 * r, .72 + .16 * r), gi=60, gd=-60, tr=(3, 0, 0), cab=(-12, 0, 0), expr="asombro" if e < 1.1 else "feliz"); am.pose(pos=(1.05, -.42, 0), yaw=-110, cab=(-6, 0, 0), expr="feliz"); camara((.30 + .08 * k, -3.05 + .25 * k, 1.12), (.18, -.55, 1.12), 34); f = junta(cielo_noche(), render()); return acaba(brillo(f, 215, .6, 18), .33)
    return cuadro
def t8b():   # primera mordida
    ni = A_("nino"); b = hamburguesa(r=.085); sol((50, 0, -38), 2.7, (1, .93, .80)); noche((1.06, 1., .98))
    def cuadro(e, t, d, k):
        m = ss(e, .25, .50); c = ss(e, .62, .80); ni.pose(yaw=-4, **sostiene(ni, .24 - .075 * m + .07 * c, .705 + .055 * m - .05 * c, .085), tr=(2 + 5 * m - 3 * c, 0, 0), cab=(-3 + 11 * m - 12 * c + 1.5 * sen(t * 16) * c, 5 * c, 3), expr="normal" if e < .30 else "muerde" if e < .66 else "mastica"); entre_manos(b, ni, (0, -.015, .02)); z = ni.alto; camara((.10 - .1 * k, -1.18 + .10 * k, z * .86), (0, 0, z * .835), 38, -3); f = trama(grad("ffb347", "f0632e"), "ffe27a", .15, 1.1, 22, inv=True); f = rayos(f, .5, .45, 12, .13, t * .35); return acaba(junta(f, render(), int(8 * E_)), .28)
    return cuadro
def t9():   # casi todas las noches: tres viñetas
    n, pu = callejon(1.); ni, ed = A_("nino"), A_("edna"); b = hamburguesa(r=.09); noche((1.18, 1.12, 1.18)); mem = {}
    P = (((-.02, -.02), (1.02, -.02), (1.02, .30), (-.02, .35)), ((-.02, .37), (1.02, .32), (1.02, .64), (-.02, .69)), ((-.02, .71), (1.02, .66), (1.02, 1.02), (-.02, 1.02)))
    def panel(i, t):
        ed.pose(pos=(-.36, -.42, 0), yaw=(60, 50, 66)[i], tr=(10, 0, 0), cab=(8, 0, 0), **sostiene(ed, .40, .62, .09), expr="feliz"); entre_manos(b, ed, (0, -.03, .03)); ni.pose(pos=(.46, -.78, 0), yaw=(-112, -100, -118)[i], mi=(-.12, -.34, .92), md=(.12, -.34, .92), gi=60, gd=-60, cab=(-10, (0, 8, -6)[i], 0), expr=("timido", "normal", "feliz")[i]); camara(((.25, -2.55, 1.2), (-.35, -2.6, 1.1), (.4, -2.4, 1.3))[i], (.05, -.5, 1.17), 36); f = junta(cielo_noche(), render()); f = acaba(f, .2, ("8ab0ff", "ffb08a", "b0ffc8")[i], .35); f = lluvia(f, t, 150, .5) if i == 0 else f; c = ((P[i][0][1] + P[i][2][1]) / 2 - .5); return np.roll(f, int(c * H * .98), 0)
    def cuadro(e, t, d, k):
        f = np.full((H, W, 3), 22, np.float32)
        for i in range(3):
            e0 = i * d * .24; q = ss(e, e0, e0 + .16)
            if q <= 0: continue
            act = min(2, int(e / (d * .24))); 
            if i == act or i not in mem or q < 1: mem[i] = panel(i, t)
            dx = (1 - q) * (1.05 if i % 2 else -1.05); f = vineta_comic(f, np.roll(mem[i], int(dx * W), 1) if q < 1 else mem[i], [(x + dx, y) for x, y in P[i]], 10); f = letrero(f, ("LUNES", "MARTES", "MIÉRCOLES")[i], (.20, .82, .24)[i], (.055, .40, .745)[i], 62, "ffe14a", giro=-4, k=(e - e0 - .1) * 8)
        return f
    return cuadro
def t10a():   # patea y pasan veinte años
    ni = A_("nino"); b = balon((0, -.6, .11)); sol((48, 0, -40), 2.9); plano((0, 0, 0), 6, 4, "2f9a4c", eje='z'); ambiente((.36, .33, .60))
    def cuadro(e, t, d, k):
        q = ss(e, .25, .52); a = ss(e, 0, .25) * (1 - q); f_ = ni.J["foot_r"]; ni.pose(yaw=22, pi=(f_.x * .6, .42 * a - .52 * q + .05, f_.z + .16 * a + .30 * q), pie=(30 * a - 25 * q, 0), mi=(-.40, -.20 * a + .15 * q, .85), md=(.42, .20 * a - .30 * q, .95), tr=(8 * a - 8 * q, 0, 14 * a - 14 * q), cab=(8, 0, 0), expr="normal" if e < .3 else "feliz"); w = max(0, e - .42); b.location = (.10 + .25 * w * 3, -.58 - 2.0 * w * 1.5, .11 + 1.6 * w); b.rotation_euler = (-w * 20, 0, 0); s_ = 1 + 0 * w; camara((.35, -3.0, .72), (.03, -.2, .82), 33, -3); f = cancha(); f = trama(f, "1a1250", 0, .5, 18, inv=True); f = junta(f, render(), 0); f = lineas_vel(f, .55, .55, 46, .40, int(t * 14), k=.6 * q); return letrero(acaba(f, .3), "20 AÑOS DESPUÉS", .5, .15, 104, "ffe14a", giro=-4, k=(e - .15) * 7)
    return cuadro
def t10b():   # el más famoso del mundo
    cr = A_("cr_futbol"); sol((50, 0, -36), 3.1); ambiente((.40, .33, .58), (1., .80, .25)); fo = cancha()
    def cuadro(e, t, d, k):
        q = ss(e, 0, .20); z = max(0, .42 * sen(math.pi * min(1, e / .62))) if e < .62 else 0; s = ss(e, .55, .80); w = 1.75; f0 = cr.J["foot_r"]; f1 = cr.J["foot_l"]; br = ss(e, .45, .75); mi = V((-.42, -.12, 1.95)).lerp(V((-.62, .10, .95)), br); md = V((.42, -.12, 1.95)).lerp(V((.62, .10, .95)), br); cr.pose(pos=(0, 0, z), yaw=2, mi=tuple(mi), md=tuple(md), ci=(-1, .2, .0), cd=(1, .2, .0), pi=(f0.x * (1.4 + .7 * s), f0.y, f0.z), pd=(f1.x * (1.4 + .7 * s), f1.y, f1.z), cad=(0, 0, -.05 * s), tr=(-7, 0, 0), cab=(-10, 0, 4 * sen(t * 2)), puno=(.8, .8), expr="grito"); camara((.10, -4.2 + .75 * ss(e, .4, d), .55), (0, 0, 1.08 + .25 * ss(e, .4, d) + z * .6), 31, 2 * sen(t * 1.5)); f = rayos(fo.copy(), .5, .45, 12, .16, t * .3); f = confeti(f, t); f = junta(f, render(), int(8 * E_), (90, 225, 255)); return acaba(confeti(f, t + 5, 24), .28)
    return cuadro
def local_cerrado():
    n = nodo(); ladrillos((0, 0, 1.9), 3.8, 1.9, "7a7288", "8a8298", "6a6278", "4a4458", n, huecos=((-1.25, 1.25, 0, 2.5),)); plano((0, -3, 0), 4.5, 3.2, "7d7890", n, 'z'); caja((0, -.05, 2.62), (1.45, .10, .20), "8a3038", n); [caja((0, -.03 - .012 * (i % 2), .06 + .118 * i), (1.22, .02, .055), "a9a6b8", n, tinta=.004, bisel=.004) for i in range(21)]; [caja((a * 1.28, -.05, 1.25), (.06, .09, 1.27), "3a3448", n) for a in (-1, 1)]
    caja((0, -.12, 1.62), (.48, .015, .17), "fff6e0", n); cu = bpy.data.curves.new("cer", 'FONT'); cu.body = "CERRADO"; cu.align_x, cu.align_y = 'CENTER', 'CENTER'; cu.size = .235; cu.extrude = .004; cu.font = bpy.data.fonts.load(C.FT); o = bpy.data.objects.new("cer", cu); S().collection.objects.link(o); o.location = (0, -.142, 1.62); o.rotation_euler = (math.pi / 2, 0, 0); cu.materials.append(mat("d3202a")); tubo([(-.3, -.12, 1.78), (0, -.10, 2.02), (.3, -.12, 1.78)], .006, "2c2838", n, 0); caja((1.75, -.35, .3), (.22, .20, .28), "7a5a40", n); return n
def t11a():   # pregunta por ellas, teléfono en mano
    cr = A_("cr_traje"); tel = caja((0, 0, 0), (.036, .008, .075), "1b1726", None, .004); sol((50, 0, -38), 2.9, (1, .94, .85)); ambiente((.38, .33, .58), (1, .6, .25))
    def cuadro(e, t, d, k):
        z = cr.alto; w = V((-.145, -.115, z * .905)); cr.pose(yaw=16, mi=(-.150, -.10, z * .865), di=(.10, .15, 1), ci=(-1, -.2, -.6), md=(.24, -.34, 1.18 + .05 * sen(t * 4)), gd=60, tr=(3, 0, 3), cab=(3, -4, -8 + 8 * sen(t * 1.4)), expr=habla(t)); bpy.context.view_layer.update(); m = cr.n.matrix_world @ (cr.M["hand_r"] @ cr.J["punta_r"]); tel.location = m + V((.012, -.01, .01)); tel.rotation_euler = (math.radians(6), math.radians(8), math.radians(100)); camara((.10, -1.62 + .16 * k, z * .88), (.0, 0, z * .83), 36, 3); f = trama(grad("2a7ad0", "1b3a90"), "7ad0ff", .1, 1.1, 22, inv=True); f = rayos(f, .5, .4, 12, .10, t * .3); f = junta(f, render(), int(8 * E_))
        for i, (x, y) in enumerate(((.18, .17), (.82, .22), (.16, .40))): f = letrero(f, "¿?", x, y, 120, "ffffff", giro=(-10, 9, 5)[i], k=(e - .2 - .3 * i) * 7, sombra="1b3a90")
        return acaba(f, .28)
    return cuadro
def t11b():   # el restaurante ya cerró
    cr = A_("cr_traje"); local_cerrado(); sol((54, 0, -30), 2.2, (.86, .88, 1.)); ambiente((.36, .34, .54), (.5, .7, 1), todo=(.90, .92, 1.02)); hojas = [plano((0, 0, 0), .035, .022, "d8843a", eje='z') for _ in range(9)]
    def cuadro(e, t, d, k):
        q = ss(e, .3, .9); cr.pose(pos=(.42, -1.15, 0), yaw=-152 - 10 * q, mi=(-.22, -.02, .98), md=(.24, -.02, .98), cab=(8 * q, 0, -30 * (1 - q) + 6), tr=(3 * q, 0, 0), expr="triste")
        for i, h in enumerate(hojas): x = ((i * .37 + t * (.5 + .07 * i)) % 1) * 5 - 2.5; h.location = (x, -1.7 - .25 * (i % 4), .05 + abs(sen(t * 2 + i)) * .35 * (1 + i % 3 * .5)); h.rotation_euler = (t * 3 + i, t * 2, i)
        camara((-1.05 + .15 * k, -4.0 + .35 * k, 1.25), (.06, 0, 1.38), 33, -2); f = trama(grad("6a7ab8", "b8b0d0"), "4a5698", 0, .5, 18, inv=True); return acaba(junta(f, render()), .4)
    return cuadro
def t12():   # entrevista en la tele, en 2019
    cr = A_("cr_traje"); n = nodo(); caja((0, .30, .95), (.42, .14, .72), "c23a44", n, bisel=.10); sol((50, 0, -36), 2.9); ambiente((.40, .30, .56), (.3, .75, 1.))
    def cuadro(e, t, d, k):
        z = cr.alto; g = sen(t * 3.1); cr.pose(pos=(0, 0, -.02), yaw=-10, mi=(-.16, -.36, 1.16 + .05 * g), md=(.17, -.36, 1.18 - .05 * g), gi=-55, gd=55, ci=(-1, .3, -.6), cd=(1, .3, -.6), tr=(5, 0, 2 * g), cab=(3 + 2 * sen(t * 4.4), 0, 5), expr=habla(t)); camara((.0, -1.75 + .15 * k, z * .87), (.0, 0, z * .80), 36); g_ = grad("23306a", "0f1640"); [cv2.circle(g_, (int(x * W), int(y * H)), int(r * W), tuple(map(float, BGR(c))), -1, cv2.LINE_AA) for x, y, r, c in ((.15, .35, .16, "3a55b8"), (.86, .28, .20, "d0486a"), (.80, .60, .12, "f0a040"))]; g_ = trama(g_, "0f1640", .3, 1., 18); f = junta(g_, render(), 0); f = f * (1 - .07 * ((yy // max(2, int(3 * E_))) % 2))[..., None]
        s = .80; M_ = np.float32([[s, 0, W * (.5 - s / 2)], [0, s * .92, H * .085]]); p = cv2.warpAffine(f, M_, (W, H)); B_ = np.ascontiguousarray(trama(grad("e88a3c", "a8482c"), "f8b45a", .0, 1.2, 22, inv=True)); x0, x1, y0, y1 = int(W * .10), int(W * .90), int(H * .085), int(H * .80); cv2.rectangle(B_, (x0 - int(34 * E_), y0 - int(34 * E_)), (x1 + int(34 * E_), y1 + int(60 * E_)), (30, 18, 24), -1, cv2.LINE_AA); cv2.rectangle(B_, (x0 - int(24 * E_), y0 - int(24 * E_)), (x1 + int(24 * E_), y1 + int(50 * E_)), (70, 52, 62), -1, cv2.LINE_AA); B_[y0:y1, x0:x1] = p[y0:y1, x0:x1]; cv2.circle(B_, (x1 - int(6 * E_), y1 + int(26 * E_)), int(9 * E_), (70, 70, 255), -1, cv2.LINE_AA)
        a = max(0, 1 - e / .22); B_ = B_ * (1 - a) + 255 * a; z_ = 1 + .10 * k; B_ = cv2.warpAffine(np.float32(B_), cv2.getRotationMatrix2D((W / 2, H * .42), 0, z_), (W, H), borderMode=cv2.BORDER_REPLICATE); return letrero(acaba(brillo(B_, 238, .2), .25), "2019", .24, .125, 80, "ffffff", giro=0, k=(e - .15) * 7, sombra="e2382e")
    return cuadro
def t13():   # una radio la encuentra
    ps = A_("paula"); n = nodo((0, 0, 0)); sol((50, 0, 36), 2.9); 
    for sg in (-1, 1): cil((sg * .098, .0, ps.alto * .905), .045, .035, "e2382e", n, tinta=.005, eje='x')
    A = ps.alto; dia_ = [(.105 * math.cos(a), 0, A * .91 + .125 * math.sin(a)) for a in [math.pi * i / 16 for i in range(17)]]; tubo(dia_, .010, "2c2838", n, .004); mi = nodo((0, 0, 0)); cil((0, 0, 0), .040, .12, "3a3448", mi, eje='z'); bola((0, 0, .075), .048, "b8b4c8", mi); tubo([(0, 0, -.06), (.05, .03, -.35), (.30, .1, -.55)], .012, "2c2838", mi); ambiente((.40, .30, .56), (1, .75, .3))
    def cuadro(e, t, d, k):
        cab = (3 + 3 * sen(t * 4), 0, 5 * sen(t * 1.7)); ps.pose(yaw=8, mi=(-.20, -.32, 1.08), md=(.22, -.34, 1.16 + .06 * sen(t * 5)), gd=60, tr=(4, 0, 0), cab=cab, expr=habla(t, 3, "habla", "feliz")); n.matrix_world = ps.n.matrix_world @ ps.M["head"]; mi.location = (-.10, -.36, A * .815); camara((.10 - .1 * k, -1.42 + .12 * k, A * .90), (-.01, 0, A * .855), 36, -3); f = trama(grad("7a2a8a", "2a1a5a"), "c04ab0", .05, 1.1, 22, inv=True)
        for i in range(4): r = ((t * .55 + i / 4) % 1); cv2.circle(f, (int(.5 * W), int(.42 * H)), int((.18 + r * .75) * W), tuple(map(float, BGR("ffd23a"))), max(1, int(9 * E_ * (1 - r))), cv2.LINE_AA)
        f = junta(np.float32(f), render(), int(8 * E_)); return letrero(acaba(f, .28), "¡ES ELLA!", .5, .15, 130, "ffe14a", giro=-5, k=(e - d * .45) * 7)
    return cuadro
def t14(b=False):   # vuelve con su hijo; no era mentira
    ps, hj = A_("paula"), A_("hijo"); sala(); sol((52, 0, -34), 3.0, (1, .95, .86)); ambiente()
    def ca(e, t, d, k): q = ss(e, .1, .4); hj.pose(pos=(.32, .42, .10), yaw=-14, mi=(-.20, -.12, .70 + .10 * q), md=(.20, -.12, .70 + .10 * q), di=(-.1, -.2, 1), dd=(.1, -.2, 1), gi=-40, gd=40, tr=(-4 * q, 0, 0), cab=(-8 * q, 0, -14), expr="asombro"); ps.pose(pos=(-.42, .34, 0), yaw=30, mi=(-.24, -.10, .98), ci=(-1, .4, -.2), cab=(4, 6, 8), expr=parp(t, .8, "feliz")); camara((.08, -1.75 + .3 * k, 1.24), (.0, .3, 1.13), 43, 3); return acaba(junta(np.full((H, W, 3), 60, np.float32), render()), .3)
    def cb(e, t, d, k):   # abrazo
        q = ss(e, .0, .40); hj.pose(pos=(.06, .42 + .08 * (1 - q), .10), yaw=-8, mi=(-.05, -.17, .74), md=(.06, -.17, .75), ci=(-1, .2, -.4), cd=(1, .2, -.4), di=(.8, -.1, .5), dd=(-.8, -.1, .5), tr=(0, 0, 0), cab=(-4, 9 * q, 6), expr="feliz"); ps.pose(pos=(-.16, .72, 0), yaw=14, cad=(0, -.03, -.05), mi=(-.10, -.42, .91 - .02 * q), md=(.20, -.42, .90 - .02 * q), ci=(-1, .1, -.5), cd=(1, .1, -.5), di=(.8, -.5, -.1), dd=(-.8, -.5, -.1), tr=(9 * q, 0, 0), cab=(8 * q, -9 * q, -4), expr=parp(t, 1.9, "emocion", "emocion")); camara((.10 - .06 * k, -1.35 + .16 * k, 1.28), (-.02, .4, 1.20), 41, -2); f = junta(np.full((H, W, 3), 60, np.float32), render()); return acaba(brillo(f, 230, .35), .3)
    return cb if b else ca
def t15():   # el niño te ofrece media hamburguesa
    n, pu = callejon(1.); ni, ed = A_("nino"), A_("edna"); b = hamburguesa(r=.085); b2 = hamburguesa(r=.085, envuelta=False); noche((1.18, 1.12, 1.16)); 
    def cuadro(e, t, d, k):
        q = ss(e, .25, .75); z = ni.alto; ni.pose(pos=(0, -1.0, 0), yaw=0, mi=(-.16, -.22, z * .60), di=(.6, -.7, .2), ci=(-.9, .5, -.6), md=(.13 + .05 * q, -.24 - .16 * q, z * (.62 + .10 * q)), gd=-70 * q, dd=(-.15, -.8, .35), cd=(.9, .5, -.6), tr=(3 + 3 * q, 0, -5 * q), cab=(-3, 6 * q, 0), expr=parp(t, .3, "feliz")); bpy.context.view_layer.update(); w = ni.n.matrix_world; b.location = w @ (ni.M["hand_l"] @ ni.J["dedos_l"]) + V((-.015, -.03, .075)); b2.location = w @ (ni.M["hand_r"] @ ni.J["dedos_r"]) + V((.05, -.03, .055)); ed.pose(pos=(-.12, .12, 0), yaw=4, mi=(-.18, -.16, 1.0), cab=(5, 6, 0), expr=parp(t, 1.3, "feliz")); camara((.10 - .1 * k, -2.55 + .20 * k, 1.12), (.0, -1, 1.10), 34, 2 - 2 * k); f = junta(cielo_noche(), render()); return acaba(brillo(f, 215, .7, 18), .33)
    return cuadro
TOMAS = {0: (t0a, t0b), 1: (t1,), 2: (t2,), 3: (t3a, t3b, t3c), 4: (t4,), 5: (t5a, t5b), 6: (t6, lambda: t6(True)), 7: (t7,), 8: (t8a, t8b), 9: (t9,), 10: (t10a, t10b), 11: (t11a, t11b), 12: (t12,), 13: (t13,), 14: (t14, lambda: t14(True)), 15: (t15,)}
T = json.load(open(os.environ.get("TIEMPOS", "out/tiempos.json"))); I = T["inicios"] + [T["total"]]; OUT = os.environ.get("OUT", "frames"); os.makedirs(OUT, exist_ok=True); act = [None, None]
def dibuja(t, f):
    i = max(j for j in range(len(I) - 1) if t >= I[j] - 1e-6); D = I[i + 1] - I[i]; u = (t - I[i]) / D; q = CORTES.get(i, [(0,)]); c = max(j for j in range(len(q)) if u >= q[j][0] - 1e-6); a, b = q[c][0], q[c + 1][0] if c + 1 < len(q) else 1.
    if act[0] != (i, c): limpia(); act[0] = (i, c); act[1] = TOMAS[i][c]()
    RELOJ[0] = t; d = (b - a) * D; e = (u - a) * D; g = act[1](e, t, d, e / d); g = np.clip(g, 0, 255).astype(np.uint8); g = cv2.resize(g, (1080, 1920), interpolation=cv2.INTER_LANCZOS4) if os.environ.get("FINAL", "1") == "1" else g; cv2.imwrite(f, g, [1, 94]); print("cuadro", f, i, c, flush=True)
if __name__ == "__main__":
    if os.environ.get("FIJAS"):
        for x in os.environ["FIJAS"].split(","): i, u = x.split(":"); i = int(i); dibuja(I[i] + float(u) * (I[i + 1] - I[i]), f"{OUT}/s_{i:02d}_{int(float(u) * 100):02d}.jpg")
    else:
        for n in range(int(os.environ["A"]), int(os.environ["B"]) + 1): dibuja(min(n / 24, T["total"] - .001), f"{OUT}/f_{n:04d}.jpg")
