# El mismo personaje 3D con varias direcciones de arte. Uso: estilos.py T.blend A,B,C,D
import bpy, sys, math, numpy as np, cv2, os
from mathutils import Vector as V
def ss(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def kuwa(im, r):   # pincel: cada zona toma el color de su cuadrante más parejo
    f = im.astype(np.float32); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); k = (r + 1, r + 1); best = None; out = f.copy()
    for ax in (0, r):
        for ay in (0, r):
            m = cv2.blur(f, k, anchor=(ax, ay)); mg = cv2.blur(g, k, anchor=(ax, ay)); va = cv2.blur(g * g, k, anchor=(ax, ay)) - mg * mg
            if best is None: best, out = va, m
            else: c = va < best; best = np.where(c, va, best); out = np.where(c[..., None], m, out)
    return np.clip(out, 0, 255).astype(np.uint8)
def tonos(im, n, sat, con=1.):   # colores planos por escalones de luz
    L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); l = np.clip((L[..., 0] / 255 - .5) * con + .5, 0, 1); e = l * n; b = np.floor(e); fr = e - b; l = (b + ss(fr, .38, .62)) / n; L[..., 0] = l * 255; L[..., 1:] = 128 + (L[..., 1:] - 128) * sat; return cv2.cvtColor(np.clip(L, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
def tinta(im, s, fz):   # trazos de pluma donde el dibujo cambia de oscuro a claro
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; d = cv2.GaussianBlur(g, (0, 0), s) - .985 * cv2.GaussianBlur(g, (0, 0), s * 1.7); return np.clip(1 + np.tanh((d - .002) * fz), 0, 1)
def arma(nom):
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); s = bpy.context.scene; o = next(x for x in bpy.data.objects if x.type == 'MESH'); me = o.data
    for x in list(bpy.data.objects):
        if x != o: bpy.data.objects.remove(x)
    P = np.array([v.co[:] for v in me.vertices]); lo, hi = P.min(0), P.max(0); h = hi[2] - lo[2]; z = (P[:, 2] - lo[2]) / h; cx = (lo[0] + hi[0]) / 2
    C = dict(A=(1.16, 1.16, .92), B=(1.46, 1.48, .74), C=(1.24, 1.22, .86), D=(1.10, 1.12, .94))[nom]
    # proporciones: cabeza, puños y piernas
    n0 = np.array((cx, 0, 0)); kc = ss(z, .815, .87) * (np.abs(P[:, 0] - cx) < .16 * h); hd = P[(z > .87)]; c0 = np.array((cx, hd[:, 1].mean(), lo[2] + .83 * h)); Q = P + (P - c0) * ((C[0] - 1) * kc)[:, None]
    for sg in (-1, 1):
        q = sg * (P[:, 0] - cx) / h; kf = ss(q, .175, .215) * (1 - ss(z, .455, .56)) * ss(z, .27, .30); w = kf > .9; c1 = np.array((P[w, 0].mean() - sg * .012 * h, P[w, 1].mean(), P[w, 2].mean() + .05 * h)); Q = Q + (P - c1) * ((C[1] - 1) * kf)[:, None]
    corte = .40; zq = (Q[:, 2] - lo[2]) / h; baja = np.where(zq < corte, zq * (C[2] - 1), corte * (C[2] - 1)); kl = 1 - ss(np.abs(P[:, 0] - cx) / h, .20, .24) * (z > .25); Q[:, 2] += np.where(kl > .5, baja, corte * (C[2] - 1)) * h
    if nom == "B": t = ss(z, .55, .74) * (1 - ss(z, .84, .90)); Q[:, 0] = cx + (Q[:, 0] - cx) * (1 + .13 * t); Q[:, 1] *= 1 + .12 * t
    me.vertices.foreach_set("co", Q.astype(np.float32).ravel()); me.update(); lo, hi = Q.min(0), Q.max(0); H = hi[2] - lo[2]
    m = me.materials[0]; nt = m.node_tree; T = [n for n in nt.nodes if n.type == 'TEX_IMAGE']; os.makedirs("est", exist_ok=True)
    for k, n in enumerate(T):
        im = n.image; W_, H_ = im.size; a = np.array(im.pixels[:], np.float32).reshape(H_, W_, -1)[::-1, :, :3][..., ::-1]; a = np.clip(a * 255, 0, 255).astype(np.uint8).copy()
        a = np.clip(255 * (a / 255.) ** dict(A=.66, B=.66, C=.84, D=.86)[nom], 0, 255).astype(np.uint8)
        if nom == "A": e = tonos(cv2.bilateralFilter(cv2.bilateralFilter(a, 9, 45, 7), 9, 45, 7), 6, 1.42, 1.10); e = (e * (.10 + .90 * tinta(a, 1.5 * W_ / 928, 38))[..., None]).astype(np.uint8)
        elif nom == "B": e = tonos(cv2.edgePreservingFilter(a, flags=1, sigma_s=22, sigma_r=.32), 8, 1.45, 1.06); e = (e * (.42 + .58 * tinta(a, 2.0 * W_ / 928, 26))[..., None]).astype(np.uint8)
        elif nom == "C": e = tonos(kuwa(kuwa(a, max(2, int(3 * W_ / 928))), max(2, int(2 * W_ / 928))), 14, 1.22, 1.06)
        else: e = tonos(cv2.edgePreservingFilter(a, flags=1, sigma_s=10, sigma_r=.18), 24, .92, 1.22)
        p = f"/tmp/k3/est/{nom}{k}.png"; cv2.imwrite(p, e); n.image = bpy.data.images.load(p)
    r = next(n for n in nt.nodes if n.type == 'VALTORGB').color_ramp
    while len(r.elements) > 2: r.elements.remove(r.elements[-1])
    RA = dict(A=[(.0, (.34, .30, .62)), (.20, (.34, .30, .62)), (.23, (1, .97, .92)), (.80, (1, .97, .92)), (.84, (1.28, 1.2, 1.05))], B=[(.0, (.50, .32, .56)), (.16, (.50, .32, .56)), (.26, (1.02, .98, .95)), (.85, (1.16, 1.10, 1.0))], C=[(.0, (.30, .34, .50)), (.12, (.34, .36, .50)), (.42, (1.04, .95, .84)), (.9, (1.18, 1.06, .90))], D=[(.0, (.10, .10, .22)), (.10, (.13, .12, .24)), (.45, (.95, .84, .70)), (.95, (1.5, 1.3, 1.0))])[nom]
    r.interpolation = 'EASE' if nom in "CD" else 'LINEAR'; r.elements[0].position, r.elements[0].color = RA[0][0], (*RA[0][1], 1); r.elements[1].position, r.elements[1].color = RA[-1][0], (*RA[-1][1], 1)
    for p_, c_ in RA[1:-1]: r.elements.new(p_).color = (*c_, 1)
    # borde de luz de color, propio de cada estilo
    ml = next(n for n in nt.nodes if n.type == 'EMISSION'); src = ml.inputs[0].links[0].from_socket; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .30; ge = nt.nodes.new('ShaderNodeNewGeometry'); dt = nt.nodes.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = V((.80, .25, .55)).normalized(); nt.links.new(ge.outputs['Normal'], dt.inputs[0]); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(lw.outputs['Facing'], mu.inputs[0]); nt.links.new(dt.outputs['Value'], mu.inputs[1]); rr = nt.nodes.new('ShaderNodeValToRGB'); a_, b_ = dict(A=(.40, .43), B=(.38, .46), C=(.36, .62), D=(.25, .62))[nom]; rr.color_ramp.elements[0].position = a_; rr.color_ramp.elements[1].position = b_; nt.links.new(mu.outputs[0], rr.inputs[0]); mr = nt.nodes.new('ShaderNodeMix'); mr.data_type = 'RGBA'; mr.inputs[7].default_value = dict(A=(.10, .85, 1.0, 1), B=(1, .62, .20, 1), C=(.95, .80, .55, 1), D=(1.0, .16, .10, 1))[nom]; nt.links.new(rr.outputs[0], mr.inputs[0]); nt.links.new(src, mr.inputs[6]); nt.links.new(mr.outputs[2], ml.inputs[0])
    g = dict(A=.0062, B=.0050, C=0, D=0)[nom]
    if g:
        k = bpy.data.materials.new("tinta"); k.use_nodes = True; k.node_tree.nodes.clear(); e = k.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.008, .006, .016, 1); q = k.node_tree.nodes.new('ShaderNodeOutputMaterial'); k.node_tree.links.new(e.outputs[0], q.inputs[0]); k.use_backface_culling = True; me.materials.append(k); sm = o.modifiers.new("t", 'SOLIDIFY'); sm.thickness = g * H; sm.offset = 1; sm.use_flip_normals = True; sm.use_rim = False; sm.material_offset = 1
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 16; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.02, .02, .03, 1)
    su = bpy.data.objects.new("s", bpy.data.lights.new("s", 'SUN')); su.data.energy = 3.3; su.data.angle = .02; s.collection.objects.link(su); su.rotation_euler = [math.radians(x) for x in dict(A=(50, 0, -46), B=(48, 0, -36), C=(46, 0, -40), D=(38, 0, -72))[nom]]
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; s.render.resolution_x, s.render.resolution_y = 540, 960; R = []
    for a, zz in ((22, 0), (24, 1)):
        ga = math.radians(a - 90); t = V((cx, 0, lo[2] + (.50 if not zz else 1 - .13 * C[0]) * H)); D = (2.35 if not zz else .86 * C[0] ** .6) * H; cam.data.lens = 58 if not zz else 62; cam.location = t + V((math.cos(ga) * D, math.sin(ga) * D, (-.26 if not zz else -.05) * D * (.6 if not zz else 1))); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.rotation_euler.rotate_axis('Z', math.radians(-4 if nom != "C" else 0)); s.render.filepath = f"/tmp/k3/est/_{nom}{zz}.png"; bpy.ops.render.render(write_still=True)
for n in sys.argv[2].split(","): arma(n); print("LISTO", n, flush=True)
