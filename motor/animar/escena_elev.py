# Video del elevador (Professor Bolts / Profe Tuercas): arma la escena de elevador.py y anima 10 planos.
# Uso: A=0 B=100 OUT=frames python escena_elev.py   (lee out/tiempos.json)
import os, sys, json, math, random, runpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
os.environ["FASE"] = "normal"; os.environ["SOLO"] = "__ninguna__"; os.environ.setdefault("SAMPLES", "32")
G = runpy.run_path(os.path.join(AQUI, "elevador.py"), run_name="elev")
import bpy
from mathutils import Vector
sc = G["sc"]; cam = G["cam"]; car = G["car"]; cables = G["cables"]; cable = G["cable"]; cil = G["cil"]; caja = G["caja"]
CX, CW, RX, SX, SR, SZ, TECHO, CAR_Z, CW_Z, YS, ZP, MID = (G[k] for k in "CX CW RX SX SR SZ TECHO CAR_Z CW_Z YS ZP MID".split())
acero, hierro, cable_m = G["acero"], G["hierro"], G["cable_m"]; flecha_plana = G["flecha_plana"]
sc.cycles.max_bounces = 6; sc.cycles.use_adaptive_sampling = True
# ---- estilo combinado (Stupy limpio + materiales reales): EEVEE sin ruido, colores vivos, contorno suave ----
ESTILO = os.environ.get("ESTILO", "combo")
def color(nombre, rgb, met=None, rough=None):
    m = bpy.data.materials.get(nombre)
    if not m or not m.use_nodes: return
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: return
    b.inputs["Base Color"].default_value = (*rgb, 1)
    if met is not None: b.inputs["Metallic"].default_value = met
    if rough is not None: b.inputs["Roughness"].default_value = rough
def nuevo(nombre, rgb, met=0.0, rough=0.45):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough; return m
LINEA = nuevo("linea", (0.02, 0.02, 0.03), 0.0, 1.0); LINEA.use_backface_culling = True
_t = LINEA.node_tree; _e = _t.nodes.new("ShaderNodeEmission"); _e.inputs[0].default_value = (0.02, 0.02, 0.03, 1)
_t.links.new(_e.outputs[0], _t.nodes["Material Output"].inputs[0])
def contorno(o, t=0.007):
    if o.type != 'MESH' or not o.data.materials: return
    o.data.materials.append(LINEA); md = o.modifiers.new("contorno", "SOLIDIFY"); md.thickness = t; md.use_flip_normals = True
    md.material_offset = len(o.data.materials) - 1; md.offset = 1; md.use_rim = False
if ESTILO == "combo":
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = int(os.environ.get("TAA", 24))
    try: sc.eevee.use_raytracing = True
    except Exception: pass
    sc.view_settings.exposure = 0.55
    w = sc.world.node_tree.nodes.get("Background")
    if w: w.inputs[1].default_value = 0.6
    color("inox", (0.98, 0.78, 0.12), 0.2, 0.35)        # cabina amarilla
    color("acero", (0.82, 0.84, 0.86), 0.5, 0.3)
    color("riel", (0.32, 0.48, 0.7), 0.3, 0.4)          # rieles azul acero
    color("hierro", (0.27, 0.3, 0.35), 0.2, 0.5)
    color("motor", (0.1, 0.38, 0.85), 0.2, 0.4)         # motor azul
    color("cable", (0.75, 0.76, 0.78), 0.6, 0.35)
    NAR = nuevo("contrapeso_nar", (0.98, 0.42, 0.08), 0.1, 0.45)   # bloques naranjas
    for o in bpy.data.objects:
        if o.name.startswith("bloque"): o.data.materials.clear(); o.data.materials.append(NAR)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.split(".")[0] in {"piso_cab", "techo_cab", "pared_cab", "fondo_cab", "frente_cab_i", "frente_cab_d", "puerta_cab",
                "montante", "cruceta", "tabla", "zapata", "freno", "caja_freno", "riel_alma", "riel_patin", "bloque", "cw_marco_i", "cw_marco_d", "cw_tapa",
                "polea_c", "motor", "soporte", "base_maq", "regulador", "tensora", "reg_base", "hoja", "hoja_frente"}:
            contorno(o)
