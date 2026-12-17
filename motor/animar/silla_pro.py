# Silla monobloc modelada por código con superficies curvas: una sola lámina (frente, asiento, respaldo) con grosor y subdivisión,
# faldón alrededor del asiento y 4 patas ovaladas que se abren. Devuelve un objeto listo para animar.
import bpy, bmesh, math
from mathutils import Vector

def _perfil():
    # (y, z) de lado, de la orilla de abajo del frente a la punta del respaldo (y negativo = frente)
    return [(-0.241, 0.41), (-0.243, 0.425), (-0.238, 0.446), (-0.215, 0.458), (-0.15, 0.452), (-0.06, 0.446), (0.03, 0.443),
            (0.11, 0.446), (0.165, 0.456), (0.198, 0.48), (0.212, 0.52), (0.222, 0.585), (0.235, 0.655), (0.248, 0.72),
            (0.259, 0.775), (0.268, 0.825), (0.274, 0.865), (0.278, 0.9)]

def lamina(nx=15):
    P = _perfil(); bm = bmesh.new(); filas = []
    for j, (y, z) in enumerate(P):
        en_resp = z > 0.5; en_asiento = 0.44 < z < 0.47 and -0.2 < y < 0.17
        hw = 0.232 if not en_resp else 0.222
        fila = []
        for i in range(nx):
            u = -1 + 2 * i / (nx - 1); x = u * hw
            yy = y - (0.045 * u * u if en_resp else 0.0) - (0.012 * u * u * (z - 0.5) / 0.4 if en_resp else 0.0)
            zz = z - (0.011 * (1 - u * u) if en_asiento else 0.0) - (0.06 * u ** 6 if j == len(P) - 1 else 0.02 * u ** 6 if j == len(P) - 2 else 0.0)
            fila.append(bm.verts.new((x, yy, zz)))
        filas.append(fila)
    caras = {}
    for j in range(len(P) - 1):
        for i in range(nx - 1):
            caras[(j, i)] = bm.faces.new((filas[j][i], filas[j][i + 1], filas[j + 1][i + 1], filas[j + 1][i]))
    # hoyo ovalado en el respaldo: quitar caras del centro a la altura de la mano
    jz = [j for j, (y, z) in enumerate(P) if 0.72 <= z <= 0.83]
    for j in range(jz[0], jz[-1]):
        for i in range(nx // 2 - 3, nx // 2 + 3): bmesh.ops.delete(bm, geom=[caras[(j, i)]], context='FACES')
    me = bpy.data.meshes.new("lamina"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("lamina", me); bpy.context.scene.collection.objects.link(o)
    s = o.modifiers.new("grosor", "SOLIDIFY"); s.thickness = 0.016; s.offset = -1
    d = o.modifiers.new("suave", "SUBSURF"); d.levels = 2; d.render_levels = 2
    return o

def faldon():
    # banda alrededor de la orilla del asiento (por debajo), con esquinas redondeadas
    bm = bmesh.new(); n = 48; rx, ry, r = 0.226, 0.214, 0.07
    def punto(t):
        # rectángulo redondeado paramétrico
        a = t * 2 * math.pi; cx, cy = math.cos(a), math.sin(a)
        px = math.copysign(min(abs(cx) * (rx + 0.05), rx), cx); py = math.copysign(min(abs(cy) * (ry + 0.05), ry), cy)
        return px, py - 0.02
    arriba = [bm.verts.new((*punto(k / n), 0.44)) for k in range(n)]
    abajo = [bm.verts.new((*punto(k / n), 0.385)) for k in range(n)]
    for k in range(n): bm.faces.new((arriba[k], arriba[(k + 1) % n], abajo[(k + 1) % n], abajo[k]))
    me = bpy.data.meshes.new("faldon"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("faldon", me); bpy.context.scene.collection.objects.link(o)
    s = o.modifiers.new("grosor", "SOLIDIFY"); s.thickness = 0.014; s.offset = 1
    d = o.modifiers.new("suave", "SUBSURF"); d.levels = 2; d.render_levels = 2
    return o

def pata(sx, sy):
    top = Vector((sx * 0.19, sy * 0.175 - 0.015, 0.435)); bot = Vector((sx * 0.255, sy * 0.245 - 0.01, 0.0))
    bm = bmesh.new(); anillos = []; n = 16; pasos = 8
    eje = (top - bot).normalized(); ref = Vector((0, 0, 1)) if abs(eje.z) < 0.9 else Vector((1, 0, 0))
    a1 = eje.cross(Vector((sy, -sx, 0)).normalized()).normalized(); a2 = eje.cross(a1).normalized()
    for k in range(pasos + 1):
        t = k / pasos; c = bot.lerp(top, t)
        rA = 0.026 + 0.034 * t ** 2.0; rB = 0.02 + 0.02 * t ** 2.0  # se ensancha arriba, ovalada
        anillos.append([bm.verts.new(c + a1 * math.cos(2 * math.pi * i / n) * rA + a2 * math.sin(2 * math.pi * i / n) * rB) for i in range(n)])
    for k in range(pasos):
        for i in range(n): bm.faces.new((anillos[k][i], anillos[k][(i + 1) % n], anillos[k + 1][(i + 1) % n], anillos[k + 1][i]))
    bm.faces.new(list(reversed(anillos[0])))
    me = bpy.data.meshes.new("pata"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("pata", me); bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("suave", "SUBSURF"); d.levels = 2; d.render_levels = 2
    return o

def hacer(material, hull=None):
    partes = [lamina(), faldon()] + [pata(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
    for p in partes:
        bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.context.view_layer.objects.active = p
        for m in list(p.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.object.select_all(action='DESELECT')
    for p in partes: p.select_set(True)
    bpy.context.view_layer.objects.active = partes[0]; bpy.ops.object.join()
    o = bpy.context.object; o.name = "silla"
    o.data.materials.clear(); o.data.materials.append(material)
    for poly in o.data.polygons: poly.use_smooth = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    if hull: hull(o)
    return o


# ================= silla clásica con brazos (monobloc) =================
def _arco(a):  # respaldo en planta: superelipse, a en radianes (-90..90), 0 = atrás al centro
    s, c = math.sin(a), math.cos(a)
    return Vector((0.255 * math.copysign(abs(s) ** 0.8, s), 0.235 * abs(c) ** 0.8, 0))

def _ruta():
    """recorrido en planta de la banda (brazo izq -> respaldo -> brazo der): punto, normal hacia afuera, tipo, ángulo"""
    pts = []
    for k in range(5, 0, -1):
        t = k / 5; pts.append((Vector((-0.258 - 0.008 * t, -0.21 * t, 0)), Vector((-1, 0, 0)), "brazo", -math.pi / 2, t))
    na = 31
    for k in range(na):
        a = -math.pi / 2 + math.pi * k / (na - 1); p = _arco(a)
        e = 1e-3; tng = (_arco(a + e) - _arco(a - e)).normalized(); n = Vector((tng.y, -tng.x, 0))
        if n.dot(p) < 0: n = -n
        pts.append((p, n, "arco", a, 0.0))
    for k in range(1, 6):
        t = k / 5; pts.append((Vector((0.258 + 0.008 * t, -0.21 * t, 0)), Vector((1, 0, 0)), "brazo", math.pi / 2, t))
    return pts

def banda():
    R = _ruta(); M = 10; bm = bmesh.new(); grid = []
    for (p, n, tipo, a, t) in R:
        z0 = 0.445; zt = (0.645 + 0.26 * abs(math.cos(a)) ** 1.6) if tipo == "arco" else 0.645 - 0.02 * t
        col = []
        for v in range(M + 1):
            f = v / M; z = z0 + (zt - z0) * f
            lean = (0.05 * abs(math.cos(a)) + 0.012) * f if tipo == "arco" else 0.0
            col.append(bm.verts.new(p + n * lean + Vector((0, 0, z))))
        # orilla de arriba enrollada hacia afuera (descansabrazos / borde grueso)
        lean_t = (0.05 * abs(math.cos(a)) + 0.012) if tipo == "arco" else 0.0
        for (dn, dz) in ((0.03, 0.009), (0.06, -0.006), (0.07, -0.045)):
            col.append(bm.verts.new(p + n * (lean_t + dn) + Vector((0, 0, zt + dz))))
        grid.append((col, tipo, a, t))
    nv = len(grid[0][0]); caras = {}
    for i in range(len(grid) - 1):
        for v in range(nv - 1):
            caras[(i, v)] = bm.faces.new((grid[i][0][v], grid[i + 1][0][v], grid[i + 1][0][v + 1], grid[i][0][v + 1]))
    borrar = set()
    for i in range(len(grid) - 1):
        col, tipo, a, t = grid[i]; tipo2 = grid[i + 1][1]
        # brazos: solo queda el descansabrazos (lo de abajo queda abierto), salvo junto al respaldo
        if tipo == "brazo" or tipo2 == "brazo":
            tt = max(grid[i][3], grid[i + 1][3])
            if tt > 0.15:
                for v in range(0, M - 2): borrar.add((i, v))
        # ranuras verticales en el respaldo
        am = (grid[i][2] + grid[i + 1][2]) / 2
        if tipo == "arco" and tipo2 == "arco" and abs(am) < math.radians(52):
            j = i - 5
            if j % 3 != 0:
                for v in range(3, M - 1): borrar.add((i, v))
    bmesh.ops.delete(bm, geom=[caras[k] for k in borrar], context='FACES')
    me = bpy.data.meshes.new("banda"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("banda", me); bpy.context.scene.collection.objects.link(o)
    s = o.modifiers.new("grosor", "SOLIDIFY"); s.thickness = 0.014; s.offset = -1
    d = o.modifiers.new("suave", "SUBSURF"); d.levels = 2; d.render_levels = 2
    return o

def asiento():
    def hw(y):
        if y <= 0: return 0.25
        c = min(1.0, (y / 0.235) ** 1.25); s = math.sqrt(max(0.0, 1 - c * c)); return 0.255 * s ** 0.8 - 0.004
    ys = [-0.225 + (0.2 + 0.225) * k / 11 for k in range(12)]; nx = 13; bm = bmesh.new(); filas = []
    for j, y in enumerate(ys):
        h = max(0.06, hw(y)); fila = []
        for i in range(nx):
            u = -1 + 2 * i / (nx - 1)
            fila.append(bm.verts.new((u * h, y, 0.445 - 0.014 * (1 - u * u) * math.sin(math.pi * j / 11))))
        filas.append(fila)
    # orilla del frente enrollada hacia abajo
    for (dy, dz) in ((-0.022, -0.006), (-0.03, -0.03), (-0.026, -0.055)):
        filas.insert(0, [bm.verts.new((v.co.x, ys[0] + dy, 0.445 + dz)) for v in filas[0]]) if False else None
    frente = []
    for (dy, dz) in ((-0.022, -0.006), (-0.03, -0.03), (-0.026, -0.055)):
        frente.append([bm.verts.new((v.co.x * (1.0 + 0.02 * (dz < -0.01)), ys[0] + dy, 0.445 + dz)) for v in filas[0]])
    filas = list(reversed(frente)) + filas
    caras = {}
    for j in range(len(filas) - 1):
        for i in range(nx - 1):
            caras[(j, i)] = bm.faces.new((filas[j][i], filas[j][i + 1], filas[j + 1][i + 1], filas[j + 1][i]))
    # hoyito de drenaje al centro del asiento
    jc = len(filas) // 2; bmesh.ops.delete(bm, geom=[caras[(jc, nx // 2 - 1)]], context='FACES')
    me = bpy.data.meshes.new("asiento"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("asiento", me); bpy.context.scene.collection.objects.link(o)
    s = o.modifiers.new("grosor", "SOLIDIFY"); s.thickness = 0.022; s.offset = -1
    d = o.modifiers.new("suave", "SUBSURF"); d.levels = 2; d.render_levels = 2
    return o

def pata_canal(top, bot, rA0=0.026, rA1=0.05, rB0=0.022, rB1=0.036):
    """pata ancha arriba y angosta abajo, sección en forma de U (canal) como las de plástico inyectado"""
    bm = bmesh.new(); n = 20; pasos = 10; anillos = []
    eje = (top - bot).normalized(); afuera = Vector((top.x, top.y, 0)).normalized()
    a1 = (afuera - eje * afuera.dot(eje)).normalized(); a2 = eje.cross(a1).normalized()
    for k in range(pasos + 1):
        t = k / pasos; c = bot.lerp(top, t); rA = rA0 + (rA1 - rA0) * t ** 1.8; rB = rB0 + (rB1 - rB0) * t ** 1.8
        anillo = []
        for i in range(n):
            ang = 2 * math.pi * i / n; ca, sa = math.cos(ang), math.sin(ang)
            hund = 0.55 if ca < -0.55 and k > 0 else 1.0  # canal: el lado de adentro va hundido
            anillo.append(bm.verts.new(c + a1 * ca * rA * hund + a2 * sa * rB))
        anillos.append(anillo)
    for k in range(pasos):
        for i in range(n): bm.faces.new((anillos[k][i], anillos[k][(i + 1) % n], anillos[k + 1][(i + 1) % n], anillos[k + 1][i]))
    bm.faces.new(list(reversed(anillos[0]))); bm.faces.new(anillos[-1])
    me = bpy.data.meshes.new("pata"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("pata", me); bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("suave", "SUBSURF"); d.levels = 2; d.render_levels = 2
    return o

def plastico(color=(0.86, 0.86, 0.83), nombre="plastico_real"):
    """plástico inyectado: textura fina tipo cáscara de naranja, brillo variable y suciedad en los rincones"""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = 0.38
    b.inputs["Subsurface Weight"].default_value = 0.08; b.inputs["Subsurface Radius"].default_value = (0.02, 0.02, 0.02)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    fino = nt.nodes.new("ShaderNodeTexNoise"); fino.inputs["Scale"].default_value = 900; fino.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], fino.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.002
    nt.links.new(fino.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    grande = nt.nodes.new("ShaderNodeTexNoise"); grande.inputs["Scale"].default_value = 6; nt.links.new(tc.outputs["Object"], grande.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.3; rr.inputs["To Max"].default_value = 0.55
    nt.links.new(grande.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.05
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs["B"].default_value = (*[c * 0.75 for c in color], 1); mix.inputs["A"].default_value = (*color, 1)
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(ao.outputs["AO"], inv.inputs[1]); nt.links.new(inv.outputs[0], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m

def hacer_brazos(material, hull=None):
    partes = [banda(), asiento()]
    for sx in (-1, 1):
        partes.append(pata_canal(Vector((sx * 0.29, -0.19, 0.615)), Vector((sx * 0.29, -0.265, 0.0)), 0.02, 0.034, 0.03, 0.075))
        partes.append(pata_canal(Vector((sx * 0.215, 0.165, 0.45)), Vector((sx * 0.285, 0.28, 0.0)), 0.022, 0.04, 0.03, 0.075))
    for p in partes:
        bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.context.view_layer.objects.active = p
        for m in list(p.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.object.select_all(action='DESELECT')
    for p in partes: p.select_set(True)
    bpy.context.view_layer.objects.active = partes[0]; bpy.ops.object.join()
    o = bpy.context.object; o.name = "silla"
    o.data.materials.clear(); o.data.materials.append(material)
    for poly in o.data.polygons: poly.use_smooth = True
    if hull: hull(o)
    return o
