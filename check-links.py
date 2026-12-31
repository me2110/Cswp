"""Request every link on the site and report the ones that fail. Run: python3 check-links.py"""
import concurrent.futures as cf, pathlib, re, sys, time, urllib.error, urllib.request
SITE = 'https://me1670.martinjacobson.com/'
src = pathlib.Path(__file__).parent / 'src'
text = ''.join((src / f).read_text(encoding='utf8') for f in ('page.html', 'quests.json', 'exams.json'))
links = {SITE + p for p in re.findall(r"""['"]((?:[a-z0-9-]+/)+)['"]""", text) if not p.startswith(('src/', 'roadmap/'))} | set(re.findall(r'https://me1670\.martinjacobson\.com/[a-z0-9/-]*', text))


def get(u, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=20) as r:
                return u, r.status
        except urllib.error.HTTPError as e:
            if e.code < 500: return u, e.code
            err = e.code
        except Exception as e:
            err = type(e).__name__
        time.sleep(2 * i + 1)
    return u, err


with cf.ThreadPoolExecutor(8) as pool:
    bad = [(u, s) for u, s in pool.map(get, sorted(links)) if s != 200]
for u, s in bad: print('FAIL', s, u)
print(f'{len(links)} links, {len(bad)} failed')
sys.exit(1 if bad else 0)
