"""Del modelo de IA + dibujo de frente + retratos con gestos -> personaje cómic listo para actor.py
   python3 armar_personaje.py nombre   (carpeta personajes/<nombre>: modelo.glb, dibujo.png, ficha.json, retrato_<gesto>.png)
   ficha.json: {"alto": m, "piso": 0, "cara": [x0, y0, x1, y1] recuadro de la cara en el dibujo, "p": {puntos}}; los puntos van en pixeles del dibujo y aquí se pasan a fracción.
   Salida: modelo.blend (cuerpo con material cómic), cara_<gesto>.png, huesos.json"""
import bpy, bmesh, sys, math, json, os, numpy as np, cv2
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
AQ = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(os.environ.get("PERSONAJES", os.path.join(AQ, "personajes")), sys.argv[1]); F = json.load(open(f"{D}/ficha.json")); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); rng = np.random.default_rng(3)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def tinta(a, esc=1., k=26):
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; g = cv2.GaussianBlur(g, (0, 0), .8 * esc); d = cv2.GaussianBlur(g, (0, 0), 1.1 * esc) - .97 * cv2.GaussianBlur(g, (0, 0), 3.2 * esc); return np.clip(1 + np.tanh(k * (d + .000) * 1.0) * (d < 0), .12, 1)
def comic(a, esc, kt=1.):
    if F.get("acabado") == "plano":   # el dibujo ya viene en color plano: solo se limpia el grano
        for _ in range(3): a = cv2.bilateralFilter(a, 7, 20, 2.2 * max(1, esc / 2))
        return a
    """colores planos con tinta, sin perder los rasgos"""
    e = a
    for _ in range(3): e = cv2.bilateralFilter(e, 9, 30, 4 * max(1, esc / 2))
    q = cv2.cvtColor(e, cv2.COLOR_BGR2LAB).astype(np.float32); n = 7; l = q[..., 0] / 255 * n; f = l - np.floor(l); q[..., 0] = (np.floor(l) + ss(f, .36, .64)) / n * 255 * .7 + q[..., 0] * .3; q[..., 0] = np.clip((q[..., 0] - 118) * 1.10 + 124, 0, 255); q[..., 1:] = 128 + (q[..., 1:] - 128) * 1.16; e = cv2.cvtColor(np.clip(q, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return (e * (1 - kt + kt * tinta(a, 1.15 * esc, 30))[..., None]).astype(np.uint8)
# ---------- malla limpia
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{D}/modelo.glb"); s = bpy.context.scene; o = next(x for x in bpy.data.objects if x.type == 'MESH'); M = o.matrix_world.copy(); o.parent = None; o.matrix_world = M
for x in bpy.data.objects: x.select_set(x == o)
bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
zs = [v.co.z for v in bm.verts]; H = max(zs) - min(zs)
if "piso" not in F or F["piso"] == "auto":   # tarima inventada: rebanadas de abajo mucho más anchas que el cuerpo
    Q_ = np.array([v.co[:] for v in bm.verts]); k_ = (Q_[:, 2] - min(zs)) / H; F["piso"] = 0
    for b_ in np.arange(.0, .12, .002):
        q_ = Q_[(k_ >= b_) & (k_ < b_ + .004)]
        if len(q_) and (np.ptp(q_[:, 0]) > .95 * H or np.ptp(q_[:, 1]) > .60 * H): F["piso"] = b_ + .005
    print("tarima", F["piso"])
if F["piso"] > 0: z = min(zs) + F["piso"] * H; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < z], context='VERTS')
vis, sueltas = set(), []
for v in bm.verts:
    if v in vis: continue
    st, comp = [v], []; vis.add(v)
    while st:
        a = st.pop(); comp.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in vis: vis.add(b); st.append(b)
    sueltas.append(comp)
