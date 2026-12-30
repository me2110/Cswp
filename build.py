"""Build index.html from src/. Run: python3 build.py"""
import base64, json, pathlib, re
SRC = pathlib.Path(__file__).parent / 'src'
MATE = ('Width', 'Gear', 'Screw')
RELATION = ('Midpoint', 'Vertical', 'Equal', 'Symmetric', 'Concentric', 'Tangent')
data = json.loads((SRC / 'skills.json').read_text(encoding='utf8'))
skills, use = {}, {}
for t in data['topics']:
    for i, s in enumerate(t['skills']):
        key, name = f"{t['id']}-{i}", s['name']
        if t['id'] == 'mates' or (t['id'] == 'advmates' and name in MATE): name += ' mate'
        if t['id'] == 'relations' and name in RELATION: name += ' relation'
        skills[key] = [name, {'CSWA': 1, 'CSWP': 2, 'both': 3}[s['exam']], s['what']]
        # CODE:level. F teaches it, V shows it, R practices it. T (an assignment) is not used here.
        for c in s['lessons'].split():
            code, level = c.split(':'); code = code.split('#')[0]
            if level in 'FVR':
                keys = use.setdefault(code, {}).setdefault(level, [])
                if key not in keys: keys.append(key)
MIME = {'.webp': 'image/webp', '.svg': 'image/svg+xml'}
pics = {f.stem: f'data:{MIME[f.suffix]};base64,' + base64.b64encode(f.read_bytes()).decode()
        for f in sorted((SRC / 'pictures').iterdir()) if f.stem != 'gear-build'}
gears = re.sub(r' xmlns="[^"]+"', '', (SRC / 'pictures/gear-build.svg').read_text())
js = f'const SK={json.dumps(skills)},USE={json.dumps(use)},PIC={json.dumps(pics)},GEARS={json.dumps(gears)};'
page = (SRC / 'page.html').read_text(encoding='utf8')
assert page.count('/*DATA*/') == 1
out = pathlib.Path(__file__).parent / 'index.html'
out.write_text(page.replace('/*DATA*/', js), encoding='utf8')
print(f'index.html {out.stat().st_size // 1024} KB, {len(skills)} skills, {len(pics)} pictures')
