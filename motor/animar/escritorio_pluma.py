# Prueba de look realista (estilo "archviz" de Stupy Doo): silla monobloc en un patio mexicano
# con assets profesionales CC0 de Poly Haven (texturas PBR, plantas, HDRI de atardecer), Cycles.
# Corre en GitHub Actions (animar.yml). Salida: out/real_*.png + out/log de assets usados.
import bpy, math, os, sys, json, random, requests
from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import pluma

OUT = os.path.abspath("out"); CACHE = "/tmp/ph"; os.makedirs(CACHE, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "ZonaGtaRenderBot/1.0 (https://github.com/sGTA123777/zona-gta)"
API = "https://api.polyhaven.com"
W, H = int(os.environ.get("W", 720)), int(os.environ.get("H", 1280))
SAMPLES = int(os.environ.get("SAMPLES", 128))

def bajar(url):
    p = os.path.join(CACHE, url.split("/")[-1])
    if not os.path.exists(p):
        r = S.get(url, timeout=120); r.raise_for_status(); open(p, "wb").write(r.content)
    return p

LISTA = {}
def lista(t):
    if t not in LISTA: LISTA[t] = S.get(f"{API}/assets?t={t}", timeout=60).json()
    return LISTA[t]

def elegir(t, preferidos, palabras):
    L = lista(t)
    for p in preferidos:
        if p in L: return p
    for k, v in L.items():
        txt = (k + " " + " ".join(v.get("tags", [])) + " " + " ".join(v.get("categories", []))).lower()
        if all(w in txt for w in palabras): return k
    raise SystemExit(f"sin asset {t} {palabras}")

USADOS = []
def textura(nombre, preferidos, palabras, escala=1.0, res="2k", desplaza=0.0):
    a = elegir("textures", preferidos, palabras); USADOS.append(("textura", a)); f = S.get(f"{API}/files/{a}", timeout=60).json()
    def mapa(*claves):
        for c in claves:
            if c in f and res in f[c]:
                d = f[c][res]; return bajar((d.get("jpg") or d.get("png") or list(d.values())[0])["url"])
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (escala, escala, escala)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    def img(path, color=True):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path); n.projection = "BOX"; n.projection_blend = 0.15
        if not color: n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], n.inputs[0]); return n
    d = mapa("Diffuse", "diff"); r = mapa("Rough", "rough"); n = mapa("nor_gl", "Normal"); ao = mapa("AO", "ao"); dp = mapa("Displacement", "disp")
    if d:
        di = img(d)
        if ao:
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs["Factor"].default_value = 0.7
            nt.links.new(di.outputs[0], mix.inputs["A"]); nt.links.new(img(ao, False).outputs[0], mix.inputs["B"]); nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else: nt.links.new(di.outputs[0], bsdf.inputs["Base Color"])
    if r: nt.links.new(img(r, False).outputs[0], bsdf.inputs["Roughness"])
    if n:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img(n, False).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    if dp and desplaza > 0:
        dn = nt.nodes.new("ShaderNodeDisplacement"); dn.inputs["Scale"].default_value = desplaza; dn.inputs["Midlevel"].default_value = 0.5
        nt.links.new(img(dp, False).outputs[0], dn.inputs["Height"]); nt.links.new(dn.outputs[0], nt.nodes["Material Output"].inputs["Displacement"])
        try: m.displacement_method = 'BOTH'
        except Exception: pass
    return m

def modelo(preferidos, palabras, res="1k"):
    a = elegir("models", preferidos, palabras); USADOS.append(("modelo", a)); f = S.get(f"{API}/files/{a}", timeout=60).json()
    g = f["gltf"].get(res) or list(f["gltf"].values())[0]; g = g["gltf"]
    carpeta = os.path.join(CACHE, a); os.makedirs(carpeta, exist_ok=True)
    main = os.path.join(carpeta, g["url"].split("/")[-1])
    if not os.path.exists(main): open(main, "wb").write(S.get(g["url"], timeout=120).content)
    for rel, inc in g.get("include", {}).items():
        p = os.path.join(carpeta, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        if not os.path.exists(p): open(p, "wb").write(S.get(inc["url"], timeout=120).content)
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=main)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    raiz = bpy.data.objects.new(a, None); bpy.context.scene.collection.objects.link(raiz)
    for o in nuevos:
        if o.parent is None: o.parent = raiz
    return raiz, nuevos