tot = len(bm.verts); bmesh.ops.delete(bm, geom=[v for c in sueltas if len(c) < tot * .004 for v in c], context='VERTS'); print("piezas", len(sueltas))
for _ in range(2): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.normal_update(); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); n = len(me.vertices)
P = np.zeros(n * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); N = np.array([v.normal[:] for v in me.vertices]); lo, hi = P.min(0), P.max(0); h = hi[2] - lo[2]; E = np.array([e.vertices[:] for e in me.edges]); print("verts", n, "medidas", (hi - lo) / h)
# ---------- dibujo: silueta y correspondencia con el modelo
I = cv2.imread(f"{D}/dibujo.png")[:, :, :3]; H_, W_ = I.shape[:2]; bg = np.median(np.concatenate([I[:H_ // 2, :14].reshape(-1, 3), I[:H_ // 2, -14:].reshape(-1, 3)]), 0); dif = np.linalg.norm(cv2.cvtColor(I, cv2.COLOR_BGR2LAB).astype(np.float32) - cv2.cvtColor(np.uint8([[bg]]), cv2.COLOR_BGR2LAB).astype(np.float32), axis=2)
lis = np.abs(I[:, :6].astype(int) - bg).max() < 4   # fondo ya liso (limpiado antes): la silueta es exacta
if lis: m = (np.abs(I.astype(int) - bg).max(2) > 9).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = cv2.drawContours(np.zeros_like(m), [max(cs, key=cv2.contourArea)], -1, 1, -1); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5)))
else: mk = np.full((H_, W_), cv2.GC_PR_BGD, np.uint8); mk[dif > 26] = cv2.GC_PR_FGD; mk[:8] = mk[-6:] = cv2.GC_BGD; mk[:, :8] = mk[:, -8:] = cv2.GC_BGD; cv2.grabCut(I.copy(), mk, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); m = ((mk == 1) | (mk == 3)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5)))
nl, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8); ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
if "caja" in F: x0, x1, y0, y1 = F["caja"]
esz = (y1 - y0) / h; cx3 = (lo[0] + hi[0]) / 2; print("dibujo", x0, x1, y0, y1, "aspecto dibujo %.3f modelo %.3f" % ((x1 - x0) / (y1 - y0), (hi[0] - lo[0]) / h)); cv2.imwrite(f"{D}/_silueta.jpg", I * m[..., None])
px = x0 + (P[:, 0] - lo[0]) / (hi[0] - lo[0]) * (x1 - x0); py = y1 - (P[:, 2] - lo[2]) * esz
# ajuste fino por alturas: la silueta del dibujo y la del modelo se alinean fila por fila (la cabeza no se corre)
bv = BVHTree.FromPolygons(P.tolist(), [tuple(p.vertices) for p in me.polygons]); fil = np.linspace(y0 + 3, y1 - 4, 90); dx = np.zeros(90)
for i, y in enumerate(fil):
    f = m[int(y)]; c_ = int((x0 + x1) / 2); z3 = lo[2] + (y1 - y) / esz; b_ = np.abs(P[:, 2] - z3) < .006 * h
    if y < y0 + (y1 - y0) * .17 and b_.sum() > 8: xx = np.where(f)[0]; dx[i] = (xx.min() + xx.max()) / 2 - (px[b_].min() + px[b_].max()) / 2 if len(xx) else 0
dx = np.convolve(np.pad(dx, 3, mode='edge'), np.ones(7) / 7, 'valid'); print("corrimiento cabeza px", dx[:14].round(1)); px = px + np.interp(py, fil, dx)
u, v = px / W_, 1 - py / H_; me2 = cv2.erode(m, np.ones((5, 5))); d = np.zeros(n, np.float32)
for i in np.where(N[:, 1] < -.15)[0]:
    if me2[min(H_ - 1, max(0, int(py[i]))), min(W_ - 1, max(0, int(px[i])))] and bv.ray_cast(V(P[i]) + V((0, -.004 * h, 0)), V((0, -1, 0)))[0] is None: d[i] = min(1, (-N[i, 1] - .15) / .40)
zc_ = (y1 - F['p']['menton']) / (y1 - y0) - .03; cab_ = (P[:, 2] - lo[2]) / h > zc_; d[cab_] = np.minimum(d[cab_], np.clip((-N[cab_, 1] - .40) / .28, 0, 1))   # en la cabeza el dibujo solo cubre lo que mira al frente
def suaviza(f, k):
    for _ in range(k): a = f.copy(); c = np.ones(n); np.add.at(a, E[:, 0], f[E[:, 1]]); np.add.at(a, E[:, 1], f[E[:, 0]]); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1); f = a / (c if f.ndim == 1 else c[:, None])
    return f
