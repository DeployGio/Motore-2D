"""Regioni italiane in 3D che si staccano, si muovono e recitano (Blender, modulo bpy, senza PC: gira anche solo con la CPU).
Ogni regione è una tessera spessa coi monti veri, il suo colore e gli occhi. Vedi LEGGIMI.md."""
import bpy, json, math, os, random
from mathutils import Vector, geometry
QUI = os.path.dirname(os.path.abspath(__file__))
K = math.cos(math.radians(42)); SP = 0.42                      # SP = spessore della tessera
LON0, LON1, LAT0, LAT1 = 5.7, 22, 33, 48.9                     # riquadro di rilievo-italia.png
COL = {'Piemonte':'E8563F','Valle d\'Aosta':'8E6BE8','Liguria':'2FB5C9','Lombardia':'3FA85B','Trentino-Alto Adige':'F2A03D','Veneto':'D94F8A',
 'Friuli-Venezia Giulia':'4C7DE0','Emilia-Romagna':'F4C83A','Marche':'5BBE8F','Toscana':'C9573A','Umbria':'7FB83C','Lazio':'9A5BD0','Campania':'3E9BE6',
 'Abruzzo':'EE7F4B','Molise':'E8D24A','Puglia':'F0B26A','Basilicata':'57A38C','Calabria':'E2465C','Sicilia':'F5A623','Sardegna':'4FB7A5'}
def xy(lon, lat): return ((lon - 12.5) * K, lat - 42)
def lin(h): return [(int(h[i:i+2], 16) / 255) ** 2.2 for i in (0, 2, 4)]

class Quota:
    def __init__(s, png):
        from PIL import Image
        s.i = Image.open(png).convert('RGB'); s.w, s.h = s.i.size; s.p = s.i.load()
    def __call__(s, x, y):
        lon, lat = x / K + 12.5, y + 42
        u = min(s.w-1, max(0, int((lon-LON0)/(LON1-LON0)*s.w))); v = min(s.h-1, max(0, int((LAT1-lat)/(LAT1-LAT0)*s.h)))
        r, g, _ = s.p[u, v]; return max(0, r*256 + g - 12000)

def mat(nome, col=None, ruv=.5, attr=None, coat=0):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = ruv; b.inputs['Coat Weight'].default_value = coat
    if col: b.inputs['Base Color'].default_value = (*lin(col), 1)
    if attr:
        n = m.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 14; n.inputs['Detail'].default_value = 4; bu = m.node_tree.nodes.new('ShaderNodeBump')   # grana da plastilina
        bu.inputs['Strength'].default_value = .28; bu.inputs['Distance'].default_value = .03; m.node_tree.links.new(n.outputs[0], bu.inputs['Height']); m.node_tree.links.new(bu.outputs[0], b.inputs['Normal'])
        a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = attr; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
    return m