def coleccion(raiz, nuevos, nombre):
    c = bpy.data.collections.new(nombre)
    for o in nuevos:
        for uc in list(o.users_collection): uc.objects.unlink(o)
        c.objects.link(o)
    return c

def caja(nombre, tam, loc, mat, bisel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = nombre; o.scale = tam
    bpy.ops.object.transform_apply(scale=True)
    if bisel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bisel; b.segments = 3
    o.data.materials.append(mat); return o

# ---------------- escena: escritorio con cuaderno y luz de ventana ----------------
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.transmission_bounces = 16; sc.cycles.max_bounces = 16
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.view_settings.exposure = 0.15
random.seed(4)
hd = elegir("hdris", ["small_empty_room_1", "small_empty_room_3", "brown_photostudio_02"], ["indoor"])
USADOS.append(("hdri", hd)); fh = S.get(f"{API}/files/{hd}", timeout=60).json(); hp = bajar(fh["hdri"]["2k"]["hdr"]["url"])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hp); nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0])
nt.nodes["Background"].inputs[1].default_value = 1.2
# luz de ventana: área grande, cálida, de lado y atrás + rebote suave
bpy.ops.object.light_add(type='AREA', location=(-0.9, 0.9, 0.9)); ven = bpy.context.object; ven.data.size = 1.2; ven.data.energy = 120; ven.data.color = (1.0, 0.92, 0.8)
ven.rotation_euler = (Vector((0, 0, 0)) - ven.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(0.6, -0.8, 0.7)); reb = bpy.context.object; reb.data.size = 1.0; reb.data.energy = 20; reb.data.color = (0.85, 0.9, 1.0)
reb.rotation_euler = (Vector((0, 0, 0)) - reb.location).to_track_quat('-Z', 'Y').to_euler()
# sol claro y parejo (look luminoso de Stupy Doo)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(40), math.radians(-15), math.radians(-30))); sol = bpy.context.object
sol.data.energy = 3.2; sol.data.angle = math.radians(6); sol.data.color = (1.0, 0.96, 0.9)

m_mesa = textura("mesa", ["oak_veneer_01", "plywood", "wood_table_001"], ["wood"], escala=1.2)
caja("mesa", (1.4, 0.9, 0.04), (0.1, 0.15, -0.02), m_mesa, 0.004)
pared_m = bpy.data.materials.new("pared"); pared_m.use_nodes = True; bw = pared_m.node_tree.nodes["Principled BSDF"]
bw.inputs["Base Color"].default_value = (0.62, 0.8, 0.86, 1); bw.inputs["Roughness"].default_value = 0.9
caja("pared", (3.0, 0.05, 1.6), (0.1, 0.62, 0.78), pared_m, 0)
# cuaderno: pasta + hojas de raya (líneas azul claro y margen rojo)
papel = bpy.data.materials.new("papel"); papel.use_nodes = True; ntp = papel.node_tree; bp = ntp.nodes["Principled BSDF"]
tc = ntp.nodes.new("ShaderNodeTexCoord"); sep = ntp.nodes.new("ShaderNodeSeparateXYZ"); ntp.links.new(tc.outputs["Object"], sep.inputs[0])
def raya(eje, paso, grosor, color):
    m1 = ntp.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = 1 / paso; ntp.links.new(sep.outputs[eje], m1.inputs[0])
    fr = ntp.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'; ntp.links.new(m1.outputs[0], fr.inputs[0])
    lt = ntp.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = grosor / paso; ntp.links.new(fr.outputs[0], lt.inputs[0])
    return lt