Wm = suaviza(d, 3); Wm = np.minimum(Wm, d * 1.6 + .02); Wm = Wm * Wm * (3 - 2 * Wm)
# ---------- texturas cómic
G = 3; C = comic(cv2.resize(I, None, fx=G, fy=G, interpolation=cv2.INTER_CUBIC), G); cv2.imwrite(f"{D}/_cuerpo.jpg", C, [1, 93])
mt = me.materials[0]; tex = [q for q in mt.node_tree.nodes if q.type == 'TEX_IMAGE']; tex = next((q for q in tex if any(l.to_socket.name == 'Base Color' for l in q.outputs[0].links)), tex[0]); im = tex.image; w1, h1 = im.size; A = (np.array(im.pixels[:], np.float32).reshape(h1, w1, -1)[::-1, :, :3][..., ::-1] * 255).clip(0, 255).astype(np.uint8)
if w1 > 2048: A = cv2.resize(A, (2048, 2048), interpolation=cv2.INTER_AREA)
A = comic(A.copy(), 2., .15); cv2.imwrite(f"{D}/_ia.jpg", A, [1, 93])
uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); UV = np.zeros((n, 2)); UV[lv] = uv
def sm(im_, u, v):
    k = -len(u) % 256; q = [np.pad(np.asarray(x, np.float32), (0, k), mode='edge').reshape(256, -1) for x in (u * im_.shape[1], (1 - v) * im_.shape[0])]; return cv2.remap(im_, q[0], q[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)[:len(u), ::-1] / 255.
Cp = lin(sm(cv2.GaussianBlur(C, (0, 0), 6), u, v)); Ca = lin(sm(cv2.GaussianBlur(A, (0, 0), 3), UV[:, 0], UV[:, 1]))
# el color de lados y espalda se iguala al del dibujo y la diferencia se va apagando por la superficie (sin costura)
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu
Ad = coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); deg = np.asarray(Ad.sum(1)).ravel(); fijo = (Wm > .45) & (Wm < .98); lon = np.median(np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)); apaga = (lon / (F.get("alcance", .10) * h)) ** 2 * 3
X = splu((diags(deg) - Ad + diags(np.where(fijo, 1e3, apaga))).tocsc()); lg = np.log((Cp + .015) / (Ca + .015)); Df = np.stack([X.solve(lg[:, i] * np.where(fijo, 1e3, 0)) for i in range(3)], 1); lu_ = Df @ np.array((.3, .59, .11)); gan = np.exp(np.clip(lu_, -.8, .7)[:, None] + np.clip(Df - lu_[:, None], -.30, .30))
AT = lambda nom, q: me.attributes.new(nom, 'FLOAT_VECTOR', 'POINT').data.foreach_set("vector", np.asarray(q, np.float32).ravel())
AT("py", np.stack([u, v, Wm], 1)); AT("gan", gan)
# lados y espalda en color plano por vértice (limpio, sin manchas de la textura de IA): mediana de vecinos y alisado
q = np.clip(Ca * gan, 0, 1); ve = [[] for _ in range(n)]
if F.get("acabado") == "plano":   # tela y piel de lados y espalda con el mismo color liso del dibujo
    fr = Wm > .9; ro = lambda c: (c[:, 0] > 4 * c[:, 1] + .02) & (c[:, 0] > .06); pi_ = lambda c: (c[:, 0] < 4 * c[:, 1]) & (c[:, 0] > 1.35 * c[:, 1]) & (c[:, 0] > .16)
    for fn, f_ in ((ro, .92), (pi_, .75)):
        a, b = fr & fn(Cp), fn(q)
        if a.sum() > 200: q[b] = q[b] * (1 - f_) + np.median(Cp[a], 0) * f_; print("color liso", np.median(Cp[a], 0).round(3), int(b.sum()))
