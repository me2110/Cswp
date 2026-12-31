"""Find what changed in ME1670 since this site was last updated.

  python3 sync.py            report the differences, exit 1 if there are any
  python3 sync.py --apply    copy skills, item bank values, drawings and pictures, then report what is left
  python3 sync.py --reviewed after a person or Claude has updated the text for a changed quiz script, record it

Reads the released branches (main, and spring-2027 for the tutorials) of the clones beside this folder:
me1670, me1670-assets and me1670-tutorials. What was used last time is in src/sync.json.
"""
import csv, hashlib, io, json, math, pathlib, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'src'
BRANCH = {'me1670': 'main', 'me1670-assets': 'main', 'me1670-tutorials': 'spring-2027'}
APPLY, REVIEWED = '--apply' in sys.argv, '--reviewed' in sys.argv
lock = json.loads((SRC / 'sync.json').read_text(encoding='utf8'))
todo, fixed = [], []


def git(repo, *a):
    r = subprocess.run(['git', '-C', str(HERE.parent / repo), *a], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def read(repo, path):
    return git(repo, 'show', f'origin/{BRANCH[repo]}:{path}')


def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def dump(path, data, **k):
    path.write_text(json.dumps(data, ensure_ascii=False, **k), encoding='utf8')


for repo, br in BRANCH.items():
    if not (HERE.parent / repo).is_dir():
        sys.exit(f'Clone me2110/{repo} beside this folder first.')
    if git(repo, 'fetch', '-q', 'origin', f'+refs/heads/{br}:refs/remotes/origin/{br}') is None:
        sys.exit(f'Could not fetch {repo}, so nothing was compared.')

# 1. The skills list
new, old = read('me1670', 'src/cert_matrix/skills.json'), (SRC / 'skills.json').read_bytes()
if new is None:
    todo.append('skills.json is not at src/cert_matrix/ on me1670 main. Find it and correct the path in sync.py.')
elif json.loads(new) != json.loads(old):
    if APPLY:
        (SRC / 'skills.json').write_bytes(new)
        fixed.append('skills.json copied.')
    else:
        todo.append('skills.json changed.')

# 2. The item banks behind the timed exams
bank = json.loads((SRC / 'exams.json').read_text(encoding='utf8'))
FAMILY = {'tank': ('tank', ['t', 'draft_up', 'L_port', 'H_up', 'H_dn'], [None] * 5),
          'bearing-cage': ('bearing_cage', ['A', 'B', 'C'], [None] * 3),
          'hex-key': ('hexkey', ['A', 'B', 'C'], [3, 2, 3])}
for e in bank['exams']:
    if e['id'] not in FAMILY:
        continue
    fam, cols, places = FAMILY[e['id']]
    raw = read('me1670', f'src/itembank/families/{fam}/sweep.csv')
    if raw is None:
        todo.append(f"{e['name']}: sweep.csv is missing in me1670.")
        continue
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    for q, item in zip(e['q'], ('Q1', 'F1', 'F2')):
        now = [[[f'{float(r[c]):g}' if p is None else f'{float(r[c]):.{p}f}' for c, p in zip(cols, places)],
                r['material'], float(r['mass'])] for r in rows if r['item'] == item]
        names = lock['materials']
        unknown = {m for _, m, _ in now} - set(names)
        if unknown:
            todo.append(f"{e['name']}: add the SOLIDWORKS name of {', '.join(sorted(unknown))} to src/sync.json.")
            continue
        now = [{'v': v, 'm': names[m], 'a': a} for v, m, a in now]
        if now != q['bank']:
            if APPLY:
                q['bank'] = now
                fixed.append(f"{e['name']} {item}: {len(now)} versions copied.")
            else:
                todo.append(f"{e['name']} {item}: the values or masses changed.")
if APPLY:
    dump(SRC / 'exams.json', bank, indent=1)

# 2b. The item banks behind side quest questions. A question names its family, its item and its letters.
quests = json.loads((SRC / 'quests.json').read_text(encoding='utf8'))
for o in quests:
    for q in (q for s in o['s'] for q in s.get('q', []) if 'fam' in q):
        raw = read('me1670', f"src/itembank/families/{q['fam']}/sweep.csv")
        if raw is None:
            todo.append(f"{o['name']}: sweep.csv is missing in me1670.")
            continue
        now = []
        for r in csv.DictReader(io.StringIO(raw.decode())):
            if r['item'] == q['item']:
                # the item bank kit's accept_range: 0.25 percent unless the question has its own tol, rounded outward to 2 decimals
                m, tol = float(r['mass']), q.get('tol', .0025)
                now.append({'c': q['code'] + (f"-{int(r['variant']):02d}" if int(r['variant']) else ''),
                            'v': [f'{float(r[c]):g}' if q.get('shape') else r[c] for c in q['cols']],
                            # a question with 'shape' has its own drawing for each arm count and bore
                            **({'s': f"{r['N']}-{r['bore'].title()}" + ('-Draft' if float(r['K']) else ''), 'm': '6061-T6 (SS)'} if q.get('shape')
                               else {'x': [f'{float(r[c]):g}' for c in 'XYZ'], 'm': lock['materials'][r['material']]}), 'a': f'{m:.2f}',
                            'r': [math.floor(m * (1 - tol) * 100 + 1e-9) / 100, math.ceil(m * (1 + tol) * 100 - 1e-9) / 100]})
        if now != q.get('bank'):
            if APPLY:
                q['bank'] = now
                fixed.append(f"{o['name']} {q['code']}: {len(now)} versions copied.")
            else:
                todo.append(f"{o['name']} {q['code']}: the values or masses changed.")
if APPLY:
    dump(SRC / 'quests.json', quests, indent=1)


# 3. Drawings and pictures
def render(raw, page, dest, size):
    from PIL import Image
    dest = HERE / dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.suffix.upper() == '.SLDPRT':
        dest.write_bytes(raw)
        return
    if dest.suffix == '.pdf':
        import pikepdf
        d = pikepdf.open(io.BytesIO(raw))
        if '/Author' in d.docinfo:
            del d.docinfo['/Author']
        if '/Metadata' in d.Root:
            del d.Root['/Metadata']
        d.save(dest)
        return
    if raw[:4] == b'%PDF':
        with tempfile.TemporaryDirectory() as t:
            (pathlib.Path(t) / 'a.pdf').write_bytes(raw)
            exam = dest.suffix == '.png'
            subprocess.run(['pdftoppm', '-r', '170' if exam else '130', '-f', str(page), '-l', str(page),
                            '-singlefile', '-png', f'{t}/a.pdf', f'{t}/a'], check=True)
            im = Image.open(f'{t}/a.png').convert('RGB')
        if exam:
            im.thumbnail((4000, 4000))
            im.quantize(64, dither=0).save(dest, optimize=True)
        else:
            im.thumbnail((2200, 2200))
            im.save(dest, quality=88, method=6)
        return
    im = Image.open(io.BytesIO(raw)).convert('RGBA')
    flat = Image.new('RGBA', im.size, 'white')
    flat.alpha_composite(im)
    im = flat.convert('RGB')
    im.thumbnail(size)
    im.save(dest, quality=84, method=6)


for dest, f in lock['files'].items():
    raw = read(f.get('repo', 'me1670-assets'), f['src'])
    if raw is None:
        todo.append(f"{dest}: {f['src']} is gone from its repo.")
    elif sha(raw) != f['sha']:
        if APPLY:
            render(raw, f.get('page', 1), dest, f.get('max', [1500, 1500]))
            f['sha'] = sha(raw)
            fixed.append(f'{dest} updated. Read the drawing again and check its questions and alt text.')
        else:
            todo.append(f'{dest}: the drawing or picture changed.')

# 4. Scripts that hold the quiz wording and answers. A change needs a person or Claude to read it.
for path, w in lock['watch'].items():
    raw = read('me1670', path)
    now = sha(raw) if raw is not None else None
    if now != w['sha']:
        if REVIEWED and now:
            w['sha'] = now
            fixed.append(f'{path} recorded as reviewed.')
        else:
            todo.append(f"{path} {'changed' if now else 'was removed'}. Compare it with {w['for']}, then run --reviewed.")

# 5. Pages on the tutorials site
tree = git('me1670-tutorials', 'ls-tree', '-r', '--name-only', f"origin/{BRANCH['me1670-tutorials']}").decode().split('\n')
live = {p[:-len('index.html')] for p in tree if p.endswith('/index.html')}
text = ''.join((SRC / f).read_text(encoding='utf8') for f in ('page.html', 'quests.json', 'exams.json'))
used = {p for p in live if re.search(r"""['"/]""" + re.escape(p) + r"""['"]""", text)}
linked = set(re.findall(r"""me1670\.martinjacobson\.com/([a-z0-9/-]+/)["']""", text))
linked |= set(re.findall(r"'(?:Tutorial|Explainer|Reference|Practice tool)?',?'?([a-z0-9-]+(?:/[a-z0-9-]+)*/)'", text))
linked |= set(re.findall(r",[TXRP],'([^']+/)'", text)) | set(re.findall(r"'(step-check/[^']+/)'", text))
for p in sorted(linked - live):
    todo.append(f'{p} is linked here but is not on the tutorials site.')
for p in sorted(live - used):
    if not any(p.startswith(i) for i in lock['pages_left_out']):
        todo.append(f'{p} is live on the tutorials site but not on the site. Add it, or list it in pages_left_out.')

# 6. The Modeling Buddy's commands and sequences, read from its page
raw = read('me1670-tutorials', 'modeling-buddy/index.html')
if raw is not None and sha(raw) != lock.get('buddy'):
    if APPLY:
        with tempfile.TemporaryDirectory() as t:
            (pathlib.Path(t) / 'index.html').write_bytes(raw)
            subprocess.run(['node', str(HERE / 'buddy.cjs'), f'{t}/index.html'], check=True)
        lock['buddy'] = sha(raw)
        fixed.append('Modeling Buddy commands and pictures read again. Run check.cjs: it reports a new command that no lesson offers.')
    else:
        todo.append('The Modeling Buddy page changed.')

if APPLY or REVIEWED:
    dump(SRC / 'sync.json', lock, indent=1)
for x in fixed:
    print('DONE ', x)
for x in todo:
    print('TODO ', x)
print(f"{len(todo)} difference{'' if len(todo) == 1 else 's'} left." if todo else 'In sync with ME1670.')
if fixed:
    print('Now run build.py and the three checks.')
sys.exit(1 if todo else 0)