MOTOR = os.environ.get("MOTOR", "eevee").lower()
if MOTOR == "cycles":
    # En Cycles use_backface_culling no aplica: filtrar la cara trasera por shader para que el contorno no tape la pieza.
    _geo = _t.nodes.new("ShaderNodeNewGeometry"); _tr = _t.nodes.new("ShaderNodeBsdfTransparent")
    _mx = _t.nodes.new("ShaderNodeMixShader")
    _t.links.new(_geo.outputs["Backfacing"], _mx.inputs["Fac"])
    _t.links.new(_e.outputs[0], _mx.inputs[1]); _t.links.new(_tr.outputs[0], _mx.inputs[2])
    _t.links.new(_mx.outputs[0], _t.nodes["Material Output"].inputs[0])
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for _tipo in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = _tipo; prefs.get_devices()
            for _d in prefs.devices: _d.use = _d.type == _tipo
            if any(_d.use for _d in prefs.devices):
                print("CYCLES GPU", _tipo, [_d.name for _d in prefs.devices if _d.use], flush=True); break
        except Exception as _e_gpu: print("sin", _tipo, _e_gpu, flush=True)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
    sc.cycles.samples = int(os.environ.get("SAMPLES", 64)); sc.cycles.use_denoising = True
    sc.render.resolution_x = int(os.environ.get("W", 720)); sc.render.resolution_y = int(os.environ.get("H", 1280))

T = json.load(open("out/tiempos.json")); INI = T["inicios"]; TOTAL = T["total"]
A = int(os.environ.get("A", 0)); B = int(os.environ.get("B", 10)); OUTF = os.environ.get("OUT", "frames"); FPS = 24
os.makedirs(OUTF, exist_ok=True)
def cl(x): return max(0.0, min(1.0, x))
def e_out(x): x = cl(x); return 1 - (1 - x) ** 3
def e_in(x): x = cl(x); return x * x
def e_io(x): x = cl(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def e_back(x, s=1.7): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

# ---- tiempos clave (segundos dentro de cada plano); mezclar.py usa los mismos para los golpes ----
RIEL_T, CAB_T0, CAB_T1 = 1.0, 1.0, 1.5       # plano 1: rieles crecen, cabina baja y asienta
CORTE_F = 0.55                                # plano 6: corte de los cables (fracción del plano, con la palabra "cut")
CAIDA_T0, FRENO_F = 0.3, 0.72                 # plano 7: la cabina baja y los frenos muerden cuando dice "brakes"
CAIDA = 0.12                                  # "a little": 12 cm (la distancia real depende de la velocidad)

def caja_mundo(o):
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])
def centro(o): a, b = caja_mundo(o); return (a + b) / 2
def objs(pref): return [o for o in bpy.data.objects if o.name.startswith(pref)]
BASE = {o.name: o.location.copy() for o in bpy.data.objects}
rieles = objs("riel_alma") + objs("riel_patin"); HALF = (TECHO + 0.4) / 2
frenos = [o for o in car if o.name.startswith("freno")]
cw_obj = objs("bloque") + objs("cw_tapa") + objs("cw_marco")
bloques = sorted(objs("bloque"), key=lambda o: o.location.z)
hojas_pasillo = sorted(objs("hoja_frente"), key=lambda o: o.location.x)
hojas_pasillo = sorted(hojas_pasillo, key=lambda o: centro(o).x)
hojas_dentro = sorted([o for o in objs("hoja") if not o.name.startswith("hoja_frente") and abs(centro(o).z - (ZP + 1.05)) < 0.1], key=lambda o: centro(o).x)
RB = {o.name: caja_mundo(o)[0].z for o in rieles}
FR = {}
for o in frenos:
    c = centro(o); rail = min(RX, key=lambda x: abs(x - c.x)); FR[o.name] = 1 if c.x > rail else -1
