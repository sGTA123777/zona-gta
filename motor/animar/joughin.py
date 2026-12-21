# Charles Joughin (33 años en 1912), según su foto: delgado, pelo oscuro corto, bigote fino, orejas visibles. Filipina blanca y chaleco de corcho (foto del chaleco real).
from comic3d import *
PIEL = ("efb48e", "d18d68", "8f5548"); BLA = ("f1eee6", "c6cad8", "7a819f"); PEL = ("3a2a26", "261a1a", "150e11"); LONA = ("e9d9b4", "c9b081", "866f58"); PIEL_ACT = PIEL; PAN = ("39405a", "272c42", "161928")
def bloque(c, r, m, padre, g=.005, rot=(0, 0, 0), bis=.012):
    bpy.ops.mesh.primitive_cube_add(location=c, rotation=rot); o = bpy.context.object; o.scale = r; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("b", 'BEVEL'); b.width = bis; b.segments = 3; o.data.materials.append(m); bpy.ops.object.shade_smooth(); linea(o, g); o.parent = padre; return o
def cabeza(z, k, gesto="serio", mira=0.0, pelo=PEL, bigote=True, y0=0.0):
    piel, pel, p = tono(*PIEL_ACT), tono(*pelo), k["padre"]; Y = lambda y: y + y0
    fundir([eli((0, Y(.012), z + .045), (.088, .108, .098)), eli((0, Y(-.03), z - .03), (.074, .078, .08)), eli((0, Y(-.052), z - .092), (.04, .04, .032)), eli((-.045, Y(-.02), z - .062), (.032, .05, .036)), eli((.045, Y(-.02), z - .062), (.032, .05, .036)),
            eli((-.047, Y(-.074), z - .012), (.026, .026, .022)), eli((.047, Y(-.074), z - .012), (.026, .026, .022)), eli((0, Y(-.082), z + .042), (.062, .024, .014)),
            cap((0, Y(-.1), z + .03), (0, Y(-.124), z - .016), .0095, .0145), eli((-.0125, Y(-.113), z - .02), .0095), eli((.0125, Y(-.113), z - .02), .0095),
            eli((-.09, Y(.018), z + .006), (.011, .024, .034)), eli((.09, Y(.018), z + .006), (.011, .024, .034)), eli((0, Y(-.092), z - .062), (.026, .014, .013)), cap((0, Y(.015), z - .07), (0, Y(.028), z - .185), .054, .062)], piel, vox=.0045, suave=4, g=.0042, **k)
    for s in (-1, 1):
        solo(eli((s * .0335, Y(-.0905), z + .0145), (.0165, .009, .0098 if gesto != "susto" else .0125)), plano("f6f2ea"), .002, p)
        solo(eli((s * .0335 + mira, Y(-.0985), z + .0145), (.0078, .0035, .0085)), plano("4a3426"), 0, p); solo(eli((s * .0335 + mira - .0025, Y(-.102), z + .018), .0019), plano("ffffff"), 0, p)
        fundir([eli((s * .0335, Y(-.0895), z + .0265), (.02, .0125, .0052))], piel, vox=.003, suave=1, g=.0022, **k)
        a, b, c = ((.044, .05, .042) if gesto == "serio" else (.058, .056, .044))
        fundir([tubo([(s * .012, Y(-.102), z + a), (s * .036, Y(-.1), z + b), (s * .06, Y(-.08), z + c)], [.0056, .0072, .0035])], pel, vox=.003, suave=1, g=.002, **k)
        fundir([eli((s * .083, Y(.03), z + .062), (.012, .052, .042)), eli((s * .085, Y(-.004), z + .03), (.007, .013, .022))], pel, vox=.0045, suave=2, g=.003, **k)
        if bigote: fundir([tubo([(0, Y(-.112), z - .0385), (s * .02, Y(-.111), z - .043), (s * .037, Y(-.1), z - .0455), (s * .047, Y(-.09), z - .0385)], [.0066, .0072, .005, .002])], pel, vox=.0028, suave=1, g=.002, **k)
    solo(eli((0, Y(-.1), z - .058), (.017, .009, .0035 if gesto == "serio" else .0095)), plano("5b2422"), .002, p)
    fundir([eli((0, Y(.035), z + .085), (.092, .1, .07)), eli((0, Y(.075), z + .03), (.08, .062, .085))] + [eli((x, Y(-.052 + abs(x) * .5), z + .118 - abs(x) * .28), (.026, .026, .02)) for x in (-.056, -.028, 0, .028, .056)], pel, vox=.0055, suave=3, g=.004, **k)
def mano(c, d, pul, k, abre=False):
    c, d, p = V(c), V(d).normalized(), V(pul).normalized(); n = d.cross(p).normalized(); q = [eli(c, (.032, .032, .032)), eli(c + d * .012, .031)]
    for i in range(4):
        b = c + d * .026 + p * (.0235 - .0158 * i); m = b + d * .03 + n * (.004 if abre else .01); f = m + (d * .024 + n * .004 if abre else -d * .004 + n * .027); q.append(tubo([tuple(b), tuple(m), tuple(f)], [.0112, .0105, .0092]))
    q.append(tubo([tuple(c + p * .022), tuple(c + p * .044 + n * .014 + d * .008), tuple(c + p * .042 + d * .024 + n * .026)], [.0132, .0118, .0095])); fundir(q, tono(*PIEL_ACT), vox=.0045, suave=2, g=.0038, **k)