def tessera(nome, polis, q, passo=.05, monti=.26):
    """Una regione: contorno vero, bordo arrotondato, monti veri. L'origine è al centro del pezzo più grande, sul mare."""
    P = [[Vector(xy(*p)) for p in r] for r in polis]
    P = [r[:-1] if (r[0]-r[-1]).length < 1e-6 else r for r in P]
    area = lambda r: abs(sum(a.x*b.y - b.x*a.y for a, b in zip(r, r[1:]+r[:1]))) / 2
    P.sort(key=area, reverse=True); A = area(P[0]); g = P[0]; c = sum(g, Vector((0, 0))) / len(g)
    V, F, C = [], [], []; base = lin(COL[nome])
    def dist(p, r):
        d = 9
        for a, b in zip(r, r[1:]+r[:1]):
            t, k = geometry.intersect_point_line(p, a, b); k = min(1, max(0, k)); d = min(d, (a + (b-a)*k - p).length)
        return d
    def dentro(p, r):
        ok = False
        for a, b in zip(r, r[1:]+r[:1]):
            if (a.y > p.y) != (b.y > p.y) and p.x < (b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x: ok = not ok
        return ok
    R = .07
    for r in P:
        x0, x1, y0, y1 = min(p.x for p in r), max(p.x for p in r), min(p.y for p in r), max(p.y for p in r); pts = list(r); n = len(r); y = y0
        while y < y1:
            x = x0 + (passo/2 if int(y/passo) % 2 else 0)
            while x < x1:
                p = Vector((x, y))
                if dentro(p, r) and dist(p, r) > passo*.35: pts.append(p)
                x += passo
            y += passo
        vs, _, fs, *_ = geometry.delaunay_2d_cdt(pts, [], [list(range(n))], 1, 1e-6); o = len(V)
        for p in vs:
            d = dist(p, r); k = min(1, d/R); m = q(p.x, p.y); z = SP - R*(1-math.sqrt(max(0, 1-(1-k)**2))) + monti*min(1, d/.2)*(m/2600)**.85
            V.append((p.x-c.x, p.y-c.y, z)); t = min(1, m/1500); neve = max(0, min(1, (m-1900)/600)) * min(1, d/.1)
            f = [b*(.98-.3*t) for b in base]; C.append([a*(1-neve)+.93*neve for a in f] + [1])
        F += [[i+o for i in f] for f in fs]; o2 = len(V)
        for p in r: V.append((p.x-c.x, p.y-c.y, 0)); C.append([b*.5 for b in base]+[1])
        top = {}
        for i, p in enumerate(vs): top.setdefault((round(p.x, 4), round(p.y, 4)), i+o)
        T = [top.get((round(p.x, 4), round(p.y, 4))) for p in r]
        for i in range(n):
            j = (i+1) % n
            if T[i] is not None and T[j] is not None: F.append([o2+i, o2+j, T[j], T[i]])
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); at = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', [x for v in C for x in v]); me.update()
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.shade_smooth(); ob = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(ob); me.materials.append(mat('tessera', ruv=.42, attr='col', coat=.25))
    ob.location = (c.x, c.y, 0)
    cu = bpy.data.curves.new(nome+'-schiuma', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .035; cu.bevel_resolution = 1
    for r in P:
        if area(r) < .01: continue
        sp = cu.splines.new('POLY'); sp.points.add(len(r)-1); sp.use_cyclic_u = True
        for a, p in zip(sp.points, r): a.co = (p.x-c.x, p.y-c.y, 0, 1)
    k = bpy.data.objects.new(nome+'-schiuma', cu); bpy.context.collection.objects.link(k); k.parent = ob; cu.materials.append(mat('schiuma', 'EAF8FF', .6)); k['schiuma'] = 1
    # punto più interno = dove stanno gli occhi
    best = max(((dist(Vector((v[0]+c.x, v[1]+c.y)), g), v) for v in V if v[2] > SP*.8 and dentro(Vector((v[0]+c.x, v[1]+c.y)), g)), key=lambda t: t[0])
    ob['casa'] = (c.x, c.y); ob['area'] = A; ob['largo'] = best[0]; ob['centro'] = (best[1][0], best[1][1])
    return ob

def vicini(geojson, col='D6C99E', alt=.13):
    """I paesi attorno, bassi e spenti: danno la mappa vera senza rubare la scena"""
    for f in json.load(open(geojson))['features']:
        n = f['properties']['n']; g = f['geometry']
        if n in ('Italia', 'San Marino', 'Vaticano'): continue
        for pol in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
            r = [xy(*p) for p in pol[0][:-1]]
            if len(r) < 4 or not any(-9 < x < 9 and -9 < y < 8 for x, y in r): continue
            cu = bpy.data.curves.new(n, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = alt; cu.bevel_depth = .025; sp = cu.splines.new('POLY'); sp.points.add(len(r)-1); sp.use_cyclic_u = True
            for a, p in zip(sp.points, r): a.co = (p[0], p[1], 0, 1)
            o = bpy.data.objects.new(n, cu); bpy.context.collection.objects.link(o); cu.materials.append(mat('terra'+n, {'Slovenia': '8FBF6A'}.get(n, col), .8))

def sfera(nome, r, m, p, sc=(1, 1, 1), taglio=None, quota=0):
    import bmesh; me = bpy.data.meshes.new(nome); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32 if not quota else 48, v_segments=20 if not quota else 90, radius=r)
    if taglio: bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, quota), plane_no=taglio, clear_outer=True)
    bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); o.parent = p; o.scale = sc; return o