puerta_cab = [o for o in car if o.name.startswith("puerta_cab")][0]
PC_L = caja_mundo(puerta_cab)[0].x
cab_cables = cables[0:10:2]; cw_cables = cables[1:10:2]
CWB = {o.name: (caja_mundo(o)[0].z, caja_mundo(o)[1].z) for o in cw_cables}

# pernos en la cara de la polea para que se note que gira
pernos = []
for k in range(6):
    p = cil("perno", 0.035, 0.03, (0, 0, 0), acero, rot=(math.pi / 2, 0, 0), v=16); pernos.append((p, k / 6 * 2 * math.pi))
def girar_polea(t):
    for p, a0 in pernos:
        a = a0 + t * 1.6; p.location = (SX + SR * 0.55 * math.cos(a), 0.105, SZ + SR * 0.55 * math.sin(a))

# cables cortados: tramo de abajo (sube con la cabina) + tramo de arriba (se va hacia la polea) + puntas deshilachadas hechas aquí
random.seed(7); HUECO = 0.04
TECHO_CAB = CAR_Z + 2.40; FLOJO = {}
def suave(c, n):   # Catmull-Rom por los puntos de control
    pts = [c[0]] + c + [c[-1]]; out = []
    for k in range(n):
        u = k / (n - 1) * (len(c) - 1); i = min(int(u), len(c) - 2); t = u - i
        p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
        out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out
abajo, arriba, hilos = [], [], []
for y in YS[:5]:
    cp = Vector((CX + 0.02, y - 0.13, CAR_Z + 2.83)); corte = cp + Vector((0, 0, 0.5)); top = Vector((SX - SR, y, SZ))
    b = cable(corte + Vector((0, 0, HUECO)), top); cables.remove(b); arriba.append(b)
    # tramo de abajo: curva de 20 puntos que pasa de recta (justo al cortar) a floja, doblada sobre el techo de la cabina
    j = len(abajo); dx = (j - 2) * 0.05; z0 = cp.z + 0.07
    ctrl = [Vector((cp.x, cp.y, z0)), Vector((cp.x, cp.y, z0 + 0.09)), Vector((cp.x + dx * 0.3, cp.y - 0.1, z0 + 0.12)),
            Vector((cp.x + dx * 0.6, cp.y - 0.26, z0 + 0.0)), Vector((cp.x + dx, cp.y - 0.34, TECHO_CAB + 0.15)),
            Vector((cp.x + dx * 1.1, cp.y - 0.38, TECHO_CAB + 0.009)), Vector((cp.x + dx * 1.4, cp.y - 0.5, TECHO_CAB + 0.009))]
    flojo = suave(ctrl, 20); recto = [Vector((cp.x, cp.y, z0 + 0.5 * k / 19)) for k in range(20)]
    cu = bpy.data.curves.new("cable_flojo", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.008; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(19)
    for k, p in enumerate(recto): sp.points[k].co = (*p, 1)
    a = bpy.data.objects.new("cable_flojo", cu); sc.collection.objects.link(a); a.data.materials.append(cable_m); abajo.append(a); FLOJO[a.name] = (recto, flojo)
    for punta, sgn, lista in ((corte + Vector((0, 0, HUECO)), -1, arriba),):
        for k in range(12):
            ang = k / 12 * 2.3 * 2 * math.pi; tilt = math.radians(random.uniform(8, 30)); L = random.uniform(0.015, 0.035)
            d = Vector((math.cos(ang) * math.sin(tilt), math.sin(ang) * math.sin(tilt), sgn * math.cos(tilt)))
            base = punta + Vector((math.cos(ang), math.sin(ang), 0)) * random.uniform(0.002, 0.006)
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0014, depth=L, location=base + d * L / 2); h = bpy.context.object
            h.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); h.data.materials.append(cable_m); h.name = "hilo"; lista.append(h)
