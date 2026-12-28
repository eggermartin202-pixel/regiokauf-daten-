"""Alpenpanorama: Höhenfeld mit Erosion, Schnee, Wald und Dunst; Rundumbild Dämmerung und Nacht."""
from common import *
from numpy.fft import fft2, ifft2
which = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 4096
S, N = 26000.0, 1250
def field():
    f = f'{PREV}/hf.npy'
    if os.path.exists(f): return np.load(f)
    ax = np.linspace(-S / 2, S / 2, N); X, Y = np.meshgrid(ax, ax, indexing='ij'); P = np.c_[X.ravel(), Y.ravel(), np.zeros(N * N)] / 5200
    w = np.c_[fbm(P * 1.3 + 3, 3), fbm(P * 1.3 + 31, 3), np.zeros(N * N)]; Q = P + w * .38
    a, s, prev, n, q = 1., 0, 1., 0, Q * 1.05 + 5
    for k in range(8): r = (1 - np.abs(noise(q + k * 7.7)) * 1.9).clip(0, 1) ** 2; s = s + a * r * prev; prev = (r * 1.6).clip(0, 1); n += a; a *= .52; q = q * 2.07
    H = (s / n).reshape(N, N); R = np.hypot(X, Y); an = np.arctan2(X, -Y)          # 0 = Blickrichtung talwärts (-y)
    amp = 750 + 3050 * sst(2200, 8200, R); H = H * amp
    vy = np.where(-Y > 0, 1, 0); val = np.exp(-((X + 700 * np.sin(Y / 2600)) / (900 + .16 * np.abs(Y))) ** 2) * sst(-600, 2500, -Y); H = H * (1 - .86 * val) - 900 * val * sst(300, 5000, -Y)
    H -= 350 + 700 * sst(300, 3500, R) * sst(1.9, .8, np.abs(an))
    H += 1500 * sst(300, 3800, Y) * np.exp(-(X / 5200) ** 2)      # Hang hinter dem Spieler
    for it in range(110):   # thermische Erosion
        for ax_ in (0, 1):
            d = np.diff(H, axis=ax_); m = np.sign(d) * np.maximum(np.abs(d) - S / N * .86, 0) * .24
            if ax_ == 0: H[:-1] += m; H[1:] -= m
            else: H[:, :-1] += m; H[:, 1:] -= m
    H += 26 * ridge(P * 26, 4).reshape(N, N) * sst(700, 2200, R); near = sst(1500, 500, R); H = H * (1 - near) + near * (-260 + .22 * np.minimum(Y, 600)); np.save(f, H); return H
H = field(); s = reset(); ax = np.linspace(-S / 2, S / 2, N); X, Y = np.meshgrid(ax, ax, indexing='ij'); V = np.c_[X.ravel(), Y.ravel(), H.ravel()]
i = np.arange(N * N).reshape(N, N); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
me = bpy.data.meshes.new('t'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); o = link(bpy.data.objects.new('t', me)); smooth(o)
night = which == 'nacht'
sun_dir = Vector((-180, -520, 78)).normalized() if not night else Vector((220, -480, 260)).normalized()   # Spiel (x, y, z) -> Blender (x, -z, y)
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nd, ln = nt.nodes, nt.links; b = nd['Principled BSDF']; out = nd['Material Output']
def node(t, **k):
    n = nd.new(t)
    for a, v in k.items(): setattr(n, a, v)
    return n
def math_(op, a, b_=None, c=None):
    n = node('ShaderNodeMath', operation=op)
    for i_, v in enumerate((a, b_, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i_].default_value = v
        else: ln.new(v, n.inputs[i_])
    return n.outputs[0]
def rng(v, a, b_, c=0., d=1.):
    n = node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); ln.new(v, n.inputs[0]); [setattr(n.inputs[k + 1], 'default_value', q) for k, q in enumerate((a, b_, c, d))]; return n.outputs[0]
def mixc(f, a, b_):
    n = node('ShaderNodeMix', data_type='RGBA'); ln.new(f, n.inputs[0])
    for k, v in ((6, a), (7, b_)):
        if isinstance(v, tuple): n.inputs[k].default_value = (*v, 1)
        else: ln.new(v, n.inputs[k])
    return n.outputs[2]
