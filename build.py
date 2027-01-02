"""Build index.html, exam/index.html and quest/index.html from src/. Run: python3 build.py"""
import base64, json, pathlib, re
SRC = pathlib.Path(__file__).parent / 'src'
MATE = ('Width', 'Gear', 'Screw')
RELATION = ('Midpoint', 'Vertical', 'Equal', 'Symmetric', 'Concentric', 'Tangent')
data = json.loads((SRC / 'skills.json').read_text(encoding='utf8'))
skills, use = {}, {}
buddy = json.loads((SRC / 'buddy.json').read_text(encoding='utf8'))
BUDDY_CMD = {h: c for c in buddy for h in [c['h']] + [s['h'] for s in c['s']]}
for c in buddy: c['k'] = []
for t in data['topics']:
    for i, s in enumerate(t['skills']):
        key, name = f"{t['id']}-{i}", s['name']
        if t['id'] == 'mates' or (t['id'] == 'advmates' and name in MATE): name += ' mate'
        if t['id'] == 'relations' and name in RELATION: name += ' relation'
        skills[key] = [name, {'CSWA': 1, 'CSWP': 2, 'both': 3}[s['exam']], s['what']]
        # 'clicks' names the Modeling Buddy sequences that show the skill. The first one is the link.
        for h in s.get('clicks', '').split():
            assert h in BUDDY_CMD, f'{h} is not in src/buddy.json. Run buddy.cjs.'
            if key not in BUDDY_CMD[h]['k']: BUDDY_CMD[h]['k'].append(key)
        if s.get('clicks'): skills[key].append(s['clicks'].split()[0])
        # CODE:level. F teaches it, V shows it, R practices it, T uses it in an assignment (a side quest).
        for c in s['lessons'].split():
            code, level = c.split(':'); code = code.split('#')[0]
            if level in 'FVRT':
                keys = use.setdefault(code, {}).setdefault(level, [])
                if key not in keys: keys.append(key)
MIME = {'.webp': 'image/webp', '.svg': 'image/svg+xml'}
pics = {f.stem: f'data:{MIME[f.suffix]};base64,' + base64.b64encode(f.read_bytes()).decode()
        for f in sorted((SRC / 'pictures').iterdir()) if f.stem != 'gear-build'}
files = {f.stem: f.name for f in sorted((SRC / 'pictures').iterdir())}
gears = re.sub(r' xmlns="[^"]+"', '', (SRC / 'pictures/gear-build.svg').read_text())
js = f'const SK={json.dumps(skills)},USE={json.dumps(use)},PICS={json.dumps(files)},GEARS={json.dumps(gears)},BUDDY={json.dumps(buddy)};'
page = (SRC / 'page.html').read_text(encoding='utf8')
assert page.count('/*DATA*/') == 1
out = pathlib.Path(__file__).parent / 'index.html'
out.write_text(page.replace('/*DATA*/', js), encoding='utf8')
mesh = (SRC / 'coilover-mesh.json').read_text(); code = (SRC / 'coilover.js').read_text(encoding='utf8'); assert code.count('/*MESH*/null') == 1
(out.parent / 'coilover.js').write_text(code.replace('/*MESH*/null', mesh), encoding='utf8')
on = re.findall(r"^\['([\w-]+)','.*?',[TXRP],'", page, re.M); pic = {f.stem for f in (out.parent / 'roadmap').glob('*.webp')}
assert set(on) == pic, f'roadmap/ needs one picture for each lesson. See src/renders/README.md: {sorted(set(on) ^ pic)}'
print(f'index.html {out.stat().st_size // 1024} KB, {len(skills)} skills, {len(pics)} pictures, {len(buddy)} Modeling Buddy commands')

# timed exams: one page, drawings stay beside it in exam/drawings/
QUEST = {'screw-bit': 'sb', 'hex-key': 'hk', 'tank': 'tk', 'bearing-cage': 'bc', 'brake-rotor': 'br'}
ex = json.loads((SRC / 'exams.json').read_text(encoding='utf8'))
for e in ex['exams']:
    e['quest'] = QUEST[e['id']]
    for q in e['q']:
        assert all(len(v['v']) == len(e['letters']) and v['a'] > 0 for v in q['bank']), e['id']
        for d in q['d']: assert (out.parent / f'exam/drawings/{d}.png').exists() and ex['alt'][d], d
js = f"const EXAMS={json.dumps(ex['exams'])},ALT={json.dumps(ex['alt'])},PIC={json.dumps({e['pic']: pics[e['pic']] for e in ex['exams']})};"
page = (SRC / 'exam.html').read_text(encoding='utf8')
assert page.count('/*DATA*/') == 1
(out.parent / 'exam/index.html').write_text(page.replace('/*DATA*/', js), encoding='utf8')
print(f"exam/index.html, {len(ex['exams'])} exams, {sum(len(q['bank']) for e in ex['exams'] for q in e['q'])} question versions")

# side quests: one page, drawings and files stay beside it in quest/files/
qs = json.loads((SRC / 'quests.json').read_text(encoding='utf8'))
used = {f"quest/{p}" for o in qs for s in o['s'] for p in [m[0] for m in s.get('img', [])] + [f[1] for f in s.get('files', [])]
        + [d[k] for d in [*s.get('dw', []), *o.get('sheets', {}).values()] for k in ('img', 'pdf') if k in d]}
have = {str(p.relative_to(out.parent)) for p in (out.parent / 'quest/files').rglob('*') if p.is_file()}
assert used == have, (sorted(used - have), sorted(have - used))
page = (SRC / 'quest.html').read_text(encoding='utf8')
assert page.count('/*DATA*/') == 1
(out.parent / 'quest/index.html').write_text(page.replace('/*DATA*/', f"const QUESTS={json.dumps(qs)};"), encoding='utf8')
print(f"quest/index.html, {len(qs)} quests, {sum(len(s.get('q', [])) for o in qs for s in o['s'])} questions, {len(have)} files")