mixa = ntp.nodes.new("ShaderNodeMix"); mixa.data_type = 'RGBA'; mixa.inputs["A"].default_value = (0.93, 0.92, 0.88, 1); mixa.inputs["B"].default_value = (0.55, 0.7, 0.9, 1)
ntp.links.new(raya(1, 0.008, 0.0005, None).outputs[0], mixa.inputs["Factor"])
mixb = ntp.nodes.new("ShaderNodeMix"); mixb.data_type = 'RGBA'; mixb.inputs["B"].default_value = (0.85, 0.35, 0.35, 1); ntp.links.new(mixa.outputs["Result"], mixb.inputs["A"])
mg = ntp.nodes.new("ShaderNodeMath"); mg.operation = 'COMPARE'; mg.inputs[1].default_value = -0.07; mg.inputs[2].default_value = 0.0005; ntp.links.new(sep.outputs[0], mg.inputs[0])
ntp.links.new(mg.outputs[0], mixb.inputs["Factor"]); ntp.links.new(mixb.outputs["Result"], bp.inputs["Base Color"]); bp.inputs["Roughness"].default_value = 0.8
pasta = bpy.data.materials.new("pasta"); pasta.use_nodes = True; pasta.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.25, 0.12, 1)
caja("pasta", (0.215, 0.285, 0.003), (0.06, 0.04, 0.0015), pasta, 0.0015)
hojas = caja("hojas", (0.205, 0.275, 0.007), (0.06, 0.04, 0.0065), papel, 0.001)
# la pluma sobre el cuaderno, un poco girada
P = pluma.hacer((0.0, 0.12, 0.85)); P["raiz"].location.x = -0.15; P["raiz"].location.y = -0.2; P["raiz"].rotation_euler.z = math.radians(90)
bpy.context.view_layer.update()
R = P["raiz"].matrix_world; L = P["raiz"].matrix_world.inverted()
# recalcular hoyos con la pluma ya colocada
P["hoyo_tapa"] = R @ Vector((0, 0, -0.0162)); P["hoyo_cuerpo"] = R @ Vector((-0.0039, 0, 0.07)); eje = (R.to_3x3() @ Vector((0, 0, 1))).normalized()
# utilería de librería (borrosa atrás)
for pref, pal, loc, rz in [(["desk_lamp_arm_01", "desk_lamp"], ["lamp"], (-0.35, 0.42, 0.0), 0.6), (["potted_plant_02", "potted_plant_01"], ["potted"], (0.42, 0.45, 0.0), 0),
                           (["book_encyclopedia_set_01", "books"], ["book"], (0.1, 0.5, 0.0), 0.1)]:
    try:
        r, nv = modelo(pref, pal); r.location = loc; r.rotation_euler = (0, 0, rz)
    except BaseException as e: print("UTILERIA FALLÓ", pref, e)