OCCHI = {'Campania': (15.03, 40.78)}                               # dove mettere gli occhi se non al centro
class Regione:
    """r.ob = corpo (location/rotation/scale). r.sguardo(x, y, f), r.palpebre(k, f): 0 sbarrati, .45 decisi, 1 chiusi. r.sopracciglia(ang, f)"""
    def __init__(s, nome, polis, q, dimocchi=1):
        s.nome = nome; s.ob = tessera(nome, polis, q)
        if nome in OCCHI: x, y = xy(*OCCHI[nome]); s.ob['centro'] = (x - s.ob['casa'][0], y - s.ob['casa'][1])
        s.casa = Vector((*s.ob['casa'], 0)); L = s.ob['largo']; cx, cy = s.ob['centro']
        r = s.r = max(.085, min(.3, L*.52)) * dimocchi; s.viso = bpy.data.objects.new(nome+'-viso', None); bpy.context.collection.objects.link(s.viso)
        s.viso.parent = s.ob; s.viso.location = (cx, cy, SP + .13); s.viso.rotation_euler = (math.radians(38), 0, 0); s.pup, s.pal, s.sop = [], [], []
        pelle = mat('palp-'+nome, '%02x%02x%02x' % tuple(int(int(COL[nome][i:i+2], 16)*.8) for i in (0, 2, 4)), .45)
        for d in (-1, 1):
            e = bpy.data.objects.new('occhio', None); bpy.context.collection.objects.link(e); e.parent = s.viso; e.location = (d*r*1.02, 0, 0)
            sfera('bianco', r, mat('bianco', 'FFFFFF', .12, coat=1), e, (1, 1.12, .8))
            # pupilla e luce = calotte della stessa sfera del bianco: girano nello spazio schiacciato dell'occhio e non ci entrano mai dentro
            sch = bpy.data.objects.new('schiaccio', None); bpy.context.collection.objects.link(sch); sch.parent = e; sch.scale = (1, 1.12, .8)
            pv = bpy.data.objects.new('perno', None); bpy.context.collection.objects.link(pv); pv.parent = sch; s.pup.append(pv)
            sfera('pupilla', r*1.02, mat('nero', '17120F', .1, coat=1), pv, taglio=(0, 0, -1), quota=r*1.02*.86)
            l = sfera('luce', r*1.035, mat('luce', 'FFFFFF', .1), pv, taglio=(0, 0, -1), quota=r*1.035*.985); l.rotation_euler = (-.24, .2, 0)
            lp = sfera('palpebra', r*1.12, pelle, e, (1, 1.1, .96), (0, -1, 0)); s.pal.append(lp)
            b = sfera('sopracciglio', r*.5, mat('scuro', '2A1B14', .6), s.viso, (1.3, .3, .34)); b.location = (d*r*1.05, r*1.12, r*.62); s.sop.append((d, b))
        s.boc = sfera('bocca', r*.8, mat('bocca', '5A1420', .35), s.viso, (1, .1, .3)); s.boc.location = (0, -r*1.5, r*1.05)
        s.lin = sfera('lingua', r*.4, mat('lingua', 'F0707A', .3), s.boc, (.9, .5, .8)); s.lin.location = (0, -r*.3, r*.42)
        s.ris = sfera('riso', r*.95, mat('bocca', '5A1420', .35), s.viso, (1, .1, .3), taglio=(0, 1, 0)); s.ris.location = (0, -r*1.28, r*1.02)   # bocca che ride: mezza luna
        s.lir = sfera('lingua', r*.42, mat('lingua', 'F0707A', .3), s.ris, (1.1, .55, .8)); s.lir.location = (0, -r*.62, r*.5)
        s.palpebre(.15); s.sguardo(0, 0); s.bocca(0)
    def bocca(s, k, largo=1, f=None, ride=False):
        """0 chiusa, 1 spalancata. Per parlare: k = volume della voce. ride = mezza luna col sorriso"""
        a, b = (.62*largo*(1-.18*k), .09+.75*k, .3), (.8*largo, .3+.75*k, .3); n = (.001,)*3
        s.boc.scale = n if ride else a; s.ris.scale = b if ride else n; s._k(s.boc, 'scale', f); s._k(s.ris, 'scale', f)
    def _k(s, o, p, f):
        if f is not None: o.keyframe_insert(p, frame=f)
    def sguardo(s, x, y, f=None):
        for p in s.pup: p.rotation_euler = (-y*.55, x*.55, 0); s._k(p, 'rotation_euler', f)
    def palpebre(s, k, f=None):
        for p in s.pal: p.rotation_euler = (math.radians(min(102, -75 + 205*k)), 0, 0); s._k(p, 'rotation_euler', f)
    def sopracciglia(s, a, f=None, su=0):
        """a > 0 arrabbiato, a < 0 preoccupato"""
        for d, b in s.sop:
            b.rotation_euler = (0, 0, d*a); b.location.y = s.r*(1.12+su); s._k(b, 'rotation_euler', f); s._k(b, 'location', f)
    def muovi(s, f=None, dx=0, dy=0, z=0, rx=0, ry=0, rz=0, sc=(1, 1, 1)):
        o = s.ob; o.location = s.casa + Vector((dx, dy, z)); o.rotation_euler = (rx, ry, rz); o.scale = sc
        for p in ('location', 'rotation_euler', 'scale'): s._k(o, p, f)

