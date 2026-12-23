# Une la cara dibujada con el resto del cuerpo: sin corte de color, pelo continuo y orejas reales. Uso: unida.py T.blend dibujo.png salida
import bpy, bmesh, sys, math, numpy as np, cv2
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
exec(open('/tmp/k3/estilos.py').read().split("def arma")[0])
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); s = bpy.context.scene; o = next(x for x in bpy.data.objects if x.type == 'MESH'); me = o.data
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
bm = bmesh.new(); bm.from_mesh(me); zs = [v.co.z for v in bm.verts]; z0, h = min(zs), max(zs) - min(zs); cx = (min(v.co.x for v in bm.verts) + max(v.co.x for v in bm.verts)) / 2
ed = [e for e in bm.edges if all((v.co.z - z0) / h > .82 and abs(v.co.x - cx) < .13 * h for v in e.verts)]; bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, use_grid_fill=True)
hv = [v for v in bm.verts if (v.co.z - z0) / h > .84 and abs(v.co.x - cx) < .12 * h]
for _ in range(2): bmesh.ops.smooth_vert(bm, verts=hv, factor=.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.normal_update(); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); n = len(me.vertices); print("verts", n)
P = np.array([v.co[:] for v in me.vertices]); N = np.array([v.normal[:] for v in me.vertices]); z = (P[:, 2] - z0) / h; X = (P[:, 0] - cx) / h
py = np.zeros(n * 3, np.float32); me.attributes["py"].data.foreach_get("vector", py); py = py.reshape(-1, 3); E = np.array([e.vertices[:] for e in me.edges])
# ---- dibujo: fuera la luz gris pegada en los cachetes, y estilo cómic
I = cv2.imread(sys.argv[2])[:, :, :3]; H_, W_ = I.shape[:2]; yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); Zp = (891 - yy) / 859; Xp = (xx - 415.5) / 859
L = cv2.cvtColor(I, cv2.COLOR_BGR2LAB).astype(np.float32); cr = np.hypot(L[..., 1] - 128, L[..., 2] - 128); sk = (cr > 22) & (L[..., 0] > 70) & (Zp > .82); ab = np.median(L[sk][:, 1:], 0); ls = np.percentile(L[sk][:, 0], 45)
ojo = (np.abs(np.abs(Xp) - .0245) < .0135) & (np.abs(Zp - .9190) < .0075); gr = ss(24 - cr, 0, 12) * ss(L[..., 0], 48, 78) * (Zp > .70) * (np.abs(Xp) < .30) * (1 - ojo); gr = cv2.GaussianBlur(gr.astype(np.float32), (0, 0), 1.6)[..., None]
L[..., 1:] = L[..., 1:] * (1 - gr) + ab * gr; L[..., :1] = L[..., :1] * (1 - gr) + np.minimum(L[..., :1], ls * .92) * gr; I2 = cv2.cvtColor(np.clip(L, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
G = 4; I2 = cv2.resize(I2, None, fx=G, fy=G, interpolation=cv2.INTER_CUBIC)   # más resolución antes de entintar: bordes limpios
def comic(a, esc, base=None):
    a = np.clip(255 * (a / 255.) ** .66, 0, 255).astype(np.uint8); e = a
    for _ in range(3): e = cv2.bilateralFilter(e, 11, 38, 6 * max(1, esc / 2))
    e = tonos(e, 6, 1.42, 1.10); q = cv2.cvtColor(e, cv2.COLOR_BGR2LAB).astype(np.float32); c_ = ss(q[..., 1] - 128, 3, 8) * (1 - ss(q[..., 1] - 128, 42, 52)) * ss(q[..., 0], 40, 80); q[..., 2] = q[..., 2] + c_ * np.maximum(0, 6 + (q[..., 1] - 128) * 1.55 - (q[..., 2] - 128)); q[..., 0] += 12 * c_; e = cv2.cvtColor(np.clip(q, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR); return (e * (.10 + .90 * tinta(a, 1.35 * esc, 38))[..., None]).astype(np.uint8)
C = comic(I2, G); cv2.imwrite("est/U_dibujo.png", C)
nt = me.materials[0].node_tree; T = [q for q in nt.nodes if q.type == 'TEX_IMAGE']; ta = next(q for q in T if q.image.size[0] != W_); im = ta.image; w1, h1 = im.size; A = np.array(im.pixels[:], np.float32).reshape(h1, w1, -1)[::-1, :, :3][..., ::-1]; A = comic(np.clip(A * 255, 0, 255).astype(np.uint8).copy(), w1 / 928); cv2.imwrite("est/U_ia.png", A)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); UV = np.zeros((n, 2)); UV[lv] = uv
def sm(im_, u, v):
    k = -len(u) % 256; q = [np.pad(np.asarray(x, np.float32), (0, k), mode='edge').reshape(256, -1) for x in (u * im_.shape[1], (1 - v) * im_.shape[0])]
    return cv2.remap(im_, q[0], q[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)[:len(u), ::-1] / 255.
Cp = lin(sm(cv2.GaussianBlur(C, (0, 0), 5), py[:, 0], py[:, 1])); Ca = lin(sm(cv2.GaussianBlur(A, (0, 0), 3), UV[:, 0], UV[:, 1])); ori = sm(I2, py[:, 0], py[:, 1])
# ---- peso del dibujo: en la cabeza solo donde de verdad mira al frente
hd = ss(z, .835, .855) * (np.abs(X) < .10); vis = py[:, 2]; W = vis * (1 - hd) + hd * (vis > .02) * ss(-N[:, 1], .22, .62) * (1 - ss(np.abs(X), .044, .056) * (z < .985))
def suaviza(f, k):
    for _ in range(k): a = f.copy(); c = np.ones(n); np.add.at(a, E[:, 0], f[E[:, 1]]); np.add.at(a, E[:, 1], f[E[:, 0]]); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1); f = a / (c if f.ndim == 1 else c[:, None])
    return f
W = suaviza(W, 3); Wm = W * W * (3 - 2 * W)
Lp = sp = None; d = coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); deg = np.asarray(d.sum(1)).ravel()
def extiende(val, fijo):   # lleva un valor de los bordes hacia adentro, sin saltos
    Ld = diags(deg) - d + diags(np.where(fijo, 1e4, 1e-6)); b = val * np.where(fijo, 1e4, 0)[:, None]; return np.stack([spsolve(Ld.tocsc(), b[:, i]) for i in range(3)], 1)
lum = ori @ (.3, .59, .11); piel = (ori[:, 0] > ori[:, 2] * 1.35) & (lum > .16)
cabeza = z > .84
S = extiende(Cp, (W > .55) & piel & (lum > .22) & (np.abs(X) > .028) | (~cabeza) & (W > .7) & piel)   # piel del rostro que sigue hacia los lados
S = .45 * S + .55 * np.median(Cp[(W > .8) & piel & (z > .87) & (z < .955) & (lum > .25)], 0) * (.93 - .16 * ss(np.abs(X), .03, .075) * (1 - ss(z, .87, .90)))[:, None]
pelo = np.median(Cp[(W > .8) & (z > .965)], 0); D = extiende(Cp - Ca, (W > .5) & (W < .97)); D = np.clip(D, -.35, .35)
an = np.degrees(np.arctan2(np.abs(P[:, 0] - cx), -(P[:, 1] - np.median(P[cabeza, 1])))); zh = np.interp(an, (0, 35, 55, 75, 88, 100, 125, 180), (.962, .955, .946, .930, .926, .922, .905, .897)); pl = ss(z, 0, 1) * 0 + ss(z - zh, -.0035, .0035)
lado = S * (1 - pl[:, None]) + pelo * pl[:, None]; hm = suaviza(ss(z, .842, .866) * (np.abs(X) < .085), 4)
AT = lambda nom, v: me.attributes.new(nom, 'FLOAT_VECTOR', 'POINT').data.foreach_set("vector", np.asarray(v, np.float32).ravel())
AT("lado", lado); AT("dif", D); AT("mz", np.stack([Wm, hm, 0 * hm], 1))
# ---- material cómic
def mat(nombre, plano=None):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); K = t.links; N_ = lambda q: t.nodes.new(q)
    def at(nm): q = N_('ShaderNodeAttribute'); q.attribute_name = nm; return q.outputs['Vector']
    def mez(f, a, b, tipo='MIX'): q = N_('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = tipo; [K.new(x, q.inputs[i]) if hasattr(x, 'links') else setattr(q.inputs[i], 'default_value', x) for i, x in ((0, f), (6, a), (7, b))]; return q.outputs[2]
    if plano is None:
        sx = N_('ShaderNodeSeparateXYZ'); K.new(at("mz"), sx.inputs[0]); t1 = N_('ShaderNodeTexImage'); t1.image = bpy.data.images.load("/tmp/k3/est/U_ia.png"); t2 = N_('ShaderNodeTexImage'); t2.image = bpy.data.images.load("/tmp/k3/est/U_dibujo.png"); K.new(at("py"), t2.inputs[0]); uvn = N_('ShaderNodeUVMap'); K.new(uvn.outputs[0], t1.inputs[0])
        ad = N_('ShaderNodeVectorMath'); ad.operation = 'ADD'; K.new(t1.outputs[0], ad.inputs[0]); K.new(at("dif"), ad.inputs[1]); mxm = N_('ShaderNodeVectorMath'); mxm.operation = 'MAXIMUM'; mxm.inputs[1].default_value = (.004, .003, .006); K.new(ad.outputs[0], mxm.inputs[0]); col = mez(sx.outputs[0], mez(sx.outputs[1], mxm.outputs[0], at("lado")), t2.outputs[0])
    else: col = plano
    df = N_('ShaderNodeBsdfDiffuse'); sr = N_('ShaderNodeShaderToRGB'); K.new(df.outputs[0], sr.inputs[0]); r = N_('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = .19, (.46, .34, .52, 1); e[1].position, e[1].color = .235, (1, .98, .92, 1); K.new(sr.outputs[0], r.inputs[0]); q = e.new(.80); q.color = (1, .98, .92, 1); q = e.new(.85); q.color = (1.24, 1.17, 1.04, 1); c2 = mez(1., col, r.outputs[0], 'MULTIPLY')
    lw = N_('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .30; ge = N_('ShaderNodeNewGeometry'); dt = N_('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = V((.80, .25, .55)).normalized(); K.new(ge.outputs['Normal'], dt.inputs[0]); mu = N_('ShaderNodeMath'); mu.operation = 'MULTIPLY'; K.new(lw.outputs['Facing'], mu.inputs[0]); K.new(dt.outputs['Value'], mu.inputs[1]); rr = N_('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position = .40; rr.color_ramp.elements[1].position = .43; K.new(mu.outputs[0], rr.inputs[0])
    em = N_('ShaderNodeEmission'); K.new(mez(rr.outputs[0], c2, (.10, .85, 1., 1)), em.inputs[0]); ou = N_('ShaderNodeOutputMaterial'); K.new(em.outputs[0], ou.inputs[0]); return m
me.materials.clear(); me.materials.append(mat("comic"))
k = bpy.data.materials.new("tinta"); k.use_nodes = True; k.node_tree.nodes.clear(); e = k.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.008, .006, .016, 1); q = k.node_tree.nodes.new('ShaderNodeOutputMaterial'); k.node_tree.links.new(e.outputs[0], q.inputs[0]); k.use_backface_culling = True
# ---- orejas (malla CC0 de MakeHuman) del color de la piel de ahí
O = np.load('oreja.npz'); Vo, Fo = O['V'], O['F']; co = (Vo.min(0) + Vo.max(0)) / 2; eo = .038 * h / (Vo[:, 2].max() - Vo[:, 2].min()); piezas = [o]
from mathutils.bvhtree import BVHTree
bv = BVHTree.FromPolygons(P.tolist(), [tuple(p.vertices) for p in me.polygons]); yc = np.median(P[(z > .88) & (z < .94) & (np.abs(X) < .08), 1])
for sg in (-1, 1):
    zc = z0 + .906 * h; r = bv.ray_cast(V((cx + sg * .3 * h, yc + .004 * h, zc)), V((-sg, 0, 0))); xs = r[0].x; Q = (Vo - co) * eo * (1.25, 1.1, 1); Q[:, 0] *= sg; g = math.radians(sg * -16); Q = np.stack([Q[:, 0] * math.cos(g) - Q[:, 1] * math.sin(g), Q[:, 0] * math.sin(g) + Q[:, 1] * math.cos(g), Q[:, 2]], 1); Q += (xs + sg * .0022 * h, yc + .004 * h, zc); Fs = [list(dict.fromkeys(f if sg > 0 else f[::-1])) for f in Fo.tolist()]
    mo = bpy.data.meshes.new("oreja"); mo.from_pydata(Q.tolist(), [], Fs); mo.update(); mo.polygons.foreach_set("use_smooth", [True] * len(mo.polygons)); oo = bpy.data.objects.new("oreja", mo); s.collection.objects.link(oo); j = np.argmin(((P - Q.mean(0)) ** 2).sum(1)); mo.materials.append(mat("oreja", (*(S[j] * .92).tolist(), 1))); u = oo.modifiers.new("s", 'SUBSURF'); u.levels = u.render_levels = 2; piezas.append(oo); print("oreja", sg, S[j])
for p in piezas: p.data.materials.append(k); q = p.modifiers.new("t", 'SOLIDIFY'); q.thickness = (.0055 if p == o else .0030) * h; q.offset = 1; q.use_flip_normals = True; q.use_rim = False; q.material_offset = 1
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[3] + ".blend")
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 24; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.02, .02, .03, 1)
su = bpy.data.objects.new("s", bpy.data.lights.new("s", 'SUN')); su.data.energy = 3.3; su.data.angle = .02; s.collection.objects.link(su); su.rotation_euler = (math.radians(50), 0, math.radians(-46)); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; s.render.resolution_x, s.render.resolution_y = 540, 960
V_ = [(22, 0), (0, 1), (26, 1), (55, 1), (-40, 1)] if len(sys.argv) < 5 else [(-48 * math.cos(2 * math.pi * k / 48), 1) for k in range(25)]
for i, (a, zz) in enumerate(V_):
    ga = math.radians(a - 90); t = V((cx, 0, z0 + (.50 if not zz else .885) * h)); D_ = (2.35 if not zz else .80) * h; cam.data.lens = 58 if not zz else 64; cam.location = t + V((math.cos(ga) * D_, math.sin(ga) * D_, -.10 * D_ if not zz else .0)); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f"/tmp/k3/est/{'_U' if len(sys.argv) < 5 else 'GI'}{i}.png"; bpy.ops.render.render(write_still=True)
