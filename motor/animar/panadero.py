# Personaje: Charles Joughin, jefe de panaderos del Titanic (caricatura propia). Mira hacia -Y. Mide ~1.95 con gorro.
from comic3d import *
PIEL = ("f2b48c", "d98f66", "9c5a48"); BLA = ("f7f3ea", "cfd3e0", "8088ad"); PEL = ("6b3a22", "4d2818", "2c1712")
def panadero(pose="botella", padre=None):
    piel, bla, pel = tono(*PIEL), tono(*BLA), tono(*PEL); z = 1.475; k = dict(padre=padre)
    # cabeza: cráneo, mandíbula, pómulos, nariz, orejas y ceño fundidos
    fundir([eli((0, .01, z + .035), (.112, .128, .125)), eli((0, -.022, z - .062), (.086, .092, .074)), eli((0, -.062, z - .098), (.046, .04, .034)),
            eli((-.058, -.075, z - .02), (.04, .034, .032)), eli((.058, -.075, z - .02), (.04, .034, .032)), eli((-.044, -.098, z + .052), (.042, .022, .016)), eli((.044, -.098, z + .052), (.042, .022, .016)),
            cap((0, -.108, z + .035), (0, -.146, z - .012), .015, .027), eli((-.02, -.13, z - .016), .015), eli((.02, -.13, z - .016), .015),
            eli((-.115, .012, z + .0), (.016, .03, .038)), eli((.115, .012, z + .0), (.016, .03, .038)), cap((0, .01, z - .1), (0, .02, z - .22), .07, .085)], piel, vox=.0055, suave=5, g=.005, **k)
    for s in (-1, 1):
        solo(eli((s * .044, -.1, z + .025), (.027, .017, .019)), plano("fbf8f0"), .003, padre); solo(eli((s * .042, -.1165, z + .024), (.0125, .005, .0135)), plano("3f6f9c"), 0, padre)
        solo(eli((s * .042, -.121, z + .024), (.0065, .003, .0075)), plano("120c14"), 0, padre); solo(eli((s * .042 - .005, -.1235, z + .029), .0028), plano("ffffff"), 0, padre)
        fundir([eli((s * .044, -.103, z + .041), (.031, .02, .0095))], piel, vox=.004, suave=2, g=.003, **k)
        fundir([tubo([(s * .014, -.124, z + .066), (s * .048, -.126, z + .079), (s * .082, -.1, z + .066)], [.0085, .0105, .005])], pel, vox=.004, suave=2, g=.003, **k)
        fundir([eli((s * .101, .012, z + .06), (.02, .06, .045)), eli((s * .106, -.018, z + .02), (.012, .02, .036))], pel, vox=.006, suave=2, g=.004, **k)
    fundir([tubo([(0, -.138, z - .046), (s * .036, -.134, z - .053), (s * .068, -.112, z - .06), (s * .09, -.088, z - .042)], [.0165, .0175, .012, .005]) for s in (-1, 1)], pel, vox=.0045, suave=3, g=.004, **k)
    solo(eli((0, -.112, z - .077), (.026, .012, .0065)), plano("5a1d22"), .003, padre)
    fundir([eli((0, .07, z + .02), (.1, .075, .09))], pel, vox=.007, suave=3, g=.005, **k)
    # gorro de panadero
    fundir([cap((0, .012, z + .1), (0, .018, z + .165), .117, .121)], bla, vox=.008, suave=2, g=.006, **k)
    fundir([eli((math.cos(a) * .078, .02 + math.sin(a) * .078, z + .245 + .014 * math.sin(a * 3)), (.072, .072, .07)) for a in [i * math.pi / 3.5 for i in range(7)]] + [eli((0, .02, z + .27), (.1, .1, .075)), eli((.05, .0, z + .3), (.08, .08, .05))], bla, vox=.008, suave=3, g=.006, **k)
    # torso robusto con filipina, cuello, botones, mandil
    fundir([eli((0, .02, 1.13), (.205, .135, .16)), eli((0, -.012, .93), (.2, .165, .19)), eli((0, .02, .78), (.185, .14, .12)), eli((-.17, .025, 1.21), .083), eli((.17, .025, 1.21), .083), eli((0, .03, 1.26), (.13, .09, .06))], bla, vox=.012, suave=6, g=.007, **k)
    fundir([tubo([(math.cos(a) * .085, .018 + math.sin(a) * .08, 1.305 - .012 * math.sin(a)) for a in [math.radians(x) for x in range(-75, 256, 30)]], [.021] * 12)], bla, vox=.007, suave=2, g=.005, **k)
    for s in (-1, 1):
        for i, zz in enumerate((1.19, 1.1, 1.01)): solo(eli((s * .05, (-.118, -.142, -.166)[i], zz), (.013, .008, .013)), plano("2b2f4d"), .003, padre)
    man = tono("d8dbe8", "aeb4cc", "646c94")
    fundir([eli((0, -.02, .86), (.206, .174, .1)), cap((0, -.012, .84), (0, -.012, .5), .19, .2)], man, vox=.012, suave=8, g=.007, **k)
    fundir([tubo([(math.cos(a) * .207, -.012 + math.sin(a) * .178, .93) for a in [math.radians(x) for x in range(0, 361, 24)]], [.016] * 16)], man, vox=.007, suave=1, g=.004, **k)
    pan = tono("3d4468", "2b3050", "181a30")
    for s in (-1, 1):
        fundir([tubo([(s * .09, .02, .72), (s * .105, .0, .42), (s * .11, .02, .12)], [.105, .082, .07])], pan, vox=.012, suave=5, g=.007, **k)
        fundir([eli((s * .115, -.05, .045), (.062, .125, .048)), eli((s * .112, .03, .07), (.055, .06, .06))], tono("4a2c20", "331d16", "1a0f0f"), vox=.009, suave=3, g=.006, **k)
    def mano(c, d, pul, cerrada=True):
        """c centro, d dirección de los nudillos, pul lado del pulgar."""
        c, d, p = V(c), V(d).normalized(), V(pul).normalized(); n = d.cross(p).normalized(); q = [eli(c, .043)]
        for i in range(4):
            b = c + d * .03 + p * (.03 - .021 * i); m = b + d * .036 + n * .012; f = m - d * .004 + n * .034
            q.append(tubo([tuple(b), tuple(m), tuple(f)], [.0145, .0138, .0125]))
        q.append(tubo([tuple(c + p * .03), tuple(c + p * .055 + n * .02), tuple(c + p * .05 + d * .025 + n * .036)], [.017, .015, .0125]))
        fundir(q, piel, vox=.0055, suave=3, g=.0045, **k)
    def brazo(h, c, m, r=.066):
        fundir([tubo([h, c, m], [.08, r, .054])], bla, vox=.01, suave=5, g=.007, **k); d = (V(m) - V(c)).normalized()
        fundir([cap(tuple(V(m) - d * .02), tuple(V(m) + d * .02), .06, .06)], bla, vox=.007, suave=2, g=.005, **k); return V(m) + d * .065, d
    if pose == "botella":
        c, d = brazo((-.2, .02, 1.2), (-.345, -.02, .98), (-.255, -.2, 1.13)); mano(c, (.55, -.8, .1), (0, 0, 1))
        bo = V((-.215, -.285, 1.14)); vi = tono("c9822b", "9a5a1c", "5a2f16"); fundir([cap(tuple(bo + V((0, 0, -.1))), tuple(bo + V((0, 0, .045))), .036, .036), cap(tuple(bo + V((0, 0, .06))), tuple(bo + V((0, 0, .145))), .02, .0145)], vi, vox=.005, suave=3, g=.005, **k)
        solo(cap(tuple(bo + V((0, 0, .15))), tuple(bo + V((0, 0, .17))), .013), plano("d9b98a"), .003, padre)
        c, d = brazo((.2, .02, 1.2), (.36, .03, .99), (.29, -.13, .84)); mano(c, d, (-.4, -.6, .3))
    else:  # nadando: brazos abiertos sobre el agua
        for s in (-1, 1): c, d = brazo((s * .2, .02, 1.2), (s * .4, -.06, 1.13), (s * .52, -.23, 1.2)); mano(c, (s * .3, -.7, .5), (-s, 0, .3))