def nz(scale, det=8, rough=.6, st=None):
    t = node('ShaderNodeTexCoord'); v = t.outputs['Object']
    if st: mp = node('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; ln.new(v, mp.inputs[0]); v = mp.outputs[0]
    n = node('ShaderNodeTexNoise'); ln.new(v, n.inputs['Vector']); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; return n.outputs[0]
geo = node('ShaderNodeNewGeometry'); sp = node('ShaderNodeSeparateXYZ'); ln.new(geo.outputs['True Normal'], sp.inputs[0]); ps = node('ShaderNodeSeparateXYZ'); ln.new(geo.outputs['Position'], ps.inputs[0])
n1, n2 = nz(.004, 10), nz(.02, 6); strat = nz(.012, 6, .55, (1, 1, 5))
slope = math_('ADD', sp.outputs[2], math_('MULTIPLY', math_('SUBTRACT', n1, .5), .55)); snow = rng(slope, .50, .66); rock = mixc(strat, (.045, .043, .046), (.21, .195, .185))
treeh = math_('ADD', ps.outputs[2], math_('MULTIPLY', math_('SUBTRACT', n1, .5), 700)); forest = math_('MULTIPLY', rng(treeh, 60, -260), rng(math_('ADD', nz(.0045, 4), math_('MULTIPLY', n2, .25)), .52, .62)); 
c = mixc(snow, rock, (.86, .88, .93)); vor = node('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = .045; tc = node('ShaderNodeTexCoord'); ln.new(tc.outputs['Object'], vor.inputs['Vector']); tr = mixc(rng(vor.outputs[0], .15, .6), (.012, .020, .016), (.07, .085, .085)); c = mixc(forest, c, tr); ln.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .2
bp = node('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = 45; ln.new(math_('ADD', nz(.012, 10, .65), math_('MULTIPLY', nz(.05, 6), .35)), bp.inputs['Height']); ln.new(bp.outputs[0], b.inputs['Normal'])
# Dunst: mit Entfernung und in Tallagen dichter, zur Sonne hin warm
cd = node('ShaderNodeCameraData'); dist = cd.outputs['View Distance']; low = rng(ps.outputs[2], 500, -900, 1.0, 3.4); fg = math_('SUBTRACT', 1, math_('EXPONENT', math_('MULTIPLY', math_('MULTIPLY', dist, low), -1 / 21000)))
vd = node('ShaderNodeVectorMath', operation='DOT_PRODUCT'); ln.new(geo.outputs['Incoming'], vd.inputs[0]); vd.inputs[1].default_value = -sun_dir; toward = rng(vd.outputs['Value'], .15, 1.0)
hz = mixc(toward, (.26, .24, .33), (1.05, .56, .27)) if not night else mixc(toward, (.012, .017, .032), (.030, .040, .066)); em = node('ShaderNodeEmission'); ln.new(hz, em.inputs[0]); ms = node('ShaderNodeMixShader'); ln.new(fg, ms.inputs[0]); ln.new(b.outputs[0], ms.inputs[1]); ln.new(em.outputs[0], ms.inputs[2]); ln.new(ms.outputs[0], out.inputs[0]); setmat(o, m)
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.4 if not night else .22; l.color = (1, .60, .32) if not night else (.62, .75, 1); l.angle = .02; lo = link(bpy.data.objects.new('s', l)); lo.rotation_euler = sun_dir.to_track_quat('Z', 'Y').to_euler()
# Himmel
wn = s.world.node_tree; nd, ln = wn.nodes, wn.links; bg = nd['Background']; tcw = nd.new('ShaderNodeTexCoord'); sx = nd.new('ShaderNodeSeparateXYZ'); ln.new(tcw.outputs['Generated'], sx.inputs[0]); ra = nd.new('ShaderNodeValToRGB'); ln.new(sx.outputs[2], ra.inputs[0]); e = ra.color_ramp.elements
stops = ((0, (.98, .52, .25)), (.05, (.90, .47, .26)), (.13, (.60, .38, .33)), (.28, (.27, .25, .34)), (.55, (.10, .125, .22)), (1, (.045, .065, .14))) if not night else ((0, (.026, .032, .054)), (.12, (.015, .021, .040)), (.4, (.006, .009, .020)), (1, (.003, .004, .010)))
while len(e) < len(stops): e.new(.5)
for q, (p_, c_) in zip(e, stops): q.position = p_; q.color = (*c_, 1)
dt = nd.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; ln.new(tcw.outputs['Generated'], dt.inputs[0]); dt.inputs[1].default_value = sun_dir
gl = nd.new('ShaderNodeValToRGB'); ln.new(dt.outputs['Value'], gl.inputs[0]); g = gl.color_ramp.elements; gs = ((0, (.42, .50, .72)), (.55, (.75, .78, .90)), (.90, (1.15, 1.02, .88)), (.985, (1.9, 1.45, 1.0)), (.9985, (4.5, 3.4, 2.1)), (1, (9, 7.5, 5))) if not night else ((0, (.8, .8, .9)), (.9, (1.1, 1.1, 1.1)), (1, (2.2, 2.2, 2.2)))
while len(g) < len(gs): g.new(.5)
for q, (p_, c_) in zip(g, gs): q.position = p_; q.color = (*c_, 1)
mu = nd.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; ln.new(ra.outputs[0], mu.inputs[6]); ln.new(gl.outputs[0], mu.inputs[7])
# Schleierwolken: Projektion auf eine hohe Ebene
dv = nd.new('ShaderNodeVectorMath'); dv.operation = 'DIVIDE'; cb = nd.new('ShaderNodeCombineXYZ'); mxz = nd.new('ShaderNodeMath'); mxz.operation = 'ADD'; mxz.inputs[1].default_value = .06; ln.new(sx.outputs[2], mxz.inputs[0]); [ln.new(mxz.outputs[0], cb.inputs[k]) for k in range(3)]; ln.new(tcw.outputs['Generated'], dv.inputs[0]); ln.new(cb.outputs[0], dv.inputs[1])
mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.32, 1.15, 0); mp.inputs['Rotation'].default_value = (0, 0, .5); ln.new(dv.outputs[0], mp.inputs[0]); cn = nd.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 1.0; cn.inputs['Detail'].default_value = 9; cn.inputs['Roughness'].default_value = .58; cn.inputs['Distortion'].default_value = .5; ln.new(mp.outputs[0], cn.inputs['Vector'])
cr = nd.new('ShaderNodeMapRange'); cr.interpolation_type = 'SMOOTHSTEP'; ln.new(cn.outputs[0], cr.inputs[0]); [setattr(cr.inputs[k + 1], 'default_value', q) for k, q in enumerate((.46, .74, 0, .72))]
cm = nd.new('ShaderNodeMix'); cm.data_type = 'RGBA'; ln.new(cr.outputs[0], cm.inputs[0]); ln.new(mu.outputs[2], cm.inputs[6]); lit = nd.new('ShaderNodeMix'); lit.data_type = 'RGBA'; lr = nd.new('ShaderNodeMapRange'); ln.new(dt.outputs['Value'], lr.inputs[0]); lr.inputs[1].default_value = .1; lr.inputs[2].default_value = 1; ln.new(lr.outputs[0], lit.inputs[0]); a_, b_ = ((.21, .17, .23), (1.35, .62, .30)) if not night else ((.008, .010, .018), (.045, .055, .08)); lit.inputs[6].default_value = (*a_, 1); lit.inputs[7].default_value = (*b_, 1); ln.new(lit.outputs[2], cm.inputs[7]); ln.new(cm.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1
c = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); c.data.type = 'PANO'; c.data.panorama_type = 'EQUIRECTANGULAR'; c.data.clip_end = 1e5; c.data.clip_start = 1; c.location = (0, 0, H[N // 2, N // 2] + 330); c.rotation_euler = (math.pi / 2, 0, math.pi); s.camera = c   # Bildmitte = -y = talwärts
s.render.resolution_x = W; s.render.resolution_y = W // 2; s.cycles.samples = int(sys.argv[3]) if len(sys.argv) > 3 else 20; s.cycles.use_denoising = True; s.cycles.max_bounces = 1; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.filepath = f'{PREV}/pano_{which}.exr'; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(s.render.filepath); a = np.empty(W * (W // 2) * 4, dtype=np.float32); im.pixels.foreach_get(a); a = a.reshape(W // 2, W, 4)[:, :, :3]
if night: a = a * 9
a = a / (1 + np.maximum(a - .8, 0) * .55)       # weiche Schulter
a = np.where(a < .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055); a += np.random.RandomState(1).uniform(-.5, .5, a.shape) / 255
save(a, f'{HERE}/bake/pano_{which}.jpg', 86); print('fertig', os.path.getsize(f'{HERE}/bake/pano_{which}.jpg') // 1024, 'KB')
