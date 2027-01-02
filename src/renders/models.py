"""Meshes for the lesson renderings on the roadmap: python3 models.py <work dir> [lesson id ...]
Needs cadquery and shapely, and the me1670 and me1670-assets checkouts beside this repo. Parts come from the course's own models
where there is one. The rest are plain shapes made here for the picture. Z is up, in mm. render.py reads what this writes."""
import json, math, os, sys
from pathlib import Path
import cadquery as cq
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; SRC = ROOT / 'me1670/src'; ASSETS = ROOT / 'me1670-assets'
OUT, ONLY = Path(sys.argv[1]).resolve(), sys.argv[2:]; OUT.mkdir(parents=True, exist_ok=True)
os.environ['ME1670_ASSETS'] = str(ASSETS); sys.argv = [sys.argv[0], str(OUT)]
for d in ('quiz_splash', '.', 'variables_explainer', 'a1_combine_clickthrough', 'pro_u_joint'): sys.path.insert(0, str(SRC / d))
import parts as sp
W = cq.Workplane; V = cq.Vector; val = lambda s: s.val() if isinstance(s, W) else s
def rot(s, ax, a): return val(s).rotate(V(0, 0, 0), V(*{'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax]), a)
def mv(s, x=0, y=0, z=0): return val(s).translate(V(x, y, z))
def up(s): return rot(s, 'x', 90)                       # course parts are Y up
def rest(s, x=0, y=0):                                  # centered at x, y and standing on the ground
    s = val(s); b = s.BoundingBox(); return s.translate(V(x - b.center.x, y - b.center.y, -b.zmin))
def ck(n): return sp.checker(n)
def cyl(r, h, x=0, y=0, z=0): return W('XY').workplane(offset=z).center(x, y).circle(r).extrude(h)
def both(*s): return cq.Compound.makeCompound([val(x) for x in s])
def towards(az, el):                                    # the direction of the camera
    a, e = math.radians(az), math.radians(el); return V(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))


def why():
    arms, mot, prop = [], [], []
    for i, a in enumerate((45, 135, 225, 315)):
        x, y = 78 * math.cos(math.radians(a)), 78 * math.sin(math.radians(a))
        arms.append(rot(W('XY').box(78, 9, 6).translate((39, 0, 32)), 'z', a)); arms.append(cyl(3, 32, x, y)); mot.append(cyl(9, 15, x, y, 30))
        b = W('XY').ellipse(23, 5).extrude(1.6); b = val(b).translate(V(25, 0, 0)); b2 = rot(b, 'z', 180)
        for q in (b, b2): prop.append(mv(rot(q, 'z', a + 35 + 50 * i), x, y, 47))
        prop.append(cyl(4, 5, x, y, 45))
    body = W('XY').box(62, 40, 18).edges('|Z').fillet(12).edges('>Z').fillet(5).translate((0, 0, 35))
    lens = W('XZ').workplane(offset=17).center(0, 32).circle(7).extrude(9)
    return {'body': (body, 'WHITE'), 'arms': (both(*arms), 'DARK'), 'mot': (both(*mot), 'STEEL'), 'prop': (both(*prop), 'BLUE'), 'lens': (lens, 'DARK')}, -72, 30, .9
def flow():
    h = W('XZ').polyline([(9, 0), (36, 0), (36, 9), (17, 9), (17, 34), (15, 36), (9, 36)]).close().revolve(360, (0, 0, 0), (0, 1, 0))
    h = h.cut(W('XY').polarArray(27, 0, 360, 6).circle(3.6).extrude(20))
    t = W('XY').sketch().rect(72, 50).vertices().fillet(9).finalize().extrude(28, taper=-5).faces('<Z').edges().fillet(4).faces('>Z').shell(-3).union(cyl(6, 20, 0, 0, 2).cut(cyl(2.5, 20, 0, 0, 5)))
    return {'hub': (rest(h, -44, 6), 'STEEL'), 'tray': (rest(t, 44, -4), 'BLUE')}, -72, 34, .88
def sel():
    b = W('XY').box(84, 54, 16, centered=(True, True, False)).edges('|Z').fillet(9).union(cyl(20, 34)).faces('<Z').workplane().hole(22)
    for x in (-32, 32): b = b.cut(cyl(4.5, 20, x, 0))
    ring = cyl(19.7, .5, 0, 0, 34).cut(cyl(11.3, 2, 0, 0, 33))
    d = towards(-64, 30); r = V(-d.y, d.x, 0).normalized(); pl = cq.Plane(origin=(13 + 12 * d.x, -8 + 12 * d.y, 35 + 12 * d.z), xDir=r.toTuple(), normal=d.toTuple())
    arrow = [(0, 0), (0, -27), (6.2, -21.2), (10.6, -31), (15, -29), (10.8, -19.4), (19, -19.4)]
    return {'part': (b, 'STEEL'), 'face': (ring, 'GLOW'), 'cur': (W(pl).polyline([(.8 * a, .8 * b) for a, b in arrow]).close().extrude(3), 'DARK')}, -64, 30, .82
def sk():
    a = [(0, 0), (100, 0), (100, 70), (72, 70), (72, 42), (28, 42), (28, 70), (0, 70)]; tube = []
    def line(p, q):
        v = V(q[0] - p[0], q[1] - p[1], 0); return cq.Solid.makeCylinder(1.1, v.Length, V(*p, 0), v)
    for p, q in zip(a, a[1:] + a[:1]):
        if p != (72, 42): tube.append(line(p, q))
    arc = W('XY').moveTo(28, 42).threePointArc((50, 20), (72, 42)); tube.append(W(cq.Plane(origin=(28, 42, 0), normal=(0, -1, 0))).circle(1.1).sweep(arc))
    face = W('XY').moveTo(0, 0).lineTo(100, 0).lineTo(100, 70).lineTo(72, 70).lineTo(72, 42).threePointArc((50, 20), (28, 42)).lineTo(28, 70).lineTo(0, 70).close().extrude(.4)
    pts = [cq.Solid.makeSphere(2.4, V(0, 0, 0), V(0, 0, 1), -90, 90, 360).translate(V(*p, 0)) for p in a]
    return {'line': (rest(up(both(*tube))), 'INK'), 'face': (mv(rest(up(face)), z=2.4), 'LAV'), 'pts': (rest(up(both(*pts))), 'DARK')}, -66, 16, .8
def bf():
    import basics_parts as b
    s = lambda n: b.PARTS[n]()['solid']
    return {'ext': (rest(s('extrude'), -34, 22), 'STEEL'), 'rev': (rest(rot(s('revolve'), 'z', 0), 24, 30), 'BRASS'), 'shell': (rest(s('shell'), -20, -30), 'BLUE'), 'spring': (rest(s('sweep'), 36, -22), 'DARK')}, -66, 36, .9
def pr(): return {'rod': (rest(rot(rot(ck('qs-coilover-piston-rod'), 'y', 90), 'z', 40)), 'STEEL')}, -75, 28, .84
def pn(): return {'nut': (rest(ck('qs-coilover-preload-nut')), 'RED')}, -62, 38, .8
def cy(): return {'cyl': (rest(rot(rot(ck('qs-coilover-cylinder'), 'y', 90), 'z', 30)), 'BLUE')}, -75, 28, .86
def ss(): return {'seat': (rest(rot(ck('qs-coilover-spring-seat'), 'z', 215)), 'DARK')}, -62, 40, .82
def re(): return {'end': (rest(rot(up(ck('qs-coilover-rod-end')), 'z', 65)), 'STEEL')}, -62, 24, .82
def sp_(): return {'spring': (rest(rot(ck('qs-coilover-spring'), 'z', 28)), 'WHITE')}, -75, 28, .88
def vb(): return {'block': (rest(rot(up(ck('a1-vblock')), 'z', 0)), 'STEEL')}, -52, 26, .82
def pm():
    flange = lambda: cyl(30, 9).cut(W('XY').polarArray(22, 45, 360, 4).circle(3.4).extrude(9))
    t = W('XY').center(-48, 0).circle(17).revolve(90, (48, 0, 0), (48, 1, 0)); bore = W('XY').center(-48, 0).circle(11).revolve(90, (48, 0, 0), (48, 1, 0))
    t = val(t); b = t.BoundingBox(); k = 1 if b.zmax > 1 else -1                      # elbow in the XZ plane about (0, 0, 0)
    if k < 0: t, bore = rot(t, 'x', 180), rot(bore, 'x', 180)
    bore = val(bore); f2 = mv(rot(flange(), 'y', 90), 0, 0, 48); f1 = mv(flange(), -48, 0, -9)
    s = W(obj=t).union(W(obj=f1)).union(W(obj=f2)).cut(W(obj=bore)).cut(cyl(11, 10, -48, 0, -9)).cut(W('YZ').center(0, 48).circle(11).extrude(12))
    return {'fit': (rest(rot(s, 'z', -30)), 'BLUE')}, -62, 24, .84
def yk(): return {'yoke': (rest(up(ck('a1-yoke'))), 'BLUE')}, -56, 20, .82
def yt():
    d = sp.assembly(); return {'block': (rest(up(d['block'])), 'STEEL'), 'yoke': (mv(up(d['yoke']), z=-up(d['block']).BoundingBox().zmin), 'BLUE')}, -76, 14, .86
def yd(): return {'new': (rest(rot(up(ck('a1-yoke-arch')), 'z', -12), 26, -30), 'ORANGE'), 'old': (rest(rot(up(ck('a1-yoke')), 'z', -12), -34, 34), 'BLUE')}, -66, 20, .88
def th(): return {'screw': (rest(rot(rot(ck('a1-thumbscrew'), 'x', 90), 'z', 62)), 'DARK')}, -80, 30, .8
def link(n, l=90, r=16, h=12):
    return W('XY').slot2D(l + 2 * r, 2 * r).extrude(h).translate((l / 2, 0, 0)).cut(cyl(6, h)).cut(cyl(6, h, l)).faces('>Z').edges('not(%CIRCLE)').chamfer(.8)
def mt():
    a, b = rot(link(1), 'z', 155), mv(rot(link(2), 'z', 8), z=12.4); pin = lambda x, y, z: cyl(6, 27, x, y, z).union(cyl(9.5, 4, x, y, z + 25))
    e = math.radians(155); f = math.radians(8)
    return {'a': (a, 'BLUE'), 'b': (b, 'ORANGE'), 'p': (both(pin(0, 0, 0), cyl(6, 14, 90 * math.cos(e), 90 * math.sin(e)).union(cyl(9.5, 4, 90 * math.cos(e), 90 * math.sin(e), 12.5)), pin(90 * math.cos(f), 90 * math.sin(f), 0)), 'STEEL')}, -80, 40, .9
def va():
    d = sp.assembly(); z = -up(d['block']).BoundingBox().zmin; return {'block': (mv(up(d['block']), z=z), 'STEEL'), 'yoke': (mv(up(d['yoke']), z=z), 'ORANGE'), 'screw': (mv(up(d['screw']), z=z), 'DARK')}, -58, 20, .92
def ad():
    base = W('XY').box(110, 56, 10, centered=(True, True, False)).edges('|Z').fillet(6)
    for x in (-34, 34): base = base.union(W('YZ').workplane(offset=x - 6).moveTo(-20, 10).lineTo(-15, 52).threePointArc((0, 67), (15, 52)).lineTo(20, 10).close().extrude(12))
    ax = lambda r, x0, l: W('YZ').workplane(offset=x0).center(0, 52).circle(r).extrude(l)
    base = base.cut(ax(8, -60, 120))
    for x in (-48, 48):
        for y in (-20, 20): base = base.cut(cyl(3, 12, x, y))
    ph = 40; arm = mv(rot(rot(link(1, 46, 11, 9), 'y', 90), 'x', 180 + ph), 52, 0, 52); c, s = math.cos(math.radians(ph)), math.sin(math.radians(ph))
    drum = ax(17, -26, 52).edges().chamfer(1.5); b = arm.BoundingBox(); y, z = (b.ymin if abs(b.ymin) > abs(b.ymax) else b.ymax), b.zmax - 52
    y, z = math.copysign(abs(y) - 11, y), z - 11
    knob = W('YZ').workplane(offset=61).center(y, 52 + z).circle(7).extrude(30).edges().fillet(2)
    return {'base': (base, 'STEEL'), 'shaft': (both(ax(7.8, -46, 107)), 'DARK'), 'drum': (drum, 'BLUE'), 'arm': (arm, 'ORANGE'), 'knob': (knob, 'DARK')}, -48, 24, .88
def spur(z, m=3, face=14, bore=8):
    """An involute gear, 20 degree pressure angle, with a tooth centered on +x."""
    rp, rb, ra, rf = m * z / 2, m * z / 2 * math.cos(math.radians(20)), m * z / 2 + m, m * z / 2 - 1.2 * m; inv = lambda a: math.tan(a) - a; pts = []
    half = math.pi / 2 / z * .97 + inv(math.radians(20))
    for i in range(z):
        c = 2 * math.pi * i / z; f = []
        for k in range(8):
            r = max(rb, rf) + (ra - max(rb, rf)) * k / 7; f.append((r, half - inv(math.acos(min(1, rb / r)))))
        for r, a in [(rf, f[0][1])] + f: pts.append((r * math.cos(c - a), r * math.sin(c - a)))
        for r, a in f[::-1] + [(rf, f[0][1])]: pts.append((r * math.cos(c + a), r * math.sin(c + a)))
    g = W('XY').polyline(pts).close().extrude(face); return g.union(cyl(bore * 1.8, face + 8)).cut(cyl(bore, face + 8)), rp
def ge():
    a, ra = spur(16); b, rb = spur(28); d = ra + rb; t = math.radians(20)
    # a tooth of the first gear points at the second. The second shows a gap there.
    a = rot(a, 'z', 20); b = rot(b, 'z', 200 + 180 / 28); return {'a': (a, 'BRASS'), 'b': (mv(b, d * math.cos(t), d * math.sin(t)), 'STEEL')}, -72, 42, .92
def gt():
    d = sp.gears(); z = -min(s.BoundingBox().zmin for s in d.values()); return {k: (mv(s, z=z), {'input': 'WHITE', 'middle': 'BLUE', 'output': 'WHITE'}[k]) for k, s in d.items()}, -70, 34, .88
def fa():
    half = cq.Solid.makeBox(200, 100, 200, V(-100, 0, -100)); k = lambda s: val(s).intersect(half)
    lo = W('XY').box(96, 60, 34, centered=(True, True, False)).cut(cyl(5.2, 34)); hi = W('XY').box(96, 60, 24, centered=(True, True, False)).translate((0, 0, 34)).cut(cyl(6.6, 60)).cut(cyl(10.5, 20, 0, 0, 47))
    th = [(0, 6)]; z = 6
    while z < 32: th += [(4.9, z + .1), (6, z + .8), (6, z + 1.1), (4.9, z + 1.8)]; z += 1.9
    scr = W('XZ').polyline(th + [(6, z + .3), (6, 47), (9, 47), (9, 58.2), (8.2, 59), (0, 59)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).cut(W('XY').workplane(offset=53).polygon(6, 11).extrude(10))
    return {'lo': (k(lo), 'BLUE'), 'hi': (k(hi), 'STEEL'), 'screw': (scr, 'DARK')}, -72, 24, .86
def wv():
    import valve_model as m; o = {}; x = 0
    for n in (.5, .75, 1.):
        v = m.variables(n); w = v['BodyLength'] * 25.4; x += w / 2 * .92
        for k, f, c in (('body', m.body, 'BRASS'), ('stem', m.stem, 'STEEL'), ('handle', m.handle, 'BLUE'), ('nut', m.nut, 'STEEL')):
            s = rot(val(f(v)).scale(25.4), 'z', -38); o[f'{k}{n}'] = (mv(s, x, -x * .25, v['BodyAF'] * 12.7), c)
        x += w / 2 * .92 + 6
    return o, -78, 26, .94
def bo():
    """The two plate mold of the Boolean operations explainer, cut on its center plane."""
    src = (SRC / 'boolean_explainer/boolean_model.py').read_text(); a, b = src.index('LX, LY, WALL, DRAFT'), src.index('def build():'); g = {'W': W, 'cq': cq, 'math': math, 'SHRINK': 1.005}; exec(src[a:b], g)
    raw = g['outline']().intersect(g['profile']()); inner = g['outline'](2.).intersect(g['profile'](2.))
    rim = [e for e in raw.val().Edges() if e.Center().z > 5 and not any(abs(q.z) < .5 for q in (e.startPoint(), e.endPoint()))]
    cover = raw.newObject(rim).fillet(2.5).cut(inner).union(g['bosses'](inner)).cut(g['boss_pins']())
    A = W('XY').box(130, 84, 40, centered=(True, True, False)).cut(cover); cav, core = sorted(val(A).Solids(), key=lambda s: -s.Volume()); B = W('XY').box(130, 84, 24, centered=(True, True, False)).translate((0, 0, -24)).union(W(obj=core))
    half = cq.Solid.makeBox(400, 100, 400, V(-200, 0, -200)); k = lambda s, z: mv(val(s).intersect(half), z=z + 24)
    return {'a': (k(cav, 52), 'STEEL'), 'c': (k(cover, 27), 'BLUE'), 'b': (k(B, 0), 'STEEL')}, -70, 12, .9
def hp():
    import remote_mold as m; r = m.mold(); b = up(r['bfinal']); a = rot(up(r['aside']), 'x', 180); a = rest(rot(a, 'z', 0), 0, 62); bb = rest(b, 0, -58)
    c = mv(rest(up(r['cover']), 0, -58), z=62); return {'a': (a, 'STEEL'), 'b': (bb, 'STEEL'), 'c': (c, 'BLUE')}, -64, 38, .92
def cv():
    """The cover that Cavity makes, upside down so its posts show, with the side core and the two ejector pins that shape it."""
    sys.path.insert(0, str(SRC / 'a2_cavity')); import cavity_mold as m; t = m.tools(); low = lambda q: rot(up(q), 'x', 180)
    return {'c': (rest(low(m.covers()['hot']), 0, 24), 'BLUE'), 's': (rest(up(t['side-core']), -46, -44), 'RED'), 'p': (rest(rot(t['ejector-pin-1'], 'z', 90), 42, -36), 'STEEL'), 'q': (rest(rot(t['ejector-pin-2'], 'z', 90), 42, -52), 'STEEL')}, -72, 42, .9
def rp():
    """The gripper of the Replace Components lesson, with the two fingers that hold a tennis ball."""
    sys.path[:0] = [str(SRC / 'robot_arm'), str(SRC / 'window_tutorials/replace_part')]; import arm, stages; y, s = .552, arm.screw(); f = val(arm.ball_finger())
    o = {'palm': (val(arm.palm()), 'STEEL'), 'f': (both(mv(f, y=y), mv(rot(f, 'y', 180), y=y)), 'ORANGE'), 's': (both(*[mv(rot(s, 'x', -90), a, .852, b) for a in (1.95, -1.95) for b in (.3, -.3)]), 'DARK'), 'b': (cq.Solid.makeSphere(arm.BALL / 2, V(0, 0, 0), V(0, 0, 1), -90, 90, 360).translate(V(0, y + 1.315, 0)), 'TENNIS'), 'm': (mv(rot(rot(stages.seam(arm.BALL / 2), 'x', 35), 'z', 20), y=y + 1.315), 'WHITE')}
    o = {k: (val(q).scale(25.4), c) for k, (q, c) in o.items()}; z = -min(q.BoundingBox().zmin for q, _ in o.values()); return {k: (rot(mv(q, z=z), 'z', 180), c) for k, (q, c) in o.items()}, -62, 30, .9
def sheet(lesson, size, block):
    """The finished sheet of a drawing lesson without its title block, which has the Georgia Tech logo. Sizes are fractions of the picture."""
    from PIL import Image, ImageDraw
    im = Image.open(ASSETS / f'Canvas Build/player-figures/a2/{lesson}/plan.png').convert('RGB'); w, h = im.size; x0, y0, x1, y1 = block
    ImageDraw.Draw(im).rectangle((x0 * w, y0 * h, x1 * w, y1 * h), fill='white'); im = im.crop((0, 0, w, int(size * h))); f = OUT / f'{lesson}.png'; im.save(f); return str(f)
def arm_(boom=False):
    """The robot arm of me1670 src/robot_arm, without its can. boom: the 12 explode steps of the lesson."""
    sys.path.insert(0, str(SRC / 'robot_arm')); import arm; arm.build(); P, f = arm.place(); P = arm.explode(P, f) if boom else P; g = {}
    col = lambda n, i: 'DARK' if n == 'Screw' else 'ORANGE' if 'Cap' in n or n == 'Finger' else 'BLUE' if n in ('Upper Arm', 'Forearm') else 'STEEL'
    for n, i, L in P:
        if n[:3] != 'Can': g.setdefault(col(n, i), []).append(arm.PARTS[n][0].moved(L))
    o = {k.lower(): (both(*v).scale(25.4), k) for k, v in g.items()}; z = -min(q.BoundingBox().zmin for q, _ in o.values()); return {k: (mv(q, z=z), c) for k, (q, c) in o.items()}
def ex(): return arm_(True), -52, 22, .86
def ay():
    o = {k: (q.scale(.5), c) for k, (q, c) in arm_().items()}; return o, -60, 30, .66, {'img': sheet('assembly-drawing', .491, (.022, .429, .655, .473)), 'w': 620, 'at': [20, 30], 'a': 6}
def pd():
    sys.path.insert(0, str(SRC / 'robot_arm')); import arm; return {'w': (rest(rot(val(arm.wrist()).scale(25.4), 'z', 215)), 'ORANGE')}, -72, 40, .62, {'img': sheet('part-drawing', 1, (.021, .873, .655, .964)), 'w': 330, 'at': [10, -10], 'a': 6}
def uj():
    import importlib.util as u; s = u.spec_from_file_location('uj', SRC / 'pro_u_joint/model.py'); m = u.module_from_spec(s); s.loader.exec_module(m)
    P, _ = m.pose(35); S = {k: f() for k, f in m.PARTS.items()}; col = {'Frame': 'STEEL', 'End Yoke': 'BLUE', 'Middle Shaft': 'ORANGE', 'Cross': 'DARK'}
    o = {k: (up(m.placed(S[k.split('<')[0]], *P[k])), col[k.split('<')[0]]) for k in P}; z = -min(s.BoundingBox().zmin for s, _ in o.values()); return {k: (mv(s, z=z), c) for k, (s, c) in o.items()}, -66, 26, .9
def lg():
    d = {k: up(s) for k, s in sp.rail().items()}; z = -min(s.BoundingBox().zmin for s in d.values()); return {k: (mv(s, z=z), 'STEEL' if k == 'rail' else 'BLUE' if k == 'block' else 'DARK') for k, s in d.items()}, -56, 28, .88
def pencil(x, y, a, k=1.):
    """Lies on the ground, tip toward +x before the turn a."""
    hx = lambda r, x0, l: W('YZ').workplane(offset=x0).polygon(6, 2 * r).extrude(l); cone = lambda x0, x1, r0, r1: cq.Solid.makeCone(r0, r1, x1 - x0, V(x0, 0, 0), V(1, 0, 0))
    b = val(hx(4, -100, 100)); tip = cone(0, 13, 3.7, 1.1); lead = cone(13, 17, 1.1, .2); fer = cq.Solid.makeCylinder(3.9, 9, V(-109, 0, 0), V(1, 0, 0)); er = cq.Solid.makeCylinder(3.6, 7, V(-116, 0, 0), V(1, 0, 0))
    z = 4 * math.cos(math.pi / 6); f = lambda s: rot(rot(s, 'x', 30).translate(V(0, 0, z)).scale(k), 'z', a).translate(V(x, y, 0))
    return {'p1': (f(b), 'YELLOW'), 'p2': (f(tip), 'WOOD'), 'p3': (f(lead), 'DARK'), 'p4': (f(fer), 'STEEL'), 'p5': (f(er), 'RED')}
def oi():
    b = W('XZ').polyline([(-30, 0), (30, 0), (30, 16), (-12, 16), (-12, 34), (-20, 46), (-30, 46)]).close().extrude(22, both=True).cut(cyl(7, 20, 10, 0))
    return {'b': (rest(rot(b, 'z', -25)), 'WHITE'), **pencil(60, -42, 14, .9)}, -64, 32, .88
def cu():
    c = lambda s, x, y, a, z=0: mv(rot(W('XY').box(s, s, s, centered=(True, True, False)).edges().fillet(.6), 'z', a), x, y, z)
    return {'a': (c(38, -24, 10, 20), 'WHITE'), 'b': (c(26, 24, -4, -14), 'WHITE'), 'c': (c(18, -22, 10, 48, 38), 'WHITE'), **pencil(48, -36, 10, .8)}, -66, 28, .88
def cl():
    a = val(cyl(18, 48).edges().fillet(.6)); b = rot(cyl(12, 44).edges().fillet(.6), 'y', 90); return {'a': (mv(a, -26, 10), 'WHITE'), 'b': (rest(rot(b, 'z', 24), 26, 0), 'WHITE'), **pencil(50, -34, 10, .8)}, -66, 28, .88
def hb():
    b = W('XY').box(76, 34, 34, centered=(True, True, False)).cut(W('XZ').moveTo(4, 0).lineTo(4, 10).threePointArc((16, 22), (28, 10)).lineTo(28, 0).close().extrude(40, both=True)).union(cyl(12, 18, -20, 0, 34))
    return {'b': (rest(rot(b.edges().fillet(.5), 'z', -18)), 'WHITE'), **pencil(58, -46, 12, .85)}, -66, 28, .88
def dr(): return {'yoke': (rest(rot(up(ck('a1-yoke-arch')), 'z', -10)), 'ORANGE')}, -72, 40, .62, {'img': 'Canvas Build/build-figures/Yoke_RevA_Multiview.png', 'w': 330, 'at': [10, -10], 'a': 6}
def db(): return {'screw': (rest(rot(rot(ck('a1-thumbscrew'), 'x', 90), 'z', 50)), 'DARK')}, -76, 46, .66, {'img': 'Canvas Build/build-figures/Thumbscrew_Multiview.png', 'w': 300, 'at': [8, -6], 'a': 8}
def p3():
    shape = lambda o: W('XY').polyline([(-34, -20), (34, -20), (34, 6), (0, 32), (-34, 32)]).close().offset2D(8 + o, 'arc'); holes = lambda h, z, o: both(cyl(8 - o, h, -22, 18, z), cyl(8 - o, h, -22, -10, z), cyl(8 - o, h, 24, -10, z)); L = []
    for i in range(14):
        z = 6 + 1.8 * i; L += [shape(0).extrude(1.35).translate((0, 0, z)).cut(W(obj=holes(2, z, 0))), shape(-.45).extrude(.5).translate((0, 0, z + 1.33)).cut(W(obj=holes(2, z + 1, -.45)))]
    top = 6 + 1.8 * 14; n = W('XZ').polyline([(0, 0), (1.2, 0), (4.6, 6), (7, 6), (7, 13), (0, 13)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((28, 2, top))
    hot = W('XY').box(28, 22, 14, centered=(True, True, False)).edges().chamfer(1).translate((24, 2, top + 13)); fin = [cyl(11, 2.4, 28, 2, top + 32 + 5 * i) for i in range(4)]; tube = cyl(4, 34, 28, 2, top + 26)
    return {'bed': (W('XY').box(150, 116, 6, centered=(True, True, False)).edges('|Z').fillet(6), 'DARK'), 'part': (both(*L), 'ORANGE'), 'noz': (n, 'BRASS'), 'hot': (hot, 'STEEL'), 'fin': (both(tube, *fin), 'STEEL')}, -64, 26, .92
def cf(): return pencil(62, -44, 12, .85), -62, 34, .86, {'mouse': 1}      # render.py models the mouse as a smooth surface


def coil():
    """The assembled coilover, Z along its axis, as me1670 window_tutorials/qs_assembly/parts.js leaves it: 398 mm end to end."""
    return {'c': (ck('qs-coilover-cylinder'), 'BLUE'), 'r': (mv(ck('qs-coilover-piston-rod'), z=-148), 'STEEL'), 'e': (mv(rot(ck('qs-coilover-rod-end'), 'x', -90), z=-133), 'STEEL'),
            's': (mv(rot(ck('qs-coilover-spring-seat'), 'x', 180), z=-118), 'DARK'), 'n': (mv(rot(ck('qs-coilover-preload-nut'), 'y', 180), z=150), 'RED')}
SEAT, NUT = -126.5, 134.          # the spring sits between these two faces
def as_():
    o = coil(); g = ck('qs-coilover-spring'); b = g.BoundingBox(); k = (NUT - SEAT) / b.xlen
    o['g'] = (g.transformGeometry(cq.Matrix([[0, 0, 1, 0], [0, 1, 0, 0], [k, 0, 0, SEAT - k * b.xmin]])), 'WHITE'); lay = lambda q: rot(rot(q, 'y', 90), 'z', 28)
    o = {a: (lay(q), c) for a, (q, c) in o.items()}; z = -min(q.BoundingBox().zmin for q, _ in o.values()); return {a: (mv(q, z=z), c) for a, (q, c) in o.items()}, -75, 28, .92


def bt():
    """Bottle, cap and retainer at the open pose, from me1670 src/pro_bottle_retainer. The top of the bottle fills the picture."""
    sys.path.insert(0, str(SRC / 'pro_bottle_retainer')); import bottle_model as b, stages as g
    A = g.A; pose = b.OPEN; e = b.ends((*pose[:2], math.radians(pose[2]))); m = b.RET['hd']; pts = [b.bez(*e, m, i / 24) for i in range(25)]; a0 = e[1]; w, t = b.RET['w'], b.RET['t']
    path = cq.Edge.makeSpline([V(*q, 0) for q in pts])
    strap = W(cq.Plane(origin=(*pts[0], 0), xDir=(0, 0, 1), normal=(math.cos(a0), math.sin(a0), 0))).rect(w, t).sweep(W(obj=cq.Wire.assembleEdges([path])))
    P = lambda s: val(s).rotate(V(0, 0, 0), V(0, 0, 1), pose[2]).translate(V(pose[0], pose[1], 0)); cut = cq.Solid.makeBox(200, 120, 200, V(-100, -78, -100))
    o = {'b': (val(A['b7']).intersect(cut), 'BLUE'), 'c': (P(A['c8']), 'WHITE'), 'r': (both(A['r0b'], P(A['r1b']), strap), 'ORANGE')}
    return {k: (rot(mv(up(s), z=78), 'z', 12), c) for k, (s, c) in o.items()}, -78, 14, .9
def fb():
    """The coilover without its spring, so the boot shows."""
    import importlib.util as u; d = SRC / 'pro_flexible_boot'; sys.path.insert(0, str(d)); s = u.spec_from_file_location('fbm', d / 'model.py'); m = u.module_from_spec(s); s.loader.exec_module(m)
    o = coil(); o['b'] = (mv(m.boot(133), z=-133), 'ORANGE'); lay = lambda q: rot(rot(q, 'y', 90), 'z', 28); o = {a: (lay(q), c) for a, (q, c) in o.items()}
    z = -min(q.BoundingBox().zmin for q, _ in o.values()); return {a: (mv(q, z=z), c) for a, (q, c) in o.items()}, -75, 28, .92

def cs():
    """Three keys with the letters the Set Up SOLIDWORKS lesson uses, S, D and E."""
    o = {}
    for i, (t, c) in enumerate((('S', 'WHITE'), ('D', 'BLUE'), ('E', 'ORANGE'))):
        cap = W('XY').rect(18, 18).workplane(offset=9).rect(13.5, 13.5).loft().edges().fillet(1.2); let = W('XY', origin=(0, 0, 8.7)).text(t, 9, .8, combine=False)
        o[f'k{i}'] = (rot(mv(val(cap), x=20 * (i - 1)), 'z', 18), c); o[f'l{i}'] = (rot(mv(both(*let.vals()), x=20 * (i - 1)), 'z', 18), 'DARK' if c == 'WHITE' else 'WHITE')
    return o, -90, 42, .88


DARK = ('sp', 'oi', 'cu', 'cl', 'hb', 'cf', 'gt')          # white parts, on a blue ground so their edges show
S = {'why': why, 'flow': flow, 'sel': sel, 'sk': sk, 'bf': bf, 'pr': pr, 'pn': pn, 'cy': cy, 'ss': ss, 're': re, 'sp': sp_, 'as': as_, 'vb': vb, 'pm': pm, 'yk': yk, 'yt': yt, 'yd': yd, 'th': th, 'mt': mt, 'va': va,
     'ad': ad, 'ge': ge, 'gt': gt, 'fa': fa, 'wv': wv, 'bo': bo, 'hp': hp, 'cv': cv, 'rp': rp, 'ex': ex, 'ay': ay, 'pd': pd, 'uj': uj, 'bt': bt, 'fb': fb, 'lg': lg, 'oi': oi, 'cu': cu, 'cl': cl, 'hb': hb, 'cf': cf, 'dr': dr, 'db': db, 'p3': p3, 'cs': cs}
if __name__ == '__main__':
    for n in ONLY or S:
        try:
            r = S[n](); d = OUT / n; d.mkdir(exist_ok=True); [f.unlink() for f in d.glob('*.stl')]
            for k, (s, c) in r[0].items(): cq.exporters.export(W(obj=val(s)), str(d / f'{k}.stl'), tolerance=.03, angularTolerance=.12)
            (d / 'scene.json').write_text(json.dumps({'dark': n in DARK, 'body': {k: c for k, (_, c) in r[0].items()}, 'az': r[1], 'el': r[2], 'fill': r[3], **(r[4] if len(r) > 4 else {})})); print(n, flush=True)
        except Exception as e: print('!!', n, repr(e)[:300], flush=True)