BASE.update({o.name: o.location.copy() for o in bpy.data.objects})
# placa de amarre sobre la cruceta: ahí terminan los cables (que no queden sueltos en el aire)
amarre = caja("amarre", (0.16, 0.26, 0.06), (CX + 0.02, sum(YS[:5]) / 5 - 0.13, CAR_Z + 2.86), hierro, 0.008); contorno(amarre)
BASE[amarre.name] = amarre.location.copy()
resortes = []
for k, y in enumerate(YS[:5]):   # un resorte por cable (son 5)
    z0 = CAR_Z + 2.89 + (0.05 if k % 2 else 0.0)
    for v in range(6):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.0028, major_segments=16, minor_segments=6,
                                         location=(CX + 0.02, y - 0.13, z0 + 0.008 + v * 0.011))
        r = bpy.context.object; r.name = "resorte"; r.data.materials.append(acero); resortes.append(r); BASE[r.name] = r.location.copy()
mov_cab = car + abajo + [amarre] + resortes

# flechas por plano (planas, de frente a la cámara)
fill = None
bpy.ops.object.light_add(type='AREA'); fill = bpy.context.object; fill.data.size = 0.5

P_PAS = (Vector((1.4, -4.8, ZP + 1.55)), Vector((0.9, -3.4, ZP + 1.45)), Vector((MID, -1.3, ZP + 1.25)), 24)
P_FOSO = (Vector((0.95, -0.95, 1.5)), Vector((0.85, -0.9, 1.9)), Vector((-0.25, 0.35, 8.5)), 14)
P_FOSO2 = (Vector((0.6, -0.95, 0.9)), Vector((0.75, -0.95, 1.3)), Vector((-0.1, 0.4, 7.5)), 14)
P_POLEA = (Vector((1.75, -1.15, TECHO + 2.0)), Vector((1.5, -0.95, TECHO + 1.8)), Vector((SX, 0.35, SZ - 0.1)), 18)
P_CW = (Vector((1.12, -0.95, CW_Z + 1.9)), Vector((1.12, -0.95, CW_Z + 1.5)), Vector((CW, 0.55, CW_Z + 0.9)), 18)
_c0 = Vector((CX + 0.14, YS[0] - 0.13 - 0.16, CAR_Z + 3.38)); _m0 = Vector((CX + 0.02, YS[0] - 0.13, CAR_Z + 3.34))
P_CABLE = (_c0 + Vector((0.08, -0.06, 0.02)), _c0, _m0, 50)
P_FRENO = (Vector((RX[0] + 0.75, -0.75, CAR_Z - 0.55)), Vector((RX[0] + 0.75, -0.75, CAR_Z - 0.6)), Vector((RX[0], 0.0, CAR_Z - 0.3 - CAIDA)), 18)
_ym = sum(YS[:5]) / 5 - 0.13   # centro del grupo de cables sobre la cabina
P_TECHO = (Vector((CX - 0.62, _ym - 0.05, CAR_Z + 3.32)), Vector((CX - 0.55, _ym - 0.02, CAR_Z + 3.26)), Vector((CX + 0.02, _ym - 0.02, CAR_Z + 3.02)), 26)
# Otis: vista desde arriba de la cabina frenada, con los cables cortados colgando (toma nueva, no repite el foso)
P_OTIS = (Vector((-1.25, -0.9, CAR_Z + 3.75)), Vector((-1.2, -0.85, CAR_Z + 3.5)), Vector((CX + 0.1, 0.0, CAR_Z + 1.6)), 15)
PLANOS = [P_PAS, P_FOSO, P_POLEA, P_CW, P_FOSO2, P_TECHO, P_CABLE, P_FRENO, P_OTIS, P_PAS]
def flecha(punta, desde, w, campos):
    # se acerca a la cámara sobre el mismo rayo: se ve en el mismo lugar, pero queda delante de rieles y muros
    a = punta.lerp(campos, 0.45); b = desde.lerp(campos, 0.45)
    return flecha_plana(a, b, w * 0.6 * 0.55 / 0.88, campos)
