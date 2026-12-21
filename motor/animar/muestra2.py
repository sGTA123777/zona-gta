# Muestras con referencias reales. Uso: python muestra2.py <pasada> <salida.png>
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from joughin import *; from barco_real import *
Q, OUT = sys.argv[1], sys.argv[2]; W, H = 1080, 1920; s = escena(W, H, 8)
def nodo(loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new("n", None); s.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o
def ren(): s.render.filepath = OUT; bpy.ops.render.render(write_still=True)
def cam1(): camara(s, (-1.0, -4.3, 1.45), (.38, 0, 1.3), 52, 3)
if Q == "silla":   # B deck: lanzando sillas por las ventanas grandes
    n = nodo((.3, 0, 0), (0, 0, 60)); joughin((-.25, -.42, 1.62), (.25, -.42, 1.62), (-.3, -.24, 1.32), (.3, -.24, 1.32), n, "susto", .004, ((0, -.3, 1), (0, -.3, 1)), ((1, 0, 0), (-1, 0, 0)), False, ((.1, -.12, .46), (.12, -.16, .07), (-.09, .1, .44), (-.1, .22, .08)))
    c = nodo((0, -.62, 1.76), (14, 0, 0)); c.parent = n; silla(c); sol((50, 0, -40), 3.2); cam1(); ren()
if Q == "pasillo":
    bl, ma, os_ = tono("dcd8d0", "b5b5c2", "6d7290"), tono("a8794e", "8a6040", "4e3630"), tono("4a5270", "343a55", "1d2136"); r = nodo()
    for i in range(34): bloque((-2.3 + i * .125, 6, -.03), (.0585, 14, .03), tono("a8794e", "8f6442", "4e3630") if i % 3 else tono("9c6e46", "835b3c", "4e3630"), r, .0, bis=.004)
    bloque((-2.2, 6, 1.35), (.08, 14, 1.4), bl, r, .008); bloque((0, 6, 2.86), (2.3, 14, .05), bl, r, .008)
    for i in range(12): bloque((0, -2 + i * 1.5, 2.76), (2.2, .05, .07), bl, r, .008)
    bloque((1.75, 6, .5), (.06, 14, .5), bl, r, .008); bloque((1.72, 6, 1.02), (.1, 14, .03), ma, r, .008); bloque((1.75, 6, 2.55), (.06, 14, .3), bl, r, .008)
    for i in range(10): bloque((1.75, -2.6 + i * 1.9, 1.6), (.07, .12, .8), bl, r, .008)
    for i in range(8):
        y = -.8 + i * 1.9; bloque((-2.1, y, 1.55), (.03, .42, .48), ma, r, .008); bloque((-2.075, y, 1.55), (.02, .36, .42), plano("ffcf7d"), r, .006); bloque((-2.05, y, 1.55), (.012, .012, .42), ma, r, 0); bloque((-2.05, y, 1.66), (.012, .36, .012), ma, r, 0)
        solo(eli((-.2, y + .9, 2.66), (.1, .1, .06)), plano("fff0c0"), .008, r)
    for y in (1.6, 3.0, 4.4): c = nodo((-1.5, y, .3), (0, 0, 90)); silla(c)
    sol((38, 0, 35), 2.6); bpy.context.object.data.use_shadow = False; cam1(); ren()
if Q == "barco":
    n = nodo((0, 0, 0), (0, 0, 0)); m = nodo(); n.parent = m; titanic(n); n.rotation_euler = (0, math.radians(23), 0); m.rotation_euler = (0, 0, math.radians(-38)); m.location = (0, 0, float(os.environ.get("Z", -.6))); sol((52, 0, -32), 3.0); camara(s, (-7, -30, 1.4), (-1.6, 0, 2.2), 44); ren()
if Q == "flota":
    n = nodo((0, 0, 0), (0, 0, 14)); joughin((-.27, -.33, 1.2), (.27, -.33, 1.18), (-.31, -.08, 1.1), (.31, -.08, 1.1), n, "susto", .003, ((-.5, -.9, .1), (.5, -.9, .1)), ((.8, 0, .6), (-.8, 0, .6)), True); sol((58, 0, 50), 3.0); camara(s, (0, -2.75, 1.62), (0, 0, 1.36), 55); ren()
if Q == "colapsable":   # bote plegable B volcado con hombres de pie encima
    r = nodo((0, 0, 0), (0, 0, 8)); ma = tono("d8d2c2", "a9a8ac", "5f6278"); fundir([eli((0, 0, -.12), (4.1, 1.15, .5))], ma, .06, 4, .02, r)
    for q in (-.8, -.45, 0, .45, .8): fundir([tubo([(x, q * (1 - (x / 4.1) ** 2) ** .5 * 1.1, -.12 + .5 * max(0, 1 - (x / 4.1) ** 2 - (q * .92) ** 2 * (1 - (x / 4.1) ** 2)) ** .5) for x in [-3.8 + i * .4 for i in range(20)]], [.025] * 20)], ma, .02, 1, .008, r)
    random.seed(5); lo = tono(*LONA)
    for i in range(15):
        x = -3.0 + i * .43; y = random.uniform(-.35, .4); h = random.uniform(.93, 1.05); z0 = .22; p = nodo((x, y, z0), (random.uniform(-5, 5), random.uniform(-7, 7), random.uniform(-50, 50))); p.parent = r; p.scale = (h,) * 3; k = dict(padre=p)
        a = tono(*random.choice([("3b435f", "282e45", "171a29"), ("4b4038", "332b28", "1c1719"), ("2f3440", "20242f", "12141b"), ("5a4a3a", "3f3329", "221b1a")]))
        fundir([tubo([(s_ * .08, 0, .8), (s_ * .09, -.03, .42), (s_ * .1, 0, .04)], [.09, .07, .06]) for s_ in (-1, 1)] + [eli((0, .01, 1.12), (.18, .12, .26)), eli((0, .01, .86), (.17, .12, .14))] + [tubo([(s_ * .17, .01, 1.28), (s_ * .24, -.05, 1.02), (s_ * .14, -.2, 1.02)], [.065, .055, .045]) for s_ in (-1, 1)], a, .02, 3, .008, **k)
        if i % 3: bloque((0, -.12, 1.13), (.15, .035, .15), lo, p, .006, bis=.02); bloque((0, .13, 1.13), (.15, .035, .15), lo, p, .006, bis=.02)
        for s_ in (-1, 1): solo(eli((s_ * .034, -.104, 1.565), (.014, .01, .013)), plano("1b1416"), 0, p); solo(eli((s_ * .034, -.106, 1.592), (.022, .008, .005)), plano("1b1416"), 0, p)
        solo(eli((0, -.12, 1.54), (.013, .02, .022)), tono(*PIEL), .003, p); solo(eli((0, -.1, 1.492), (.024, .012, .006)), plano("5b2422" if i % 3 else "2b1b18"), 0, p)
        fundir([eli((0, -.01, 1.55), (.085, .1, .12)), cap((0, 0, 1.4), (0, 0, 1.5), .055)], tono(*PIEL), .012, 2, .006, **k); fundir([eli((0, .02, 1.6), (.092, .105, .085))] + ([cap((0, -.09, 1.6), (0, -.13, 1.59), .05)] if i % 2 else []), tono(*random.choice([PEL, PAN, ("6a4a30", "4a3222", "2a1c16")])), .012, 2, .006, **k)
    sol((60, 0, 55), 3.0); camara(s, (0, -21, 1.5), (0, 0, 1.2), 62); ren()