# aire estilizado (estilo Stupy Doo): tubitos azul claro que brillan
aire = bpy.data.materials.new("aire"); aire.use_nodes = True; na = aire.node_tree; na.nodes.clear()
oa = na.nodes.new("ShaderNodeOutputMaterial"); ea = na.nodes.new("ShaderNodeEmission"); ea.inputs[0].default_value = (0.25, 0.7, 1.0, 1); ea.inputs[1].default_value = 2.2
tr = na.nodes.new("ShaderNodeBsdfTransparent"); mx = na.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.6
na.links.new(tr.outputs[0], mx.inputs[1]); na.links.new(ea.outputs[0], mx.inputs[2]); na.links.new(mx.outputs[0], oa.inputs[0])
def _bez(pts, t):
    # curva suave (Catmull-Rom) por los puntos de control
    n = len(pts) - 1; f = min(n - 1e-6, t * n); k = int(f); u = f - k
    p0 = pts[max(0, k - 1)]; p1 = pts[k]; p2 = pts[k + 1]; p3 = pts[min(n, k + 2)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
aire_m = bpy.data.materials.new("aire_viento"); aire_m.use_nodes = True; _n = aire_m.node_tree.nodes; _l = aire_m.node_tree.links
_n.remove(_n["Principled BSDF"]); _e = _n.new("ShaderNodeEmission"); _e.inputs["Color"].default_value = (0.75, 0.92, 1.0, 1); _e.inputs["Strength"].default_value = 2.0
_t = _n.new("ShaderNodeBsdfTransparent"); _m = _n.new("ShaderNodeMixShader"); _lw = _n.new("ShaderNodeLayerWeight"); _lw.inputs["Blend"].default_value = 0.35
_l.new(_lw.outputs["Facing"], _m.inputs[0]); _l.new(_e.outputs[0], _m.inputs[1]); _l.new(_t.outputs[0], _m.inputs[2]); _l.new(_m.outputs[0], _n["Material Output"].inputs["Surface"])
def linea_aire(puntos, grosor=0.0005, giro=0.0015, vueltas=1.5, fase=0.0, punta=True):
    """Cinta de viento estilizada: remolino suave alrededor del camino, gruesa al centro, fina en las puntas, con cabeza de flecha al final."""
    N = 60; cam = [_bez(puntos, k / N) for k in range(N + 1)]
    cu = bpy.data.curves.new("aire", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = grosor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(N)
    for k, c in enumerate(cam):
        t = k / N; d = (cam[min(N, k + 1)] - cam[max(0, k - 1)]).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a)
        ang = fase + vueltas * 2 * math.pi * t; amp = giro * math.sin(math.pi * t)
        q = c + (a * math.cos(ang) + b * math.sin(ang)) * amp
        sp.points[k].co = (q.x, q.y, q.z, 1); sp.points[k].radius = (math.sin(math.pi * min(1, t * 1.25)) ** 0.7) * (1 - 0.55 * t) + 0.05
    o = bpy.data.objects.new("aire", cu); sc.collection.objects.link(o); o.data.materials.append(aire_m); objs = [o]
    if punta:
        d = (cam[-1] - cam[-4]).normalized(); h = grosor * 7
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=grosor * 3.2, radius2=0, depth=h, location=cam[-1] + d * h / 2)
        cn = bpy.context.object; cn.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cn.data.materials.append(aire_m); objs.append(cn)
    return objs
lado = Vector((-eje.y, eje.x, 0)).normalized(); arriba = Vector((0, 0, 1))
HT, HC = P["hoyo_tapa"], P["hoyo_cuerpo"]
aire_tapa = sum([linea_aire([HT + eje * 0.006 + lado * dy * 0.2, HT - eje * 0.002, HT - eje * 0.014 + lado * dy * 0.5 + arriba * dz, HT - eje * 0.03 + lado * dy + arriba * dz * 2, HT - eje * 0.045 + lado * dy * 1.5 + arriba * dz * 2.5], 0.0007, 0.0018, 1.5, f)
                 for dy, dz, f in [(0.0, 0.003, 0.0), (0.006, 0.001, 2.1), (-0.006, 0.0018, 4.2)]], [])
aire_cuerpo = sum([linea_aire([HC + arriba * 0.026 + lado * dy + eje * dx, HC + arriba * 0.014 + lado * dy * 0.55 + eje * dx * 0.55, HC + arriba * 0.006 + lado * dy * 0.15, HC + arriba * 0.0022], 0.0006, 0.0014, 1.2, f)
                   for dy, dx, f in ((0.0, -0.007, 0.0), (0.006, 0.002, 1.6), (-0.006, 0.003, 3.2), (0.002, 0.008, 4.8))], [])