def scena(w=1080, h=1920, campioni=24, fps=30):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = campioni
    S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.render.resolution_x, S.render.resolution_y = w, h; S.render.fps = fps; S.render.use_persistent_data = True
    S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 96; S.view_settings.look = 'None'
    W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.55, .75, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .55
    l = bpy.data.objects.new('sole', bpy.data.lights.new('sole', 'SUN')); bpy.context.collection.objects.link(l); l.data.energy = 3.1; l.data.angle = .06; l.data.color = (1, .93, .8); l.rotation_euler = (math.radians(42), math.radians(-32), 0)
    bpy.ops.mesh.primitive_plane_add(size=80); m = mat('mare', '1C8FD0', .22, coat=.4); bpy.context.object.data.materials.append(m); t = m.node_tree
    n = t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 3
    c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Object'], n.inputs['Vector']); b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = .12
    t.links.new(n.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], t.nodes['Principled BSDF'].inputs['Normal'])
    n.inputs['W'].default_value = 0; n.inputs['W'].keyframe_insert('default_value', frame=0); n.inputs['W'].default_value = 3; n.inputs['W'].keyframe_insert('default_value', frame=fps*8)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); cam.data.lens = 50; S.camera = cam
    return S, cam

def guarda(cam, f, bersaglio, dist, inc=50, giro=0, scossa=0):
    """camera: inc = gradi dall'orizzonte (90 = dall'alto)"""
    b = Vector(bersaglio); i, g = math.radians(inc), math.radians(giro)
    p = b + dist*Vector((math.sin(g)*math.cos(i), -math.cos(g)*math.cos(i), math.sin(i)))
    if scossa: p += Vector([random.uniform(-scossa, scossa) for _ in range(3)])
    cam.location = p; cam.rotation_euler = (b-p).to_track_quat('-Z', 'Y').to_euler()
    if f is not None: cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)

def carica(rilievo, reg=os.path.join(QUI, 'reg.json'), solo=None):
    q = Quota(rilievo); return {r['n']: Regione(r['n'], r['p'], q) for r in json.load(open(reg)) if not solo or r['n'] in solo}