FL2D = {3: (Vector((CW - 0.04, 0.4, CW_Z + 1.0)), (0.75, 0.55)), 7: (Vector((RX[0] + 0.07, -0.08, CAR_Z - CAIDA - 0.27)), (1.0, 0.25))}
FL_ACT = None
FLECHAS = {3: flecha(Vector((CW - 0.04, 0.4, CW_Z + 1.0)), Vector((CW - 0.75, -0.45, CW_Z + 0.3)), 0.035, P_CW[1]),
           7: flecha(Vector((RX[0] + 0.07, -0.08, CAR_Z - CAIDA - 0.27)), Vector((RX[0] + 0.75, -0.35, CAR_Z - CAIDA - 0.32)), 0.025, P_FRENO[1])}

def reset():
    for o in bpy.data.objects:
        if o.name in BASE and o.type != 'CAMERA' and o is not fill: o.location = BASE[o.name].copy()
    for o in rieles: o.scale.z = 1.0
    puerta_cab.scale.x = 1.0
    for o in cw_cables: o.scale.z = 1.0
    for o in abajo + arriba: o.hide_render = True
    for o in cab_cables: o.hide_render = False
    for o in cw_cables: o.scale.z = 1.0
    for v in FLECHAS.values():
        for o in v: o.hide_render = True

def estado_cortado(t_desde_corte, caida):
    # cables de la cabina cortados; el contrapeso, ya sin la cabina, cae a su amortiguador y jala el cable hacia arriba
    for o in cab_cables: o.hide_render = True
    for o in abajo + arriba: o.hide_render = False
    s = e_in(t_desde_corte / 0.9) * 3.4
    for o in arriba: o.location.z = BASE[o.name].z + s
    for o in abajo:   # cae flojo: la punta de arriba se dobla primero y el cable se acuesta sobre el techo
        if o.name in FLOJO:
            recto, flojo = FLOJO[o.name]
            for k in range(20):
                q = e_out(cl((t_desde_corte - 0.05 * (19 - k) / 19) / 0.55))
                o.data.splines[0].points[k].co = (*recto[k].lerp(flojo[k], q), 1)
    for o in mov_cab: o.location.z = BASE[o.name].z - caida
    baja = e_in(t_desde_corte / 0.9) * (CW_Z - 0.2)
    for o in cw_obj: o.location.z = BASE[o.name].z - baja
    for o in cw_cables:
        bot, top = CWB[o.name]; sz = (top - bot + baja) / (top - bot)   # cilindro con su origen al centro: se alarga hacia abajo
        o.scale.z = sz; o.location.z = BASE[o.name].z - baja / 2

def frenar(k):
    for o in frenos:
        o.location.x = BASE[o.name].x - FR[o.name] * (0.06 - 0.037) * k; o.location.z = o.location.z + 0.06 * k

def camara(P, u, D, temblor=0.0):
    p0, p1, mira, lente = P; k = e_io(u / max(D, 0.01)); pos = p0.lerp(p1, k)
    if temblor: pos = pos + Vector((math.sin(u * 61) * temblor, 0, math.cos(u * 47) * temblor))
    cam.data.lens = lente; cam.location = pos; cam.rotation_euler = (mira - pos).to_track_quat('-Z', 'Y').to_euler()
    fill.location = pos + Vector((0, 0, 0.15)); fill.rotation_euler = cam.rotation_euler; fill.data.energy = 25 if lente < 40 else 3