def joughin(m1, m2, c1, c2, padre=None, gesto="serio", mira=0., dedos=((0, -1, 0), (0, -1, 0)), pulg=((0, 0, 1), (0, 0, 1)), abre=False, piernas=((.09, .02, .44), (.1, .04, .07), (-.09, -.02, .44), (-.1, .0, .07)), cab=(0, 0)):
    """m = muñecas, c = codos (izq = x negativa primero). Mide 1.72."""
    k = dict(padre=padre); bla, pan, lona = tono(*BLA), tono(*PAN), tono(*LONA)
    fundir([eli((0, .02, 1.2), (.165, .1, .13)), eli((0, .012, 1.03), (.15, .102, .15)), eli((0, .02, .9), (.15, .108, .09)), eli((-.15, .025, 1.29), .06), eli((.15, .025, 1.29), .06), eli((0, .03, 1.34), (.1, .06, .04))], bla, vox=.009, suave=5, g=.0055, **k)
    fundir([tubo([(math.cos(a) * .073, .022 + math.sin(a) * .072, 1.388 + .012 * math.sin(a)) for a in [math.radians(x) for x in range(-75, 256, 30)]], [.019] * 12)], bla, vox=.0055, suave=1, g=.004, **k)
    # chaleco: 6 paneles de corcho forrados, hombreras y dos cintas anudadas
    for s in (-1, 1):
        for zc, h in ((1.255, .052), (1.14, .056), (.99, .086)): bloque((s * .083, -.112, zc), (.077, .034, h), lona, padre, .0045, (0, 0, s * .16), .016); bloque((s * .083, .135, zc), (.077, .03, h), lona, padre, .0045, (0, 0, -s * .16), .016)
        fundir([tubo([(s * .105, -.1, 1.3), (s * .11, -.05, 1.362), (s * .11, .05, 1.368), (s * .105, .125, 1.3)], [.03, .034, .034, .03])], lona, vox=.007, suave=2, g=.0045, **k)
    cin = tono("f3ead2", "d8c8a0", "94805f")
    for zc in (1.198, 1.08):
        fundir([tubo([(math.cos(a) * .172, .012 + math.sin(a) * .158, zc) for a in [math.radians(x) for x in range(0, 361, 20)]], [.0065] * 19)], cin, vox=.004, suave=1, g=.003, **k)
        for s in (-1, 1): fundir([tubo([(0, -.153, zc), (s * .03, -.162, zc + .018), (s * .042, -.158, zc - .002), (0, -.153, zc)], [.005] * 4), tubo([(0, -.153, zc), (s * .017, -.158, zc - .045), (s * .026, -.152, zc - .085)], [.005, .005, .004])], cin, vox=.0035, suave=1, g=.0025, **k)
    for (rod, tob, s) in ((piernas[0], piernas[1], 1), (piernas[2], piernas[3], -1)):
        fundir([tubo([(s * .075, .02, .86), rod, tob], [.088, .062, .05])], pan, vox=.009, suave=4, g=.0055, **k); t = V(tob); fundir([cap(tuple(t + V((0, .02, -.03))), tuple(t + V((s * .02, -.13, -.045))), .04, .034)], tono("3b2a26", "271b1a", "140d0f"), vox=.007, suave=2, g=.005, **k)
    for h, c, m, de, pu in (((-.155, .025, 1.29), c1, m1, dedos[0], pulg[0]), ((.155, .025, 1.29), c2, m2, dedos[1], pulg[1])):
        d = (V(m) - V(c)).normalized(); fundir([tubo([h, c, m], [.056, .047, .037])], bla, vox=.0075, suave=4, g=.005, **k); fundir([cap(tuple(V(m) - d * .015), tuple(V(m) + d * .012), .041, .041)], bla, vox=.0055, suave=1, g=.004, **k); mano(V(m) + d * .045, de, pu, k, abre)
    cabeza(1.535, k, gesto, mira)
def silla(padre):
    """Silla de cubierta plegable de madera con listones (steamer chair)."""
    m = tono("b9793f", "935a2c", "54301f"); 
    def L(a, b, r=.014):
        q = cap(a, b, r); [bpy.data.objects.remove(o) for o in q[1:]]; solo([q[0]], m, .004, padre)
    for s in (-1, 1):
        L((s * .25, -.62, 0), (s * .25, .3, 0), .017); L((s * .25, .3, 0), (s * .25, .78, .42), .017); L((s * .25, -.5, 0), (s * .25, -.42, -.27)); L((s * .25, .25, 0), (s * .25, .38, -.27)); L((s * .27, -.05, .2), (s * .27, .52, .2), .018); L((s * .27, 0, 0), (s * .27, 0, .2))
    for i in range(12): bloque((0, -.58 + i * .076, .012), (.25, .027, .008), m, padre, .003, bis=.004)
    for i in range(7): bloque((0, .35 + i * .064, .045 + i * .056), (.25, .027, .008), m, padre, .003, (math.radians(41), 0, 0), .004)
