# Motor de estilo "cómic 3D" (Zona Historia): cuerpos orgánicos (piezas fundidas con remesh), sombras en 3 tonos y línea negra.
# El borde blanco tipo calcomanía y el fondo 2D se ponen después, en 2D (ver estilo_zh.py).
import bpy, math
from mathutils import Vector as V
GANCHO = None; _m = {}; import os; LINEA = .55 if int(os.environ.get('ESTILO', 2)) == 2 else 1.
def escena(w, h, muestras=16):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; _m.clear()
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = muestras
    if int(os.environ.get('ESTILO', 2)) == 2: s.eevee.shadow_ray_count = int(os.environ.get('RAYOS', 2)); s.eevee.shadow_step_count = 4
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = True
    s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True; s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    return s
def lin(c): return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c)
def hx(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def tono(luz, medio=None, sombra=None, c1=0.10, c2=0.42):
    k = (luz, medio, sombra)
    if k in _m: return _m[k]
    L = hx(luz); M = hx(medio) if medio else tuple(x * .80 for x in L); S = hx(sombra) if sombra else tuple(x * f for x, f in zip(L, (.50, .50, .62)))
    if GANCHO:   # materiales de luz suave (humano.py)
        m = GANCHO(tuple('%02x%02x%02x' % tuple(int(max(0, min(1, x)) * 255) for x in c) for c in (L, M, S)), c1, c2)
        if m: _m[k] = m; return m
    m = bpy.data.materials.new(luz); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    d = t.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1); r = t.nodes.new("ShaderNodeShaderToRGB"); q = t.nodes.new("ShaderNodeValToRGB")
    e = t.nodes.new("ShaderNodeEmission"); o = t.nodes.new("ShaderNodeOutputMaterial"); q.color_ramp.interpolation = 'CONSTANT'
    el = q.color_ramp.elements; el[0].position = 0; el[0].color = (*lin(S), 1); el[1].position = c1; el[1].color = (*lin(M), 1); n = el.new(c2); n.color = (*lin(L), 1)
    t.links.new(d.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], q.inputs[0]); t.links.new(q.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); _m[k] = m; return m
def plano(c, culling=False):
    k = (c, culling)
    if k in _m: return _m[k]
    m = bpy.data.materials.new("p" + c); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(hx(c)), 1)
    o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], o.inputs[0]); m.use_backface_culling = culling; m.use_backface_culling_shadow = True; _m[k] = m; return m
def linea(o, g):
    if g <= 0: return
    g = g * LINEA
    o.data.materials.append(plano("120c14", True)); d = o.modifiers.new("l", 'SOLIDIFY'); d.thickness = g; d.offset = 1; d.use_flip_normals = True; d.use_rim = False; d.material_offset = 1
def eli(c, r, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1, location=c, rotation=rot); o = bpy.context.object; o.scale = r if hasattr(r, '__len__') else (r,) * 3; return [o]
def cap(a, b, ra, rb=None):
    a, b = V(a), V(b); rb = ra if rb is None else rb; d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=ra, radius2=rb, depth=d.length, location=(a + b) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler())
    return [bpy.context.object] + eli(a, ra) + eli(b, rb)
def tubo(pts, rs):
    r = []
    for i in range(len(pts) - 1): r += cap(pts[i], pts[i + 1], rs[i], rs[i + 1])
    return r
FINO = 1.0
def fundir(piezas, mat, vox=0.012, suave=6, g=0.006, padre=None):
    """Une las piezas en UNA malla orgánica."""
    P = [o for p in piezas for o in p]; bpy.ops.object.select_all(action='DESELECT')
    for o in P: o.select_set(True)
    bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.join(); o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    a = o.modifiers.new("r", 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = vox * FINO; a.use_smooth_shade = True
    if suave: b = o.modifiers.new("s", 'SMOOTH'); b.iterations = suave; b.factor = 0.5
    o.data.materials.clear(); o.data.materials.append(mat); linea(o, g); o.parent = padre; return o
def solo(pieza, mat, g=0.0, padre=None):
    for o in pieza:
        o.data.materials.append(mat); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth(); linea(o, g / max(o.scale.x, 1e-6) if g else 0); o.parent = padre
    return pieza
def camara(s, pos, mira, lente=50, giro=0):
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(c); c.location = pos; c.data.lens = lente; q = (V(mira) - V(pos)).to_track_quat('-Z', 'Y')
    c.rotation_euler = q.to_euler(); c.rotation_euler.rotate_axis('Z', math.radians(giro)); s.camera = c; return c
def sol(rot, e=3.0):
    bpy.ops.object.light_add(type='SUN', rotation=[math.radians(x) for x in rot]); bpy.context.object.data.energy = e if int(os.environ.get('ESTILO', 2)) == 1 else e * .92; bpy.context.object.data.angle = 0.02 if int(os.environ.get('ESTILO', 2)) == 1 else float(os.environ.get('SOL', .05))