idx = np.argsort(E.ravel(), kind='stable'); vv = E.ravel()[idx]; ot = E[:, ::-1].ravel()[idx]; ini = np.searchsorted(vv, np.arange(n)); K_ = 7; nb = np.arange(n)[:, None].repeat(K_, 1)
for c_ in range(K_ - 1): p_ = ini + c_; ok = (p_ < len(vv)); ok[ok] = vv[p_[ok]] == np.arange(n)[ok]; nb[ok, c_ + 1] = ot[p_[ok]]
for _ in range(3): q = np.median(q[nb], 1)
if F.get("acabado") == "plano":   # rayas y manchas oscuras de la textura de IA (cintura, rodillas, codos): se rellenan con el color de alrededor
    al_ = (P[:, 2] - lo[2]) / h; zona = (al_ > (y1 - F['p']['tobillo_i'][1]) / (y1 - y0) + F.get("calceta", .035)) & ~cab_; pal = [np.median(Cp[(Wm > .9) & zona & fn(Cp)], 0) for fn in (ro, pi_)]
    zo_ = (y1 - (F['cara'][1] + .52 * (F['cara'][3] - F['cara'][1]))) / (y1 - y0); quij = cab_ & (al_ < zo_) & (P[:, 1] < np.median(P[cab_, 1])); zona |= quij   # quijada: sin barba inventada
    lej = np.min([np.abs(np.log((q + .02) / (p_ + .02))).max(1) for p_ in pal], 0); malo = zona & (lej > .38); mb = suaviza(malo.astype(float), 2) > .12; malo = zona & mb & ~((lej < .12)); xc = np.median(P[cab_, 0]); hom_ = (y1 - F['p']['hombro_i'][1]) / (y1 - y0); verde = (q[:, 1] > q[:, 0] * .22) & (np.max(q, 1) < .30) & (np.abs(P[:, 0] - xc) > np.abs(P[cab_, 0] - xc).max() * F.get("cuello_ancho", .62)) & (al_ > hom_ - .02) & (al_ < zc_ + .02); q[verde] = pal[0]; malo &= ~verde; print("verde corrido", int(verde.sum())); bien = ~malo
    Xs = splu((diags(deg) - Ad + diags(np.where(bien, 1e3, 1e-6))).tocsc()); q = np.stack([Xs.solve(q[:, i] * np.where(bien, 1e3, 0)) for i in range(3)], 1).clip(0, 1); print("manchas rellenas", int(malo.sum()))
AT("plano", suaviza(q, 1))
# ---------- cara: retrato grande puesto justo encima de la cara del dibujo; un archivo por gesto
fx0, fy0, fx1, fy1 = F["cara"]; TAM = 1024; esc = TAM / (fx1 - fx0); AL = int((fy1 - fy0) * esc); base = cv2.resize(I[fy0:fy1, fx0:fx1], (TAM, AL), interpolation=cv2.INTER_CUBIC); yy, xx = np.mgrid[0:AL, 0:TAM]; ova = np.hypot((xx - TAM / 2) / (TAM * .5), (yy - AL / 2) / (AL * .5)); ova = (1 - ss(ova, .72, .96))[..., None]
gestos = {f[8:-4]: cv2.imread(f"{D}/{f}")[:, :, :3] for f in sorted(os.listdir(D)) if f.startswith("retrato_")}; Mt = None; M0_ = None
def alinea(R, ref, M0=None):
    sf = cv2.SIFT_create(6000); k1, d1 = sf.detectAndCompute(cv2.cvtColor(R, cv2.COLOR_BGR2GRAY), None); k2, d2 = sf.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None); g = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < .82 * b.distance]; T, inl = cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in g]), np.float32([k2[a.trainIdx].pt for a in g]), ransacReprojThreshold=9); print("  alineación: coincidencias", len(g), "buenas", int(inl.sum()), "escala %.3f" % np.hypot(*T[0, :2])); return T