def plano(i, u, D):
    global FL_ACT
    reset(); camara(PLANOS[i], u, D); girar_polea(INI[i] + u)
    if i == 1:   # rieles crecen desde el foso y la cabina baja a su lugar
        k = e_out(u / RIEL_T)
        dz = 3.5 * (1 - e_back((u - CAB_T0) / (CAB_T1 - CAB_T0)))
        for o in mov_cab: o.location.z = BASE[o.name].z + dz
    if i == 3:   # el contrapeso se arma bloque por bloque
        n = len(bloques); paso = max(0.12, (D - 0.7) / n)
        for k, o in enumerate(bloques):
            t0 = 0.3 + k * paso; o.location.z = BASE[o.name].z + 1.2 * (1 - e_out((u - t0) / (paso * 0.9)))
        if u >= 0.3 + n * paso: FL_ACT = (3, u - 0.3 - n * paso)
    if i == 4:   # balanza: sube la cabina, baja el contrapeso
        d = 0.9 * math.sin(math.pi * cl(u / D))
        for o in mov_cab: o.location.z = BASE[o.name].z + d
        for o in cw_obj: o.location.z = BASE[o.name].z - d
    if i == 6 and u >= CORTE_F * D: estado_cortado(u - CORTE_F * D, 0.0)
    if i == 7:
        CAIDA_T1 = FRENO_F * D; k = e_in((u - CAIDA_T0) / (CAIDA_T1 - CAIDA_T0)); estado_cortado(5.0, CAIDA * k)
        if u >= CAIDA_T1: frenar(1.0)
        camara(P_FRENO, u, D, temblor=0.006 * max(0.0, 1 - (u - CAIDA_T1) / 0.35) if u >= CAIDA_T1 else 0.0)
        if u >= CAIDA_T1 + 0.4: FL_ACT = (7, u - CAIDA_T1 - 0.4)
    if i in (8, 9): estado_cortado(5.0, CAIDA); frenar(1.0)
    if i == 9:   # se abren las puertas del pasillo: la cabina quedó unos centímetros abajo, frenada
        k = e_io((u - 0.4) / 1.2)
        for grupo in (hojas_pasillo, hojas_dentro):
            for j, o in enumerate(grupo): o.location.x = BASE[o.name].x + (-1 if j == 0 else 1) * 0.43 * k
        sx = 1 - 0.94 * k; puerta_cab.scale.x = sx; puerta_cab.location.x = PC_L * (1 - sx)

print("INFO hojas", [(o.name, tuple(round(v, 2) for v in centro(o))) for o in hojas_pasillo + hojas_dentro], "frenos", FR, "PC_L", round(PC_L, 3), "cwc", [(tuple(round(v, 2) for v in o.location), tuple(round(v, 2) for v in o.rotation_euler)) for o in cw_cables[:1]], flush=True)
N = int(round(TOTAL * FPS)) + 1
LISTA = [int(x) for x in os.environ.get("FRAMES", "").split(",") if x] or range(A, min(B, N - 1) + 1)
FLJ = {}
for f in LISTA:
    t = f / FPS
    i = max(j for j in range(len(INI)) if INI[j] <= t + 1e-6)
    D = (INI[i + 1] if i + 1 < len(INI) else TOTAL) - INI[i]
    FL_ACT = None; plano(i, t - INI[i], D)
    if FL_ACT:   # la flecha se dibuja plana encima del cuadro (flechas2d.py): aquí solo se guarda adónde apunta
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update(); q = world_to_camera_view(sc, cam, centro(bloques[len(bloques) // 2]) if FL_ACT[0] == 3 else FL2D[FL_ACT[0]][0])
        FLJ[f] = [round(q.x, 4), round(1 - q.y, 4), *FL2D[FL_ACT[0]][1], round(FL_ACT[1], 3)]
        json.dump(FLJ, open(os.path.join(OUTF, f"fl_{A}.json"), "w"))
    sc.render.filepath = "/tmp/r.png"; bpy.ops.render.render(write_still=True)
    from PIL import Image
    Image.open("/tmp/r.png").convert("RGB").save(os.path.join(OUTF, f"f_{f:04d}.jpg"), quality=92)
    print("Saved", f, flush=True)
