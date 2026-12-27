"""31 & 33 St. Andrews Close, lower level at true size. Units are feet, read off the supplied plan.
x: front (0) to rear deck (62.7).  y: party wall (0) outwards.  Unit 33 is mirrored and sits 2.1 ft further forward.
Usage: python scene.py ext|plan  out_dir  frames(e.g. 0,40,80 or 0-89)  width  samples
"""
import bpy, sys, os, math, random, json
from mathutils import Vector, Euler
MODE, OUT, FR, WID, SPP = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
PH = os.environ['ASSETS']; random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; COL = S.collection
UNITS = {31: (1, 0.0), 33: (-1, -2.1)}
FT = 3.2808

# ---------- materials ----------
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes['Principled BSDF']
def flat(name, col, rough=.5, metal=0, emit=0, **k):
    m, t, b = nodes(name); c = [((v / 255) / 12.92 if v < 10.3 else (((v / 255) + .055) / 1.055) ** 2.4) for v in bytes.fromhex(col)] + [1]
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    return m
def pbr(name, tex, size, rot=(0, 0, 0), val=1, sat=1, bump=.02, rough=None, tint=None, groove=None, spec=.5):
    m, t, b = nodes(name); N, L = t.nodes, t.links
    g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = [1 / size] * 3; mp.inputs['Rotation'].default_value = rot
    L.new(g.outputs['Position'], mp.inputs['Vector'])
    def im(k, data):
        p = f'{PH}/tex/{tex}_{k}.jpg'
        if not os.path.exists(p): return None
        i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(p, check_existing=True); i.projection = 'BOX'; i.projection_blend = .02
        if data: i.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs[0], i.inputs[0]); return i.outputs[0]
    h = N.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = val; h.inputs['Saturation'].default_value = sat; L.new(im('d', 0), h.inputs['Color']); c = h.outputs[0]
    if tint:
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(c, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); c = x.outputs[2]
    height = im('h', 1)
    if groove:  # vertical or lengthwise board joints: (axis index, width in ft)
        sp = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], sp.inputs[0])
        o = N.new('ShaderNodeMath'); o.operation = 'ADD'; L.new(sp.outputs[groove[0]], o.inputs[0]); o.inputs[1].default_value = 200
        if groove[0] != 2 and len(groove) > 2: L.new(sp.outputs[groove[2]], o.inputs[1]); 
        d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; L.new(o.outputs[0], d.inputs[0]); d.inputs[1].default_value = groove[1]
        fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(d.outputs[0], fr.inputs[0]); lt = N.new('ShaderNodeMath'); lt.operation = 'GREATER_THAN'; L.new(fr.outputs[0], lt.inputs[0]); lt.inputs[1].default_value = .07
        fl = N.new('ShaderNodeMath'); fl.operation = 'FLOOR'; L.new(d.outputs[0], fl.inputs[0]); wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '1D'; L.new(fl.outputs[0], wn.inputs['W'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .72; mr.inputs[4].default_value = 1.12; L.new(wn.outputs[0], mr.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(mr.outputs[0], mu.inputs[0]); L.new(lt.outputs[0], mu.inputs[1])
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(c, x.inputs[6]); L.new(mu.outputs[0], x.inputs[7]); c = x.outputs[2]; height = lt.outputs[0]
    L.new(c, b.inputs['Base Color']); r = im('r', 1)
    if rough is not None: b.inputs['Roughness'].default_value = rough
    elif r: L.new(r, b.inputs['Roughness'])
    if height and bump:
        bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = bump; bp.inputs['Strength'].default_value = .8; L.new(height, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value = spec; return m
def glass():
    m = bpy.data.materials.new('glass'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes, t.links
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.93, .955, .95, 1); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0
    f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.5; mx = N.new('ShaderNodeMixShader'); L.new(f.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
def cloth(name, col, scale=60):
    m = flat(name, col, .95); t = m.node_tree; b = t.nodes['Principled BSDF']; tc = t.nodes.new('ShaderNodeTexCoord'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .02; bp.inputs['Strength'].default_value = .5
    t.links.new(tc.outputs['Object'], n.inputs[0]); t.links.new(n.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); b.inputs['Sheen Weight'].default_value = .3; return m
R90 = math.pi / 2
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
M = dict(
    white=flat('white', 'efece6', .7), ceil=flat('ceil', 'f3f1ec', .9), cap=flat('cap', '1c1d1f', .8), black=flat('black', '17181a', .38, .5), trim=flat('trim', 'f4f2ee', .45),
    floor=pbr('floor', 'laminate_floor_02', 6.5, sat=.85, val=1.25, bump=.004, spec=.4), wood=pbr('wood', 'oak_veneer_01', 4, val=.95, sat=.9, groove=(0, .42, 1), bump=.03, rough=.55),
    soffit=pbr('soffit', 'oak_veneer_01', 4, (0, 0, R90), val=.9, sat=.95, groove=(1, .42), bump=.02, rough=.5), siding=pbr('siding', 'exterior_wall_cladding_03', 5.6, val=1.55, sat=.35, bump=.05),
    brick=pbr('brick', 'exterior_wall_cladding_02', 6, val=.42, sat=.18, bump=.03), deck=pbr('deck', 'walnut_veneer', 5, (0, 0, R90), val=.62, sat=.55, bump=.006, rough=.6), conc=pbr('conc', 'white_plaster_02', 9, val=1.1, sat=.4, bump=.01),
    grass=pbr('grass', 'leafy_grass', 9, val=.62, sat=1.05, bump=.08, tint=(.75, 1, .5)), cab=pbr('cab', 'american_walnut_veneer', 4, (R90, 0, 0), val=.85, tint=(1, .74, .52), bump=.002, rough=.45), slat=pbr('slat', 'oak_veneer_01', 4, val=.8, sat=.95, bump=.002, rough=.5),
    stone=flat('stone', 'e9e6e0', .16), brass=flat('brass', 'b08d57', .28, 1), steel=flat('steel', 'b9bbbd', .25, 1), tile=flat('tile', 'd9d7d2', .3), porc=flat('porc', 'f7f7f5', .12), glass=glass(), mirror=flat('mirror', 'f0f0f0', .02, 1),
    sofa=cloth('sofa', 'b9ad9b'), throw=cloth('throw', '7a4a36'), navy=cloth('navy', '3d4a55'), linen=cloth('linen', 'e6e0d6'), rug=cloth('rug', 'cfc6b7', 25), curtain=cloth('curtain', 'ebe5da'), lamp=flat('lamp', 'ffd9a6', .5, 0, 14), screen=flat('screen', '08090a', .12), flame=flat('flame', 'ff8a35', .5, 0, 18), paper=flat('paper', 'f4f3f0', .9), bark=flat('bark', '8b857a', .9), straw=flat('straw', 'b59a67', .8))
if MODE == 'plan': M['rug'] = M['rug']

# ---------- building blocks ----------
def mesh(name, v, f, mat, bevel=0, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mat); o = bpy.data.objects.new(name, me); COL.objects.link(o)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 5 if smooth else 2; b.limit_method = 'ANGLE'
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def box(x0, x1, y0, y1, z0, z1, mat, u=None, bevel=0, smooth=False, name='box'):
    s, dx = UNITS[u] if u else (1, 0); x0, x1 = x0 + dx, x1 + dx; y0, y1 = sorted((s * y0, s * y1)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; a, b, h = (x1 - x0) / 2, (y1 - y0) / 2, z1 - z0
    if mat == 'glass':  # one sheet: a closed box would trap reflections and go black
        q = [(0, -b, 0), (0, b, 0), (0, b, h), (0, -b, h)] if a < b else [(-a, 0, 0), (a, 0, 0), (a, 0, h), (-a, 0, h)]
        o = mesh('glass', q, [(0, 1, 2, 3)], M['glass']); o.location = (cx, cy, z0); return o
    v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]; f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh(name, v, f, M[mat] if isinstance(mat, str) else mat, bevel, smooth); o.location = (cx, cy, z0); return o
def soft(x0, x1, y0, y1, z0, z1, mat, u, r=.22, rot=0):
    o = box(x0, x1, y0, y1, z0, z1, mat, u, min(r, (z1 - z0) * .46, (x1 - x0) * .46, (y1 - y0) * .46), True); o.rotation_euler.z = rot * (UNITS[u][0] if u else 1); return o
def cyl(x, y, z0, z1, r, mat, u=None, r2=None):
    s, dx = UNITS[u] if u else (1, 0); n = 28; r2 = r if r2 is None else r2; v = [(r * math.cos(i / n * 6.2832), r * math.sin(i / n * 6.2832), 0) for i in range(n)] + [(r2 * math.cos(i / n * 6.2832), r2 * math.sin(i / n * 6.2832), z1 - z0) for i in range(n)]
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; o = mesh('cyl', v, f, M[mat]); o.location = (x + dx, s * y, z0); return o
LIB = {}; W1 = (1, .88, .74)
def asset(a, pick=None):
    k = (a, pick)
    if k not in LIB:
        with bpy.data.libraries.load(f'{PH}/{a}/{a}.blend') as (s, d): d.objects = [n for n in s.objects if pick is None or pick in n]
        c = bpy.data.collections.new(f'{a}_{pick}'); obs = [o for o in d.objects if o]
        for o in obs: c.objects.link(o)
        if pick:
            tops = [o for o in obs if o.parent not in obs]
            for o in tops: o.location = (0, 0, 0)
        LIB[k] = c
    return LIB[k]
def place(a, x, y, z, rot=0, scale=1, u=None, pick=None):
    s, dx = UNITS[u] if u else (1, 0); e = bpy.data.objects.new(a, None); e.instance_type = 'COLLECTION'; e.instance_collection = asset(a, pick); COL.objects.link(e); e.location = (x + dx, s * y, z); e.rotation_euler.z = math.radians(rot if s > 0 else -rot); e.scale = [scale * FT] * 3; return e
def light(x, y, z, sx, sy, watt, col=(1, .78, .55), u=None, rot=(0, 0, 0)):
    s, dx = UNITS[u] if u else (1, 0); l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; l.energy = watt; l.color = col; o = bpy.data.objects.new('l', l); o.location = (x + dx, s * y, z); o.rotation_euler = rot; o.visible_camera = False; o.visible_glossy = False; COL.objects.link(o); return o

# ---------- lower level, from the plan ----------
CUT = 7.0; H = 9.0; HH = H if MODE == 'ext' else CUT; WALLS, STUFF = [], []
def wall(ax, c, a, b, th, u, ops=(), mat='white', z0=0, z1=H, ext=None):
    """wall along axis ax ('x' or 'y') at centre c from a to b; ops = (from, to, sill, head)"""
    def seg(p, q, lo, hi):
        if q - p < .02 or hi - lo < .02: return
        o = box(p, q, c - th / 2, c + th / 2, lo, hi, mat, u) if ax == 'x' else box(c - th / 2, c + th / 2, p, q, lo, hi, mat, u); WALLS.append((o, lo, hi))
    at = a
    for p, q, sill, head in sorted(ops): seg(at, p, z0, z1); seg(p, q, z0, sill); seg(p, q, head, z1); at = q
    seg(at, b, z0, z1)
def lower(u):
    D = 6.9  # door head
    wall('x', .45, -.7, 51, .8, u); wall('y', -.35, 0, 20.3, .7, u); wall('x', 20.0, -3.7, 0, .6, u); wall('y', -3.35, 19.7, 25.5, .7, u)
    wall('x', 25.35, -3.7, 54.9, .8, u, [(3.3, 7.3, 3.6, 7.6), (14, 18, 3.6, 7.6)])
    wall('y', 50.75, 0, 14.6, .7, u, [(2.6, 12.6, 0, 8)]); wall('y', 54.55, 14.4, 25.7, .7, u, [(16.5, 24.3, 1.8, 7.8)]); wall('x', 14.75, 51, 54.9, .5, u)
    wall('x', 14.75, 0, 51, .4, u, [(7.6, 10.3, 0, D), (24.7, 32.6, 0, 8)])
    wall('y', 7.1, .85, 14.6, .4, u, [(11.7, 14.2, 0, D)]); wall('y', 15.0, .85, 10.6, .45, u); wall('x', 10.4, 7.1, 11.1, .3, u, [(7.6, 10.2, 0, D)]); wall('y', 11, 6.5, 10.5, .3, u)
    wall('y', 0, 20.3, 25, .35, u, [(21.6, 24, 0, D)]); wall('y', 10.8, 14.9, 25, .4, u); wall('y', 21.2, 14.9, 25, .4, u, [(15.4, 17.9, 0, D), (19.9, 23.8, 0, D)]); wall('y', 23.6, 18.7, 25, .35, u)
    wall('x', 18.65, 21.2, 41.6, .35, u, [(32.9, 35.4, 0, D), (36.8, 39.2, 0, D)]); wall('y', 26.9, 18.7, 25, .35, u, [(19.2, 21.6, 0, D)]); wall('y', 36.2, 14.9, 25, .35, u, [(15.4, 17.9, 0, D), (20, 22.3, 0, D)]); wall('y', 41.5, 18.7, 25, .35, u); wall('y', 32.3, 22.3, 25, .3, u)
    box(-.7, 51.1, 0, 25.7, -.35, 0, 'floor', u); box(-3.7, -.7, 19.7, 25.7, -.35, 0, 'floor', u); box(51.1, 54.9, 14.5, 25.7, -.35, 0, 'floor', u)
    # glazing
    fr = .16
    def pane(ax, c, a, b, z0, z1, n, open_=None):
        z1 = min(z1, HH - .02); w = (b - a) / n
        for i in range(n):
            p, q = a + i * w, a + (i + 1) * w; off = 0
            if open_ is not None and i == open_[0]: p, q = p + open_[1] * w, q + open_[1] * w; off = .2
            B = (lambda r, s, lo, hi, m, t: box(c + off - t, c + off + t, r, s, lo, hi, m, u)) if ax == 'y' else (lambda r, s, lo, hi, m, t: box(r, s, c + off - t, c + off + t, lo, hi, m, u))
            for r, s, lo, hi in ((p, p + fr, z0, z1), (q - fr, q, z0, z1), (p, q, z0, z0 + fr), (p, q, z1 - fr, z1)): STUFF.append(B(r, s, lo, hi, 'black', .11))
            STUFF.append(B(p + fr, q - fr, z0 + fr, z1 - fr, 'glass', .015))
    pane('y', 50.9, 2.6, 12.6, 0, 8, 3, (1, .92) if u == 31 else None); pane('y', 54.7, 16.5, 24.3, 1.8, 7.8, 3); pane('x', 25.5, 3.3, 7.3, 3.6, 7.6, 2); pane('x', 25.5, 14, 18, 3.6, 7.6, 2)
    for a, b, c, d in ((10.2, 10.32, 14.9, 17.5), (4.5, 7, 14.1, 14.22), (18.6, 21.1, 15.4, 15.52), (36.3, 38.8, 15.4, 15.52), (35.3, 35.42, 18.8, 21.3), (24.4, 26.8, 19.2, 19.32)): STUFF.append(box(a, b, c, d, .05, 6.85, 'trim', u, .01))
    furnish(u)
def furnish(u):
    n0 = set(COL.objects)
    # wet bar, on the stair wall exactly as drawn
    box(15.25, 17.0, 1, 8.5, .3, 2.9, 'cab', u, .01); box(15.25, 16.9, 1, 8.5, 0, .3, 'black', u)
    for i in range(5): box(17.0, 17.05, 1.04 + i * 1.5, 2.46 + i * 1.5, .36, 2.84, 'cab', u, .015); box(17.05, 17.12, 1.75 + i * 1.5 - .3, 1.75 + i * 1.5 + .3, 2.6, 2.64, 'brass', u)
    box(15.25, 17.2, .9, 10.6, 2.9, 3.05, 'stone', u, .015); box(15.25, 15.32, .9, 10.6, 3.05, 5, 'stone', u); box(15.3, 17.0, 8.55, 10.5, .1, 2.88, 'black', u, .01); box(17.0, 17.04, 8.7, 10.35, .3, 2.7, 'screen', u)
    for z in ((5.0, 6.35) if MODE == 'ext' else (5.0,)): box(15.25, 16.2, 1, 10.5, z, z + .12, 'slat', u, .01); box(15.4, 15.5, 1.1, 10.4, z - .03, z, 'lamp', u)
    for i in range(16):
        z = 5.12 if i % 2 else 6.47
        if MODE == 'plan' and z > 6: continue
        y = 1.5 + i * .57; r = random.uniform(.09, .15); hh = random.uniform(.55, .95); cyl(15.75, y, z, z + hh * .65, r, ['screen', 'brass', 'porc', 'steel'][i % 4], u); cyl(15.75, y, z + hh * .65, z + hh, r * .95, ['screen', 'brass', 'porc', 'steel'][i % 4], u, r * .35)
    cyl(15.75, 5.6, 3.05, 4.15, .05, 'brass', u); b = box(15.75, 16.4, 5.55, 5.65, 4.1, 4.2, 'brass', u, .03); box(15.7, 16.7, 5, 6.2, 3.0, 3.06, 'steel', u); place('wooden_bowl_01', 16.2, 2.6, 3.06, 20, 1, u)
    # living end: media wall on the party wall, sofa facing it
    for i in range(38): box(33 + i * .36, 33.2 + i * .36, .85, 1.0, 0, HH, 'slat', u)
    box(33, 46.7, .84, .87, 0, HH, 'black', u); box(36.8, 42.6, .95, 1.2, 3.4, 6.7, 'screen', u, .02); box(35, 44.5, .9, 2.3, .75, 1.5, 'stone', u, .02); box(36, 43.5, 1.25, 2.31, .95, 1.3, 'screen', u)
    for i in range(24): cyl(36.4 + i * .28, 1.9, 1.0, 1.06 + random.random() * .2, .05, 'flame', u, .01)
    y0 = 10.2; soft(35, 44.6, y0, y0 + 3.3, .35, 1.0, 'sofa', u, .15); soft(35, 44.6, y0 + 2.5, y0 + 3.3, .5, 2.6, 'sofa', u, .25); soft(35, 35.8, y0, y0 + 3.3, .5, 2.05, 'sofa', u, .25); soft(43.8, 44.6, y0, y0 + 3.3, .5, 2.05, 'sofa', u, .25)
    for i in range(3): soft(35.85 + i * 2.65, 38.45 + i * 2.65, y0 - .05, y0 + 2.6, .95, 1.55, 'sofa', u, .22); q = soft(35.9 + i * 2.65, 38.4 + i * 2.65, y0 + 1.9, y0 + 2.65, 1.45, 2.95, 'sofa', u, .32); q.rotation_euler.x = -.16 * UNITS[u][0]
    for x, m, r in ((36.7, 'throw', .2), (37.8, 'linen', -.15), (42.8, 'navy', .1)): q = soft(x - .75, x + .75, y0 + 1.5, y0 + 1.95, 1.55, 2.95, m, u, .2); q.rotation_euler = (-.32 * UNITS[u][0], 0, r)
    box(33.6, 46, 3.6, 12, 0, .05, 'rug', u, .02); place('modern_coffee_table_01', 39.8, 7, .05, 0, 1.15, u); place('mid_century_lounge_chair', 32.4, 3.6, .05, 60, .95, u); place('ceramic_vase_02', 40.6, 7, 1.5, 0, .7, u)
    place('potted_plant_02', 47.8, 2.3, 0, 40, 1.35, u); place('modern_wooden_cabinet', 22, 13.9, 0, 180, 1, u) if u == 33 else None
    tx, ty = 24.4, 4.1
    cyl(tx, ty, 2.4, 2.5, 1.6, 'slat', u); cyl(tx, ty, 0, 2.4, .16, 'black', u); cyl(tx, ty, 0, .06, 1, 'black', u); place('modern_arm_chair_01', tx + 2.5, ty, 0, 90, .9, u); place('modern_arm_chair_01', tx - 2.5, ty, 0, -90, .9, u); place('ceramic_vase_04', tx, ty, 2.5, 0, .8, u)
    if MODE == 'ext':
        cyl(tx, ty, 6.1, 6.9, .85, 'black', u, .25); cyl(tx, ty, 6.9, 9, .025, 'black', u); cyl(tx, ty, 6.12, 6.2, .5, 'lamp', u); light(tx, ty, 6.05, .8, .8, 90, u=u)
        for x in (22.6, 26.2, 29.8): place('hanging_picture_frame_01', x, .92, 5.2, 180 if u == 31 else 0, 1.05, u)
    # stairs: two flights with a winder, as on the plan
    for i in range(7): box(11.2, 14.8, 10.1 - i * .85, 10.95 - i * .85, 0, .62 * (i + 1), 'floor', u)
    if MODE == 'plan': box(7.3, 14.8, .85, 4.3, 0, 4.9, 'floor', u); [box(7.3, 10.85, 4.3 + i * .85, 5.15 + i * .85, 0, 5.4 + .5 * i, 'floor', u) for i in range(6)]
    # bedrooms
    def bed(x, y, w, l, d, m):  # head at (x,y), d = direction of the feet along x or y
        f = (lambda a, b, c, e, z0, z1, mt, r: soft(x + a, x + b, y + c, y + e, z0, z1, mt, u, r)) if d == 'x' else (lambda a, b, c, e, z0, z1, mt, r: soft(x + c, x + e, y - b, y - a, z0, z1, mt, u, r))
        f(0, .3, -w / 2 - .3, w / 2 + .3, 0, 3.6, m, .1); f(.2, l, -w / 2, w / 2, .4, 1.1, 'slat', .05); f(.3, l - .05, -w / 2 + .05, w / 2 - .05, 1.05, 1.95, 'linen', .25); f(2.4, l + .06, -w / 2 - .12, w / 2 + .12, 1.0, 2.12, 'linen', .25); f(l - 2.3, l + .1, -w / 2 - .16, w / 2 + .16, .95, 2.18, m, .2)
        for k in (-1, 1): f(.4, 1.7, k * w / 4 - w / 5, k * w / 4 + w / 5, 1.85, 2.5, 'porc' if 0 else 'linen', .25)
    bed(41.8, 21.2, 5, 6.7, 'x', 'throw'); [ (soft(41.8, 43.2, y - .75, y + .75, 0, 1.9, 'slat', u, .04), cyl(42.5, y, 1.9, 2.3, .12, 'brass', u), cyl(42.5, y, 2.3, 3.1, .38, 'linen', u, .3)) for y in (17.7, 24.1) if y < 20 ]
    bed(11.1, 20.8, 4.5, 6.4, 'x', 'navy'); bed(5.2, 24.8, 4.5, 6.4, 'y', 'sofa'); box(42.5, 51, 17.2, 24, 0, .04, 'rug', u); box(13, 19.5, 17.6, 23.6, 0, .04, 'rug', u)
    for a, b, c, d in ((21.5, 23.4, 24.9, 23.2), ): [box(21.6, 23.3, 19, 24.9, z, z + .08, 'slat', u) for z in (5.6, 6.6)]
    for z in (1.5, 3.4, 5.6, 7): box(36.5, 38, 23.4, 24.9, z, z + .08, 'slat', u); box(38, 41.2, 23.5, 24.9, z, z + .08, 'slat', u); box(39.9, 41.2, 19, 23.5, z, z + .08, 'slat', u)
    box(-2.9, -.3, 24, 24.9, 5.7, 5.8, 'slat', u)
    # bathroom
    box(27.1, 36, 18.85, 24.9, 0, .03, 'tile', u); box(23.8, 26.7, 18.85, 24.9, 0, .03, 'tile', u); o = soft(27.15, 32.1, 22.45, 24.9, 0, 1.75, 'porc', u, .15); soft(27.5, 31.8, 22.8, 24.6, 1.72, 1.77, 'tile', u, .02)
    box(32.5, 36, 23, 24.9, 0, 2.7, 'cab', u, .01); box(32.5, 36, 22.9, 24.9, 2.7, 2.85, 'stone', u, .01); cyl(34.25, 23.9, 2.85, 3.2, .6, 'porc', u, .7); box(32.8, 35.7, 24.88, 24.93, 3.7, 7.2, 'mirror', u)
    soft(24.6, 26, 24.1, 24.9, 0, 2.6, 'porc', u, .12); cyl(25.3, 23.3, 0, 1.3, .45, 'porc', u, .68); cyl(25.3, 23.3, 1.3, 1.42, .7, 'porc', u)
    # mechanical room
    cyl(1.4, 2.4, 0, 5, .85, 'steel', u); box(.3, 2.6, 4.5, 6.9, 0, 5.2, 'steel', u, .03); [box(5.2, 6.8, 1, 10, z, z + .1, 'slat', u) for z in (1.5, 3.3, 5.1)] 
    STUFF.extend(o for o in COL.objects if o not in n0)

# ---------- everything the plan does not show: levels above, roof, yard (design interpretation) ----------
def shell(u):
    s = UNITS[u][0]
    # rear faces of the lower level
    box(51.1, 51.35, 0, 2.55, -3, 9.3, 'wood', u); box(51.1, 51.35, 12.65, 14.6, -3, 9.3, 'wood', u); box(51.1, 51.35, 2.55, 12.65, 8, 9.3, 'wood', u); box(51, 55.1, 14.35, 14.52, -3, 19.6, 'siding', u)
    for a, b, lo, hi in ((14.35, 16.5, -3, 9.3), (24.3, 26.2, -3, 9.3), (16.5, 24.3, -3, 1.8), (16.5, 24.3, 7.8, 9.3)): box(54.9, 55.15, a, b, lo, hi, 'brick', u)
    box(-4, 55.15, 25.75, 26.2, -3, 9.3, 'conc', u); box(-3.7, 51.3, 0, 25.8, 9, 10.4, 'ceil', u); box(51.2, 55, 14.5, 25.8, 9, 10.4, 'ceil', u)
    box(51.0, 51.3, 0, 14.6, -3, 0, 'brick', u); box(62.05, 62.3, .3, 26, -3, -.25, 'brick', u); box(55, 62.2, 14.4, 14.5, -3, -.3, 'brick', u)
    # deck
    n = 27
    for i in range(n):
        y = .3 + i * 14.3 / n; box(51.35, 62.7, y, y + .5, -.2, -.05, 'deck', u, .015)
    for i in range(11): y = 14.6 + i * .53; box(55.15, 62.7, y, y + .5, -.2, -.05, 'deck', u, .015); y2 = 20.43 + i * .53; box(58.6, 62.7, y2, y2 + .5, -.2, -.05, 'deck', u, .015)
    box(62.5, 62.75, .3, 26.2, -1.1, -.2, 'black', u); box(51.3, 62.6, 26, 26.2, -1.1, -.2, 'black', u) if 0 else None; box(51.4, 62.5, .3, 20.3, -.5, -.22, 'black', u)
    for i in range(5): box(55.2, 58.5, 20.4 + i * 1.05, 21.5 + i * 1.05, -.62 - i * .58, -.5 - i * .58, 'deck', u, .015); box(55.2, 58.5, 21.4 + i * 1.05, 21.47 + i * 1.05, -1.1 - i * .58, -.62 - i * .58, 'black', u)
    for y in (.7, 15.1, 25.6): box(62.0, 62.9, y - .45, y + .45, -3, 9.4, 'brick', u); box(62.25, 62.65, y - .2, y + .2, 10.4, 19.6, 'black', u)
    def rail(z):
        box(62.52, 62.6, 1.1, 14.6, z + .15, z + 3.2, 'glass', u); box(62.52, 62.6, 15.6, 25.2, z + .15, z + 3.2, 'glass', u); box(62.48, 62.64, 1.1, 25.2, z + 3.2, z + 3.32, 'black', u)
    rail(10.4); rail(-.05)
    # floor band, upper deck, party screen
    box(51.1, 62.95, .1, 26.25, 9.4, 10.4, 'black', u); box(51.4, 62.6, .3, 26.0, 9.3, 9.4, 'soffit', u); box(51.35, 62.3, .3, 26, 10.4, 10.5, 'deck', u); box(51.1, 62.6, -.0, .28, -1, 19.6, 'wood', u)
    # upper level: living glazing and bedroom window
    wall('y', 51.2, 0, 14.6, .5, u, [(1.6, 13.2, 10.4, 18.8)], 'wood', 10.4, 19.6); wall('y', 55, 14.4, 26.2, .4, u, [(17, 24, 11.6, 18.4)], 'siding', 10.4, 19.6); box(-4, 55.1, 25.8, 26.2, 9.3, 19.6, 'siding', u); box(-4, -3.6, 0, 26, 0, 19.6, 'siding', u)
    for a, b, z0, z1, n, c in ((1.6, 13.2, 10.45, 18.8, 4, 51.3), (17, 24, 11.6, 18.4, 3, 55.05)):
        w = (b - a) / n; box(c - .02, c + .02, a, b, z0, z1, 'glass', u)
        for i in range(n + 1): y = a + i * w; box(c - .1, c + .12, max(a, y - .09), min(b, y + .09), z0, z1, 'black', u)
        for z in (z0, z1 - .16): box(c - .1, c + .12, a, b, z, z + .16, 'black', u)
    box(-3.6, 51, .1, 25.8, 10.4, 10.5, 'floor', u); box(28, 28.3, .1, 14.6, 10.5, 19.6, 'white', u); box(28, 55, 14.45, 14.75, 10.5, 19.6, 'white', u); box(40, 40.3, 14.75, 25.8, 10.5, 19.6, 'white', u); box(-3.7, 55, 0, 25.8, 19.5, 19.6, 'ceil', u); box(-3.6, 51, .1, .4, 10.5, 19.5, 'white', u)
    place('hanging_picture_frame_01', 28.4, 7, 15.5, 90, 2.4, u); soft(31, 34, 3, 11, 10.9, 13, 'navy', u, .3); cyl(44, 7.5, 16, 17, 1.1, 'linen', u, .7); cyl(44, 7.5, 17, 19.5, .02, 'black', u); cyl(44, 7.5, 16.1, 16.5, .3, 'lamp', u); cyl(47.5, 23.2, 13.2, 14.4, .55, 'lamp', u, .4)
    for a, b, z0, z1, x in ((1.0, 2.5, 10.5, 19.3, 50.4), (12.4, 13.9, 10.5, 19.3, 50.4), (15.6, 18, 10.5, 19.3, 54.2), (23.2, 25.3, 10.5, 19.3, 54.2)):
        k = int((b - a) / .22)
        for i in range(k): cyl(x + (.07 if i % 2 else -.07), a + i * .22, z0, z1, .13, 'curtain', u)
    # roof
    box(-6, 65.5, -.0, 28, 19.9, 21, 'black', u); box(-5.9, 65.3, 0, 27.8, 19.6, 19.9, 'soffit', u); box(10, 48, 2, 24, 21, 22.2, 'black', u)
    # lighting
    light(40, 7.5, 8.9, 8, 6, 1150, W1, u=u); light(24, 7, 8.9, 7, 5, 800, W1, u=u); light(18, 5.5, 8.6, 1, 7, 90, u=u); light(47, 20, 8.9, 5, 5, 520, u=u); light(28, 16.7, 8.9, 6, 2, 300, W1, u=u); light(41, 7.5, 19.3, 10, 7, 1500, u=u); light(48, 20, 19.3, 5, 6, 650, u=u); light(9, 12.5, 8.8, 2, 2, 160, W1, u=u); light(3.5, 8, 8.8, 3, 3, 160, W1, u=u)
    for x in (45, 37, 29, 21):
        for y in (4, 11): cyl(x, y, 8.985, 9.0, .22, 'lamp', u)
    for y in (4, 11, 18, 23.5): cyl(58, y, 9.28, 9.31, .2, 'lamp', u); light(58, y, 9.25, .5, .5, 55, u=u); cyl(59, y, 19.56, 19.62, .2, 'lamp', u); light(59, y, 19.5, .5, .5, 55, u=u)
    box(26, 50.4, .85, .95, 0, .45, 'trim', u); box(15.2, 24.6, 14.45, 14.56, 0, .45, 'trim', u); box(32.7, 50.4, 14.45, 14.56, 0, .45, 'trim', u)
    place('outdoor_table_chair_set_01', 56.6, 12.4, -.05, 30 if u == 31 else 70, 1.0, u); place('outdoor_table_chair_set_01', 56, 7, 10.5, 50, 1.05, u)
def snow_mat(name='snow'):
    m, t, b = nodes(name); N, L = t.nodes, t.links; b.inputs['Base Color'].default_value = (.83, .86, .91, 1); b.inputs['Roughness'].default_value = .62; b.inputs['Subsurface Weight'].default_value = .0
    g = N.new('ShaderNodeNewGeometry'); a = N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = .35; a.inputs['Detail'].default_value = 9; a.inputs['Roughness'].default_value = .62; L.new(g.outputs['Position'], a.inputs[0]); bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .5; bp.inputs['Strength'].default_value = .55; L.new(a.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m
def town_mat(name, wall, floor_h, bay, lit, haze, warm=(1, .66, .33), power=1):
    """walls with window grids, some lit; snow on anything that faces up; aerial haze with distance"""
    m, t, b = nodes(name); N, L = t.nodes, t.links; g = N.new('ShaderNodeNewGeometry'); oi = N.new('ShaderNodeObjectInfo')
    def math_(op, a, b_=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, v in enumerate((a, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: L.new(v, n.inputs[k])
        return n.outputs[0]
    p = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], p.inputs[0]); nn = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['True Normal'], nn.inputs[0])
    along = math_('ADD', math_('MULTIPLY', p.outputs[0], nn.outputs[1]), math_('MULTIPLY', p.outputs[1], math_('MULTIPLY', nn.outputs[0], -1)))
    u_, v_ = math_('DIVIDE', math_('ADD', along, 90000), bay), math_('DIVIDE', math_('ADD', p.outputs[2], 5000), floor_h); fu, fv = math_('FRACT', u_), math_('FRACT', v_)
    lo, hi = (.12, .88) if floor_h > 10.5 else (.32, .68); win = math_('MULTIPLY', math_('MULTIPLY', math_('GREATER_THAN', fu, lo), math_('LESS_THAN', fu, hi)), math_('MULTIPLY', math_('GREATER_THAN', fv, .3), math_('LESS_THAN', fv, .78)))
    side = math_('LESS_THAN', math_('ABSOLUTE', nn.outputs[2]), .25); win = math_('MULTIPLY', win, side)
    cv = N.new('ShaderNodeCombineXYZ'); L.new(math_('FLOOR', u_), cv.inputs[0]); L.new(math_('FLOOR', v_), cv.inputs[1]); L.new(math_('MULTIPLY', oi.outputs['Random'], 977), cv.inputs[2]); wn = N.new('ShaderNodeTexWhiteNoise'); L.new(cv.outputs[0], wn.inputs[0]); on = math_('MULTIPLY', win, math_('LESS_THAN', wn.outputs[0], lit))
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'; el = ramp.color_ramp.elements
    for k, c in enumerate(wall):
        if k > 1: el.new(k / len(wall))
        el[k].position = k / len(wall); el[k].color = (*c, 1)
    L.new(oi.outputs['Random'], ramp.inputs[0])
    def mixc(f, a, c):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; (L.new(f, x.inputs[0]) if not isinstance(f, (int, float)) else setattr(x.inputs[0], 'default_value', f))
        for k, v in ((6, a), (7, c)):
            if isinstance(v, tuple): x.inputs[k].default_value = (*v, 1)
            else: L.new(v, x.inputs[k])
        return x.outputs[2]
    col = mixc(win, ramp.outputs[0], (.035, .045, .06)); col = mixc(math_('GREATER_THAN', nn.outputs[2], .3), col, (.82, .85, .9)); L.new(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .5; b.inputs['Emission Color'].default_value = (*warm, 1); L.new(math_('MULTIPLY', on, math_('MULTIPLY', power, math_('ADD', .25, math_('MULTIPLY', wn.outputs[0], 6)))), b.inputs['Emission Strength'])
    if haze:
        e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*HAZE, 1); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = haze; L.new(b.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
    return m
def aspen(seed):
    """a leafless aspen, about 32 ft, grown branch by branch down to the twigs"""
    rg = random.Random(seed); V, F = [], []
    def limb(p, d, L, r0, depth):
        n = max(2, 7 - depth * 1); k = 7 if depth == 0 else 4 if depth < 3 else 3; ring = []; q = Vector(p); d = Vector(d).normalized(); kids = []
        for i in range(n + 1):
            t = i / n; r = r0 * (1 - .82 * t); a = d.orthogonal().normalized(); b = d.cross(a); b0 = len(V); V.extend(tuple(q + (a * math.cos(6.2832 * j / k) + b * math.sin(6.2832 * j / k)) * r) for j in range(k)); ring.append(b0)
            if i: F.extend((ring[-2] + j, ring[-2] + (j + 1) % k, b0 + (j + 1) % k, b0 + j) for j in range(k))
            kids.append((q.copy(), d.copy(), r, t)); d = (d + Vector((rg.gauss(0, .07 + .05 * depth), rg.gauss(0, .07 + .05 * depth), .05 + .03 * depth))).normalized(); q = q + d * (L / n)
        if depth >= 4: return
        for _ in range((26, 7, 5, 4)[depth]):
            t = rg.uniform(.22 if depth == 0 else .2, 1); i = min(n - 1, int(t * n)); p0, d0, r_, _t = kids[i]; p1 = kids[i + 1][0]; pos = p0.lerp(p1, t * n - i); az = rg.uniform(0, 6.2832); a = d0.orthogonal().normalized(); b = d0.cross(a); sp = rg.uniform(.55, 1.0); nd = d0 * math.cos(sp) + (a * math.cos(az) + b * math.sin(az)) * math.sin(sp)
            limb(pos, nd, L * rg.uniform(.26, .42) * (1.15 - .6 * t if depth == 0 else 1), max(.008, r_ * .5), depth + 1)
    limb((0, 0, 0), (0, 0, 1), rg.uniform(28, 34), .42, 0); me = bpy.data.meshes.new('aspen'); me.from_pydata(V, [], F); me.materials.append(M['bark']); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return me
HAZE = (.2, .22, .32); AZ = math.radians(244); FW = (math.sin(AZ), math.cos(AZ)); RT = (-FW[1], FW[0]) if 0 else (math.sin(AZ + R90), math.cos(AZ + R90))
def far_snow():
    m, t, b = nodes('far'); N, L = t.nodes, t.links; g = N.new('ShaderNodeNewGeometry'); a = N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = .012; a.inputs['Detail'].default_value = 10; a.inputs['Roughness'].default_value = .75; L.new(g.outputs['Position'], a.inputs[0]); c = N.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position = .47; c.color_ramp.elements[0].color = (.05, .055, .06, 1); c.color_ramp.elements[1].position = .56; c.color_ramp.elements[1].color = (.55, .59, .66, 1); L.new(a.outputs[0], c.inputs[0]); L.new(c.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1; return m
def yard():
    """The real setting: City of Calgary 3D buildings, real Rockies elevation, looking south-west over downtown."""
    import numpy as np
    G = os.environ['GEO']; city = json.load(open(f'{G}/city.json')); PX, PY = city['P']; G0 = 1073.0; sn = snow_mat(); M['snow'] = sn
    def loc(x, y): dx, dy = x - PX, y - PY; return -(dx * FW[0] + dy * FW[1]) * FT, (dx * RT[0] + dy * RT[1]) * FT
    zz = lambda e: (e - G0) * FT + 7.0
    pts = []
    def put(b, mat, base):
        P = [(*loc(v[0], v[1]), zz(v[2])) for v in b['v']]; n = len(P); V = P + [(x, y, base) for x, y, _ in P]; F = [tuple(t) for t in b['t']] + [tuple(q) for q in b['q']] + [(a, c, c + n, a + n) for a, c in b['e']]
        me = bpy.data.meshes.new('b'); me.from_pydata(V, [], F); me.materials.append(mat)
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); [f.normal_flip() for f in bm.faces if f.normal.z < -.05]; bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('b', me); COL.objects.link(o)
    hm = town_mat('homes', [(.42, .4, .37), (.22, .25, .28), (.5, .46, .4), (.3, .2, .15), (.62, .6, .57), (.25, .3, .27)], 9.5, 12, .34, .03, (1, .62, .3), .9); tm = town_mat('towers', [(.07, .09, .13), (.17, .15, .14), (.05, .07, .1), (.2, .19, .19), (.09, .11, .15)], 13, 6.5, .2, .2, (1, .72, .42), 1.1)
    keep = []
    for b in city['houses']:
        x, y = loc(b['v'][0][0], b['v'][0][1]); 
        if b['h'] > 30 or b['h'] < 2.2: continue
        pts.append((x, y, zz(b['g'])))
        if x > -170 and abs(y) < 420 or math.hypot(x - 30, y) < 240: continue
        keep.append((x, y)); put(b, hm, zz(b['g']) - 6)
    for b in city['towers']: put(b, tm, zz(b['g']) - 20)
    A = np.array(pts)
    def gz(x, y):
        d = (A[:, 0] - x) ** 2 + (A[:, 1] - y) ** 2; w = 1 / (d + 900) ** 1.5; far = float((A[:, 2] * w).sum() / w.sum()) - .5; t = smooth(4, 50, x); near = 7.5 * (1 - t) - 3 * t if abs(y) > 27 or x < -4 else -3.4
        return near + (far - near) * smooth(75 if x > 0 else 48, 200 if x > 0 else 150, math.hypot(x - 45, y))
    def grid(xs, ys, name):
        V = [(x, y, gz(x, y)) for x in xs for y in ys]; n = len(ys); return mesh(name, V, [(a * n + b, a * n + n + b, a * n + n + b + 1, a * n + b + 1) for a in range(len(xs) - 1) for b in range(n - 1)], sn, smooth=True)
    grid(np.linspace(-190, 260, 120), np.linspace(-190, 190, 110), 'g1')
    V, F = [], []; ring = [(-190, -190, 260, 190), (-9000, -6000, 700, 6000)]
    xs, ys = np.concatenate([np.linspace(-9000, -190, 60), np.linspace(-150, 260, 12), np.linspace(300, 700, 6)]), np.concatenate([np.linspace(-6000, -190, 40), np.linspace(-150, 150, 9), np.linspace(190, 6000, 40)]); n = len(ys); o = grid(xs, ys, 'g2'); o.location.z = -.35; o.data.materials.clear(); o.data.materials.append(far_snow())
    me = o.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if -185 < f.calc_center_median().x < 255 and abs(f.calc_center_median().y) < 185], context='FACES'); bm.to_mesh(me); bm.free()
    # Rockies: real elevation, earth curvature included, height x2.5 as a long lens would show it
    Z = 9; imgs = {}; lat0, lon0 = 51.0561, -114.0333; X0, X1, Y0, Y1 = 90, 93, 169, 173; big = np.zeros(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256))
    for tx in range(X0, X1 + 1):
        for ty in range(Y0, Y1 + 1):
            im = bpy.data.images.load(f'{G}/{Z}_{tx}_{ty}.png'); im.colorspace_settings.name = 'Non-Color'; a = np.empty(256 * 256 * 4, dtype=np.float32); im.pixels.foreach_get(a); a = np.round(a.reshape(256, 256, 4)[::-1] * 255); big[(ty - Y0) * 256:(ty - Y0 + 1) * 256, (tx - X0) * 256:(tx - X0 + 1) * 256] = a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256 - 32768
    st = 1; big = big[::st, ::st]; R_, C_ = np.mgrid[0:big.shape[0], 0:big.shape[1]]; n2 = 256 * 2 ** Z; lon = ((X0 * 256 + C_ * st) / n2) * 360 - 180; lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (Y0 * 256 + R_ * st) / n2)))); ex = (lon - lon0) * 111320 * math.cos(math.radians(lat0)); ny = (lat - lat0) * 111240
    fx, ry = -(ex * FW[0] + ny * FW[1]), ex * RT[0] + ny * RT[1]; dist = np.hypot(ex, ny); el = (big - 1073 - dist ** 2 / (2 * 7.44e6)) * 2.5; ok = (fx < -32000) & (np.abs(ry) < -fx * .95); idx = np.arange(big.size).reshape(big.shape)
    P = np.stack([fx * FT, ry * FT, el * FT], -1).reshape(-1, 3); q = ok[:-1, :-1] & ok[1:, 1:] & ok[1:, :-1] & ok[:-1, 1:]; F = np.stack([idx[:-1, :-1][q], idx[1:, :-1][q], idx[1:, 1:][q], idx[:-1, 1:][q]], -1)
    m, t, b = nodes('rock'); N, L = t.nodes, t.links; gm = N.new('ShaderNodeNewGeometry'); s1 = N.new('ShaderNodeSeparateXYZ'); L.new(gm.outputs['Position'], s1.inputs[0]); s2 = N.new('ShaderNodeSeparateXYZ'); L.new(gm.outputs['Normal'], s2.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .55; mr.inputs[2].default_value = .82; L.new(s2.outputs[2], mr.inputs[0]); mr2 = N.new('ShaderNodeMapRange'); mr2.inputs[1].default_value = -1500; mr2.inputs[2].default_value = 4200; L.new(s1.outputs[2], mr2.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(mr.outputs[0], mu.inputs[0]); L.new(mr2.outputs[0], mu.inputs[1])
    cr = N.new('ShaderNodeMix'); cr.data_type = 'RGBA'; cr.inputs[6].default_value = (.045, .06, .085, 1); cr.inputs[7].default_value = (.85, .87, .93, 1); L.new(mu.outputs[0], cr.inputs[0]); L.new(cr.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.2, .23, .36, 1); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .3; L.new(b.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
    mesh('rockies', P.tolist(), F.tolist(), m)
    # trees: spruce with snow on the boughs, bare poplars
    fir = [asset('fir_sapling_medium', p) for p in FIR]; aspens = [aspen(k) for k in range(5)]
    for c in fir:
        for mt in {sl.material for o in c.objects for sl in o.material_slots if sl.material}:
            t = mt.node_tree; bs = [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED']
            if not bs or mt.get('snowed'): continue
            mt['snowed'] = 1; i_ = bs[0].inputs['Base Color']; g = t.nodes.new('ShaderNodeNewGeometry'); sx = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Normal'], sx.inputs[0]); k = t.nodes.new('ShaderNodeMapRange'); k.inputs[1].default_value = .35; k.inputs[2].default_value = .85; k.inputs[4].default_value = .75; t.links.new(sx.outputs[2], k.inputs[0]); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (.85, .88, .93, 1); t.links.new(k.outputs[0], x.inputs[0]); 
            if i_.links: t.links.new(i_.links[0].from_socket, x.inputs[6])
            t.links.new(x.outputs[2], i_)
    KA = np.array(keep)
    def tree(x, y, kind, sc):
        if kind == 3: o = bpy.data.objects.new('aspen', random.choice(aspens)); o.location = (x, y, gz(x, y) - .3); o.rotation_euler.z = random.uniform(0, 6.28); o.scale = [sc * random.uniform(.85, 1.1)] * 3; COL.objects.link(o); return
        a0, tall, z0 = random.uniform(0, 6.28), random.uniform(1, 1.25), gz(x, y) - .4
        for k in range(3 if x > -250 else 1): e = bpy.data.objects.new('t', None); e.instance_type = 'COLLECTION'; e.instance_collection = fir[kind]; e.location = (x, y, z0); e.rotation_euler.z = a0 + k * 2.1; e.scale = [sc * FT * .82, sc * FT * .82, sc * FT * tall * (1 - .06 * k)]; COL.objects.link(e)
    for x, y, k, sc in [(40, 41, 0, 1.0), (28, 50, 1, 1.25), (50, 54, 3, .85), (38, -44, 1, 1.05), (24, -52, 0, 1.3), (54, -52, 3, .9), (72, 62, 3, .8), (78, -66, 0, .9), (30, 72, 0, 1.2), (12, 60, 2, 1.4), (46, 86, 1, 1.1), (8, 84, 0, 1.4), (60, 104, 3, 1), (26, -72, 1, 1.2), (6, -66, 0, 1.4), (48, -88, 2, 1.3), (14, -94, 1, 1.3), (64, -110, 3, 1), (90, 96, 0, 1.1), (100, -100, 1, 1.1), (-14, 34, 3, 1.0), (-18, -38, 3, 1.05)]: tree(x, y, k, sc)
    n = 0
    while n < 420:
        x, y = random.uniform(-1500, 240), random.uniform(-900, 900)
        if (x > -60 and abs(y) < 75) or np.min((KA[:, 0] - x) ** 2 + (KA[:, 1] - y) ** 2) < 26 ** 2: continue
        tree(x, y, random.choice((0, 1, 2, 3, 3, 3)), random.uniform(.75, 1.35)); n += 1
    # snow where it would settle
    for u, (s, dx) in UNITS.items():
        box(-6, 65.4, 0, 27.9, 21, 21.55, sn, u, .2); box(9.8, 48.2, 1.8, 24.2, 22.2, 22.75, sn, u, .2); box(62.44, 62.68, 1.1, 25.2, 13.72, 13.86, sn, u, .05); box(62.44, 62.68, 1.1, 25.2, 3.27, 3.41, sn, u, .05); box(61.2, 62.4, .4, 25.9, 10.5, 10.72, sn, u, .1); box(61.0, 62.6, 1.2, 14.6, -.05, .12, sn, u, .08); box(58.7, 62.6, 15.6, 25.2, -.05, .14, sn, u, .08)

GRASS, FIR, SHRUB = json.loads(os.environ.get('PICKS', '[[null],[null,null,null],[null]]'))
for u in UNITS: lower(u)
C = S.render; C.engine = 'CYCLES'; cy = S.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 7; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transparent_max_bounces = 16; cy.transmission_bounces = 3; cy.sample_clamp_indirect = 6; cy.caustics_reflective = cy.caustics_refractive = False
C.use_persistent_data = True; C.resolution_x = WID; C.resolution_y = WID * 9 // 16; C.image_settings.file_format = 'PNG'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(cam); S.camera = cam; cam.data.sensor_width = 36; cam.data.clip_end = 900000; cam.data.clip_start = .05
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; wt = W.node_tree; bg = wt.nodes['Background']
_unused = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def aim(p, t, lens, roll=0):
    cam.location = p; q = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y'); cam.rotation_euler = q.to_euler(); cam.data.lens = lens
def spline(P, k):
    n = len(P) - 1; x = min(max(k, 0), 1) * n; i = min(int(x), n - 1); f = x - i; g = lambda j: Vector(P[min(max(j, 0), n)]); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
if MODE == 'ext':
    for u in UNITS: shell(u)
    yard()
    e = wt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f"{PH}/hdr/{os.environ.get('HDR', 'rosendal_park_sunset_puresky')}.hdr"); m = wt.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = math.radians(float(os.environ.get('SUN', 0))); t = wt.nodes.new('ShaderNodeTexCoord'); wt.links.new(t.outputs['Generated'], m.inputs[0]); wt.links.new(m.outputs[0], e.inputs[0]); wt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(os.environ.get('SKY', .6))
    N = 64
    POS = [(232, -30, 47), (188, -24, 37), (134, -10, 19), (92, 3, 7.5), (71, 7.2, 5), (58, 7.7, 5.2), (46, 7.4, 5.1), (36, 7.2, 5), (30, 7.4, 4.9)]; TGT = [(20, 2, 30), (30, 0, 18), (46, 0, 9.5), (50, 5, 7), (44, 7.4, 5.4), (32, 7, 4.5), (22, 6.8, 4.3), (14, 6.4, 4.3), (12, 6.2, 4.3)]
    def frame(f): k = f / (N - 1); aim(spline(POS, k), spline(TGT, k), 38 - 13 * smooth(.05, .42, k) - 3.5 * smooth(.45, .72, k)); S.view_settings.exposure = float(os.environ.get('EV', 0)) + .3 * smooth(.42, .66, k)
else:
    N = 48; bg.inputs[0].default_value = (1, .98, .95, 1); bg.inputs[1].default_value = .55
    box(-400, 400, -400, 400, -.6, -.35, 'paper'); l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.2; l.angle = .05; l.color = (1, .93, .84); o = bpy.data.objects.new('sun', l); o.rotation_euler = (math.radians(42), math.radians(12), math.radians(-35)); COL.objects.link(o)
    for u in UNITS:
        box(51.1, 62.7, 0, 14.6, -.35, -.05, 'deck', u); box(54.9, 62.7, 14.5, 20.3, -.35, -.05, 'deck', u); box(58.6, 62.7, 20.3, 26, -.35, -.05, 'deck', u); [box(55, 58.6, 20.4 + i * .95, 21.3 + i * .95, -.35, -.12 - i * .04, 'deck', u) for i in range(6)]
        STUFF += [box(61.9, 62.7, y - .4, y + .4, -.3, 8, 'brick', u) for y in (.5, 15.1, 25.5)] + [place('outdoor_table_chair_set_01', 57.3, 5.6, -.05, 30, 1.05, u)]
    caps = []
    for o, lo, hi in WALLS:
        if hi > CUT and lo < CUT: d = o.copy(); d.data = o.data.copy(); d.data.materials.clear(); d.data.materials.append(M['cap']); COL.objects.link(d); caps.append(d)
        else: caps.append(None)
    BASE = [(o, o.location.copy(), o.scale.copy()) for o in dict.fromkeys(STUFF)]
    def frame(f):
        k = f / (N - 1); g = smooth(.06, .5, k)
        for (o, lo, hi), d in zip(WALLS, caps):
            top = max(.04, CUT * g); h = min(hi, top) - lo; o.hide_render = h <= .01; o.scale.z = max(.001, h / (hi - lo)); 
            if d: d.hide_render = top <= lo; d.location.z = min(hi, top); d.scale = (1.002, 1.002, .03 / (hi - lo))
        for i, (o, l0, s0) in enumerate(BASE):
            a = .3 + .25 * ((l0.x + 4) / 68) ; q = 1 - (1 - min(1, max(0, (k - a) / .16))) ** 3; o.hide_render = q <= 0; o.location.z = l0.z + (1 - q) * 9
        t = smooth(.12, 1, k); c = Vector((29, -.5, 0)); ang = math.radians(90 - 36 * t); az = math.radians(0 - 30 * t); r = 176 - 26 * t; aim(c + Vector((math.sin(az) * math.cos(ang) * r, -math.cos(az) * math.cos(ang) * r - .001, math.sin(ang) * r)), c + Vector((1.5, -3, 0)) * t, 54 - 7 * t); S.view_settings.exposure = .35
frames = [int(v) for v in FR.split(',')] if ',' in FR or '-' not in FR else list(range(int(FR.split('-')[0]), int(FR.split('-')[1]) + 1))
os.makedirs(OUT, exist_ok=True); import time
if MODE == 'plan':  # where each room label sits on screen, per frame
    from bpy_extras.object_utils import world_to_camera_view as wv
    ROOMS = {'Family room': (30, 7.4), 'Wet bar': (17, 5.5), 'Bedroom 3': (47.5, 20.5), 'Bedroom 4': (16, 20), 'Bedroom 5': (5.4, 19.5), 'Bath': (30, 21), 'Walk-in closet': (38.8, 21.8), 'Storage': (3.5, 7.4), 'Deck': (57.5, 8)}; TR = {}
    for f in range(N):
        frame(f); bpy.context.view_layer.update(); TR[f] = {f'{u} {n}': [round(v, 4) for v in (lambda q: (q.x, 1 - q.y))(wv(S, cam, Vector((x + UNITS[u][1], UNITS[u][0] * y, 0))))] for u in UNITS for n, (x, y) in ROOMS.items()}
    json.dump(TR, open(f'{OUT}/labels.json', 'w'))
for f in frames:
    p = f'{OUT}/{MODE}_{f:03d}.png'
    if os.path.exists(p) and not os.environ.get('FORCE'): continue
    t0 = time.time(); frame(f); C.filepath = p; os.dup2(os.open(os.devnull, 1), 1) if 0 else None; bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 1), flush=True)
