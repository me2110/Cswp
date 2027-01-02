"""python3 pack.py <render.py out dir>: the finished pictures as /roadmap/<lesson id>.webp"""
import sys
from pathlib import Path
from PIL import Image
o = Path(__file__).resolve().parents[2] / 'roadmap'; o.mkdir(exist_ok=True)
for f in sorted(Path(sys.argv[1]).glob('*.png')): Image.open(f).convert('RGB').resize((448, 280), Image.LANCZOS).save(o / f'{f.stem}.webp', quality=80, method=6)
print(len(list(o.glob('*.webp'))), 'pictures', sum(f.stat().st_size for f in o.glob('*.webp')) // 1024, 'KB')