if gestos:
    if "normal" not in gestos: gestos["normal"] = base.copy()
    ym_ = (F["p"]["menton"] - fy0) / (fy1 - fy0); ova = ova * (1 - ss(yy / AL, ym_ + .07, ym_ + .13))[..., None]   # el retrato solo manda en la cara, no en la ropa
    if "alinear" in F: a_ = F["alinear"]; Mt = cv2.estimateAffinePartial2D(np.float32(a_["retrato"]), np.float32([[(x - fx0) * esc, (y - fy0) * esc] for x, y in a_["dibujo"]]))[0]
    else:   # el retrato sale del mismo recuadro: casi no se mueve; se afina solo si la medida es confiable
        Mt = np.float64([[TAM / gestos["normal"].shape[1], 0, 0], [0, AL / gestos["normal"].shape[0], 0]])
        try:
            q = alinea(gestos["normal"], base)
            if abs(np.hypot(*q[0, :2]) / Mt[0, 0] - 1) < .45 and abs(q[1, 0]) < .03: Mt = q
            else: print("  se deja directo", q.round(2).tolist())
        except Exception as e: print("  sin afinar", e)
    for g, R in gestos.items():
        T = Mt if g == "normal" else np.float64([[TAM / R.shape[1], 0, 0], [0, AL / R.shape[0], 0]])
        if g != "normal":
            try:
                q = alinea(R, base)
                if abs(np.hypot(*q[0, :2]) / T[0, 0] - 1) < .13 and np.abs(q[:, 2]).max() < 90 and abs(q[1, 0]) < .03: T = q
                else: print("  directo", g, q.round(2).tolist())
            except Exception as e: print("  sin afinar", g, e)
        Y = cv2.warpAffine(R, T, (TAM, AL), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); a = cv2.cvtColor(Y, cv2.COLOR_BGR2LAB).astype(np.float32); b = cv2.cvtColor(base, cv2.COLOR_BGR2LAB).astype(np.float32); z_ = ova[..., 0] > .3; a += (np.median(b[z_], 0) - np.median(a[z_], 0)) * .8; Y = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR); K = comic((Y * ova + base * (1 - ova)).astype(np.uint8), 2.2); cv2.imwrite(f"{D}/cara_{g}.jpg", K, [1, 92])
