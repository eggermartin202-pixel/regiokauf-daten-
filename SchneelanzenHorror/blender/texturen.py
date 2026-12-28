"""bake/*.jpg -> web/tex/*.webp"""
import glob, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); T = 0
for f in sorted(glob.glob(H + '/bake/*.jpg')):
    n = os.path.basename(f)[:-4]; o = f'{H}/../web/tex/{n}.webp'
    if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(f):
        im = Image.open(f).convert('RGB')
        if n.endswith('_orm') and im.width > 1024: im = im.resize((1024, 1024), Image.LANCZOS)
        im.save(o, quality=80 if n.endswith('_orm') else 90 if n.startswith('pano') else 86, method=5)
for f in glob.glob(H + '/../web/tex/*.webp'): T += os.path.getsize(f)
print('Texturen gesamt', T // 1024, 'KB')