fl_m = bpy.data.materials.new("flecha"); fl_m.use_nodes = True; bf = fl_m.node_tree.nodes["Principled BSDF"]
bf.inputs["Base Color"].default_value = (0.25, 0.85, 0.15, 1); bf.inputs["Roughness"].default_value = 0.4; bf.inputs["Emission Color"].default_value = (0.25, 0.85, 0.15, 1); bf.inputs["Emission Strength"].default_value = 1.0
li_m = bpy.data.materials.new("contorno"); li_m.use_nodes = True; _n = li_m.node_tree.nodes; _l = li_m.node_tree.links
_n.remove(_n["Principled BSDF"]); _em = _n.new("ShaderNodeEmission"); _em.inputs["Color"].default_value = (0, 0, 0, 1)
_tr = _n.new("ShaderNodeBsdfTransparent"); _mx = _n.new("ShaderNodeMixShader"); _geo = _n.new("ShaderNodeNewGeometry")
_l.new(_geo.outputs["Backfacing"], _mx.inputs[0]); _l.new(_em.outputs[0], _mx.inputs[1]); _l.new(_tr.outputs[0], _mx.inputs[2])
_l.new(_mx.outputs[0], _n["Material Output"].inputs["Surface"])   # Cycles no respeta backface culling: la cara trasera del casco es transparente
def flecha(punta, desde, r=0.0018):
    d = (punta - desde); largo = d.length; d.normalize(); cab = min(0.012, largo * 0.4)
    q = d.to_track_quat('Z', 'Y')
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=largo - cab, location=desde + d * (largo - cab) / 2); a = bpy.context.object; a.rotation_euler = q.to_euler()
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r * 2.6, radius2=0, depth=cab, location=punta - d * cab / 2); b = bpy.context.object; b.rotation_euler = q.to_euler()
    for o in (a, b):
        o.data.materials.append(fl_m); o.data.materials.append(li_m)
        md = o.modifiers.new("hull", "SOLIDIFY"); md.thickness = 0.0006; md.use_flip_normals = True; md.material_offset = 1; md.offset = 1
        bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth()
    return [a, b]
fl_tapa = flecha(HT - eje * 0.004 + lado * 0.004 + arriba * 0.004, HT - eje * 0.03 + lado * 0.03 + arriba * 0.03)
fl_cuerpo = flecha(HC + lado * 0.002 + arriba * 0.004, HC + lado * 0.035 + arriba * 0.03 - eje * 0.01)
def mostrar(*grupos):
    for o in aire_tapa + aire_cuerpo + fl_tapa + fl_cuerpo: o.hide_render = True
    for g in grupos:
        for o in g: o.hide_render = False

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.clip_start = 0.001
foco = bpy.data.objects.new("foco", None); sc.collection.objects.link(foco); cam.data.dof.use_dof = True; cam.data.dof.focus_object = foco
CP = (HT + P["raiz"].matrix_world @ Vector((0, 0, 0.135))) / 2   # centro de la pluma
FIJAS_T = [("pluma1_tapa", [fl_tapa], CP + Vector((0.03, -0.13, 0.36)), CP + Vector((0.008, -0.01, 0)), CP, 50, 16),
           ("pluma2_aire", [aire_tapa], HT + Vector((0.09, -0.08, 0.06)), HT + Vector((0, -0.012, 0.002)), HT, 45, 16),
           ("pluma3_costado", [aire_cuerpo, fl_cuerpo], HC + Vector((0.09, -0.07, 0.08)), HC + Vector((0, 0, 0.008)), HC, 45, 16),
           ("pluma4_escritorio", [], Vector((-0.05, -0.62, 0.36)), Vector((-0.04, -0.02, 0.02)), CP, 30, 16)]
SOLO = [x for x in os.environ.get("SOLO", "").split(",") if x]
for nombre, grupos, pos, mira, enfoque, lente, fst in FIJAS_T:
    if SOLO and nombre not in SOLO: continue
    mostrar(*grupos); cam.data.lens = lente; cam.data.dof.aperture_fstop = fst; foco.location = enfoque
    cam.location = pos; cam.rotation_euler = (mira - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, nombre + ".png"); bpy.ops.render.render(write_still=True)
json.dump(USADOS, open(os.path.join(OUT, "assets_usados.json"), "w"), indent=1)
print("ASSETS", USADOS)
