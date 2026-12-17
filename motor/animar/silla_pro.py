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
    s = o.modifiers.new("grosor", "SOLIDIFY"); s.thickness = 0.011; s.offset = -1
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
    arriba = [bm.verts.new((*punto(k / n), 0.442)) for k in range(n)]
    abajo = [bm.verts.new((*punto(k / n), 0.398)) for k in range(n)]
    for k in range(n): bm.faces.new((arriba[k], arriba[(k + 1) % n], abajo[(k + 1) % n], abajo[k]))
    me = bpy.data.meshes.new("faldon"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("faldon", me); bpy.context.scene.collection.objects.link(o)
    s = o.modifiers.new("grosor", "SOLIDIFY"); s.thickness = 0.01; s.offset = 1
    d = o.modifiers.new("suave", "SUBSURF"); d.levels = 2; d.render_levels = 2
    return o

def pata(sx, sy):
    top = Vector((sx * 0.19, sy * 0.175 - 0.015, 0.435)); bot = Vector((sx * 0.255, sy * 0.245 - 0.01, 0.0))
    bm = bmesh.new(); anillos = []; n = 16; pasos = 8
    eje = (top - bot).normalized(); ref = Vector((0, 0, 1)) if abs(eje.z) < 0.9 else Vector((1, 0, 0))
    a1 = eje.cross(Vector((sy, -sx, 0)).normalized()).normalized(); a2 = eje.cross(a1).normalized()
    for k in range(pasos + 1):
        t = k / pasos; c = bot.lerp(top, t)
        rA = 0.021 + 0.026 * t ** 2.2; rB = 0.017 + 0.016 * t ** 2.2  # se ensancha arriba, ovalada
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