else: cv2.imwrite(f"{D}/cara_normal.jpg", comic(base, 2.2), [1, 92])
# ---------- material
def mat(nombre):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); K = t.links; N_ = lambda q: t.nodes.new(q)
    def at(nm): q = N_('ShaderNodeAttribute'); q.attribute_name = nm; return q.outputs['Vector']
    def mez(f, a, b, tipo='MIX'): q = N_('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = tipo; q.clamp_result = False; [K.new(x, q.inputs[i]) if hasattr(x, 'links') else setattr(q.inputs[i], 'default_value', x) for i, x in ((0, f), (6, a), (7, b))]; return q.outputs[2]
    def mate(op, a, b): q = N_('ShaderNodeMath'); q.operation = op; [K.new(x, q.inputs[i]) if hasattr(x, 'links') else setattr(q.inputs[i], 'default_value', x) for i, x in ((0, a), (1, b))]; return q.outputs[0]
    def img(f, nm): q = N_('ShaderNodeTexImage'); q.image = bpy.data.images.load(f); q.name = nm; return q
    sx = N_('ShaderNodeSeparateXYZ'); pv = at("py"); K.new(pv, sx.inputs[0]); t2 = img(f"{D}/_cuerpo.jpg", "cuerpo"); K.new(pv, t2.inputs[0])
    mp = N_('ShaderNodeMapping'); K.new(pv, mp.inputs[0]); a_, b_ = fx0 / W_, 1 - fy1 / H_; sx_, sy_ = W_ / (fx1 - fx0), H_ / (fy1 - fy0); mp.inputs['Scale'].default_value = (sx_, sy_, 1); mp.inputs['Location'].default_value = (-a_ * sx_, -b_ * sy_, 0); t3 = img(f"{D}/cara_normal.jpg", "dibujo"); t3.extension = 'CLIP'; K.new(mp.outputs[0], t3.inputs[0])
    frente = mez(t3.outputs[1], t2.outputs[0], t3.outputs[0]); lados = at("plano"); col = mez(sx.outputs[2], lados, frente)
    df = N_('ShaderNodeBsdfDiffuse'); sr = N_('ShaderNodeShaderToRGB'); K.new(df.outputs[0], sr.inputs[0]); lu = N_('ShaderNodeSeparateColor'); lu.mode = 'HSV'; K.new(sr.outputs[0], lu.inputs[0]); r = N_('ShaderNodeValToRGB'); r.name = "sombra"; e = r.color_ramp.elements; e[0].position, e[0].color = .17, (.42, .33, .55, 1); e[1].position, e[1].color = .21, (.98, .95, .92, 1); q = e.new(.80); q.color = (1, .98, .94, 1); q = e.new(.84); q.color = (1.2, 1.15, 1.05, 1); K.new(lu.outputs[2], r.inputs[0])
    # el color de la luz tiñe (noche azul, puerta cálida): color/valor
    dv = N_('ShaderNodeVectorMath'); dv.operation = 'DIVIDE'; K.new(sr.outputs[0], dv.inputs[0]); mxv = mate('MAXIMUM', lu.outputs[2], .001); cb = N_('ShaderNodeCombineXYZ'); [K.new(mxv, cb.inputs[i]) for i in range(3)]; K.new(cb.outputs[0], dv.inputs[1]); tin = mez(.75, (1, 1, 1, 1), dv.outputs[0]); c2 = mez(1., mez(1., col, r.outputs[0], 'MULTIPLY'), tin, 'MULTIPLY')
    lw = N_('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .30; ge = N_('ShaderNodeNewGeometry'); dt = N_('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.name = "borde_dir"; dt.inputs[1].default_value = V((.80, .25, .55)).normalized(); K.new(ge.outputs['Normal'], dt.inputs[0]); rr = N_('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position = .42; rr.color_ramp.elements[1].position = .45; K.new(mate('MULTIPLY', lw.outputs['Facing'], dt.outputs['Value']), rr.inputs[0]); co = N_('ShaderNodeRGB'); co.name = "borde_col"; co.outputs[0].default_value = (.10, .85, 1., 1)
    gl = N_('ShaderNodeRGB'); gl.name = "ambiente"; gl.outputs[0].default_value = (1, 1, 1, 1); em = N_('ShaderNodeEmission'); K.new(mez(1., mez(rr.outputs[0], c2, co.outputs[0]), gl.outputs[0], 'MULTIPLY'), em.inputs[0]); ou = N_('ShaderNodeOutputMaterial'); K.new(em.outputs[0], ou.inputs[0]); return m
me.materials.clear(); me.materials.append(mat("comic_" + sys.argv[1])); k = bpy.data.materials.new("tinta"); k.use_nodes = True; k.node_tree.nodes.clear(); e = k.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.008, .006, .016, 1); q = k.node_tree.nodes.new('ShaderNodeOutputMaterial'); k.node_tree.links.new(e.outputs[0], q.inputs[0]); k.use_backface_culling = True; me.materials.append(k); q = o.modifiers.new("t", 'SOLIDIFY'); q.thickness = .0045 * h; q.offset = 1; q.use_flip_normals = True; q.use_rim = False; q.material_offset = 1
o.name = "cuerpo_" + sys.argv[1]; me.name = o.name; bpy.data.batch_remove([x for x in bpy.data.images if x.users == 0]); [im_.pack() for im_ in bpy.data.images if im_.filepath]; bpy.data.orphans_purge() if hasattr(bpy.data, "orphans_purge") else None; bpy.ops.wm.save_as_mainfile(filepath=f"{D}/modelo.blend", compress=True)
cxp = np.interp(0, [0], [0]); X = lambda x, y: [float(((x - np.interp(y, fil, dx) - x0) / (x1 - x0) * (hi[0] - lo[0]) + lo[0] - cx3) / h), float((y1 - y) / (y1 - y0))]
p = {k_: X(*v_) if isinstance(v_, list) else float((y1 - v_) / (y1 - y0)) for k_, v_ in F["p"].items()}; json.dump({"alto": F["alto"], "p": p}, open(f"{D}/huesos.json", "w"), indent=1); print("LISTO", sys.argv[1], os.path.getsize(f"{D}/modelo.blend") // 1024, "KB")
