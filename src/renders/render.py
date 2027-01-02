"""Ray traces the lesson pictures of the roadmap: python3 render.py <work dir of models.py> <out dir> [--draft|--large] [lesson id ...]
Needs bpy (Blender 5 as a pip wheel). Same studio as src/quiz_splash/render.py in me1670, in the site's muted blue."""
import bpy, glob, json, math, os, sys
from mathutils import Matrix, Vector
A = [a for a in sys.argv[1:] if a[:2] != '--']; DRAFT = '--draft' in sys.argv; WORK, OUT, ONLY = A[0], os.path.abspath(A[1]), A[2:]
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../me1670-assets'); W, H = (320, 200) if DRAFT else (900, 562) if '--large' in sys.argv else (448, 280)
# base color, metallic, roughness
F = {'STEEL': ((.42, .45, .49), .85, .27), 'DARK': ((.075, .08, .095), .6, .3), 'BLUE': ((.075, .17, .30), .3, .26), 'ORANGE': ((.62, .13, .012), .1, .32), 'BRASS': ((.55, .34, .09), .9, .24), 'WHITE': ((.80, .80, .78), 0, .36), 'RED': ((.42, .03, .02), .3, .28),
     'LAV': ((.33, .42, .60), 0, .5), 'INK': ((.02, .09, .35), 0, .35), 'GLOW': ((.80, .13, .0), 0, .9), 'YELLOW': ((.80, .42, .02), 0, .3), 'TENNIS': ((.52, .66, .045), 0, .6), 'WOOD': ((.66, .43, .22), 0, .6)}
bpy.context.preferences.view.show_splash = False


def material(k):
    c, metal, rough = F[k]; m = bpy.data.materials.new(k); m.use_nodes = True; n = m.node_tree.nodes; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    v = n.new('ShaderNodeBevel'); v.samples = 6; v.inputs['Radius'].default_value = .007; m.node_tree.links.new(v.outputs['Normal'], b.inputs['Normal']); return m


def area(loc, size, power):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector((0, 0, .3)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)


def mouse():
    """A computer mouse as one smooth surface with grooves for the buttons, and a wheel."""
    nu, nv, P, Q = 160, 200, [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            r, t = i / nu, 2 * math.pi * j / nv; c, s = math.cos(t), math.sin(t); w = (abs(c) ** 2.5 + abs(s) ** 2.5) ** (-1 / 2.5); x, y = r * w * c, r * w * s
            X = 56 * x; Y = 32 * y * (1 - .10 * math.sin(math.pi * (x * .5 + .5)) + .04 * x); h = 34 * (1 - .28 * (x - -.25) ** 2) - 6 * x; z = 5 + (h - 5) * max(0, 1 - r ** 3.2) ** .5
            g = lambda d: 1.5 * math.exp(-(d / .55) ** 2)
            if x > .06 or abs(X - 2) < 1.6: z -= g(X - 2) + (g(Y) if X > 2 else 0)
            P.append((X, Y, max(z, 0)))
    for j in range(nv):
        for i in range(nu): a = j * (nu + 1) + i; Q.append((a, a + 1, a + nu + 2, a + nu + 1))
    n = len(P); P += [(P[j * (nu + 1) + nu][0], P[j * (nu + 1) + nu][1], 0) for j in range(nv + 1)]; Q += [(j * (nu + 1) + nu, n + j, n + j + 1, (j + 1) * (nu + 1) + nu) for j in range(nv)]
    m = bpy.data.meshes.new('mouse'); m.from_pydata(P, [], Q); m.update(); o = bpy.data.objects.new('mouse', m); bpy.context.collection.objects.link(o); m.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=7.5, minor_radius=3.4, location=(27, 0, 25.5), rotation=(math.pi / 2, 0, 0), major_segments=64, minor_segments=24); w = bpy.context.object; w.data.transform(w.matrix_basis); w.matrix_basis = Matrix.Identity(4); w.data.shade_smooth()
    R = Matrix.Rotation(math.radians(-28), 4, 'Z'); [q.data.transform(R) for q in (o, w)]; o.data.materials.append(bpy.data.materials.get('WHITE') or material('WHITE')); w.data.materials.append(bpy.data.materials.get('DARK') or material('DARK')); return [o, w]


def scene(name):
    c = json.load(open(f'{WORK}/{name}/scene.json')); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; obs = []
    for f in sorted(glob.glob(f'{WORK}/{name}/*.stl')):
        k = c['body'][os.path.basename(f)[:-4]]; bpy.ops.wm.stl_import(filepath=f); o = bpy.context.selected_objects[0]; bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-4); bpy.ops.object.mode_set(mode='OBJECT')
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(24)); o.data.materials.append(bpy.data.materials.get(k) or material(k)); obs.append(o)
    if c.get('mouse'): obs += mouse()
    P = [v.co.copy() for o in obs for v in o.data.vertices]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)])
    k = 2 / (hi - lo).length; M = Matrix.Scale(k, 4) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    for o in obs: o.data.transform(M)
    P = [M @ p for p in P][::max(1, len(P) // 20000)]
    F['GROUND'] = ((.10, .165, .25) if c.get('dark') else (.66, .72, .79), 0, .5); bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(material('GROUND'))
    if c.get('img'):      # the part stands on its own drawing
        im = bpy.data.images.load(os.path.join(ASSETS, c['img'])); w = c['w'] * k; h = w * im.size[1] / im.size[0]; bpy.ops.mesh.primitive_plane_add(size=1, location=(c['at'][0] * k, c['at'][1] * k, -.0)); s = bpy.context.object; s.scale = (w, h, 1); s.rotation_euler.z = math.radians(c['az'] + 90 + c['a']); s.location.z = .004
        m = bpy.data.materials.new('sheet'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .7; m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color']); s.data.materials.append(m)
        for o in obs: o.data.transform(Matrix.Translation((0, 0, .005)))
    a, e = math.radians(c['az']), math.radians(c['el']); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); q = d.to_track_quat('Z', 'Y'); R = q.to_matrix().transposed()
    cam = bpy.data.cameras.new('c'); cam.lens = 85; cam.sensor_width = 36; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; co.rotation_euler = q.to_euler()
    tx, ty = 18 / 85, 18 / 85 * H / W; L = [R @ p for p in P]; dist, cx, cy = 8, 0, 0
    for _ in range(40):   # center the part and set the distance that fills the frame
        u = [(p.x - cx) / (dist - p.z) for p in L]; v = [(p.y - cy) / (dist - p.z) for p in L]; cx += (max(u) + min(u)) / 2 * dist; cy += (max(v) + min(v)) / 2 * dist; dist *= max((max(u) - min(u)) / (2 * tx), (max(v) - min(v)) / (2 * ty)) / c['fill']
    co.location = q @ Vector((cx, cy - .02 * dist * ty, dist)); f = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-f.y, f.x, 0)); z = lambda h: Vector((0, 0, h))
    area(f * 1.2 - s * 3.2 + z(3.6), (2.6, 2.6), 200); area(f + s * 3.6 + z(1.8), (1.4, 3), 80); area(-f * 3 + z(3.2), (4, 1.2), 170)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; g = w.node_tree.nodes['Background'].inputs; g[0].default_value = (.84, .89, .96, 1); g[1].default_value = .45 if c.get('dark') else .6
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24 if DRAFT else 36; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .3
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)


for n in ONLY or sorted(os.path.basename(p) for p in glob.glob(f'{WORK}/*') if os.path.isdir(p)): scene(n); print('rendered', n, flush=True)
