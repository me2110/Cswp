"""The five solid parts of the intro coilover as one packed mesh: python3 coilover_mesh.py. Writes ../coilover-mesh.json for build.py.
The spring is not in it: ../coilover.js bends it from formulas, so it can change length."""
import base64, json, sys, tempfile
import numpy as np
sys.argv = [sys.argv[0], tempfile.mkdtemp()]
import models as m
sys.path.insert(0, str(m.SRC / 'part_viewer')); import build_viewer as bv
bv.TOL, bv.ANG = .1, .3; P, N, I = [], [], []
o = m.coil(); tube = m.mv(m.cyl(29, 15).cut(m.cyl(25.5, 15)), z=134.5); o['n'] = (m.val(m.W(obj=o['n'][0]).union(m.W(obj=tube))), 'RED')   # the thread inside the nut is never seen
for i, k in enumerate('crens'):
    q = bv.mesh(o[k][0]); n = len(P) // 3; P += [round(v / 10) for v in q['p']]; N += [v for j in range(0, len(q['n']), 3) for v in (*q['n'][j:j + 3], i)]; I += [n + v for v in q['i']]; print(k, len(q['i']) // 3, 'triangles')
b = lambda a, t: base64.b64encode(np.array(a, t).tobytes()).decode(); assert max(map(abs, P)) < 32767 and len(P) // 3 < 65536
f = m.HERE.parent / 'coilover-mesh.json'; f.write_text(json.dumps({'p': b(P, '<i2'), 'n': b(N, 'i1'), 'i': b(I, '<u2')})); print(f.stat().st_size // 1024, 'KB')
