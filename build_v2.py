import os, re, hashlib, shutil
ROOT = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(ROOT, 'v2')
SRC = '/workspace/v2src/style.css'
CSS = os.path.join(V2, 'assets/css/style.css')
os.makedirs(os.path.dirname(CSS), exist_ok=True)
shutil.copyfile(SRC, CSS)
ver = hashlib.sha1(open(CSS, 'rb').read()).hexdigest()[:8]
PROTECT = ['/almahfuz-law/assets/', '/almahfuz-law/manifest.webmanifest', '/almahfuz-law/sw.js',
           '/almahfuz-law/robots.txt', '/almahfuz-law/sitemap.xml']
pages = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in ('v2', '.git', 'node_modules')]
    for f in filenames:
        if f.endswith('.html'):
            pages.append(os.path.join(dirpath, f))
pages.sort()
for p in pages:
    rel = os.path.relpath(p, ROOT)
    html = open(p, encoding='utf-8').read()
    html = html.replace('href="/almahfuz-law/assets/css/style.css"',
                        f'href="/almahfuz-law/v2/assets/css/style.css?v={ver}"')
    html = html.replace('href="/almahfuz-law/v2/assets/css/', 'href="@@CSS@@')
    for i, t in enumerate(PROTECT):
        html = html.replace(t, f'@@P{i}@@')
    html = html.replace('href="/almahfuz-law/', 'href="/almahfuz-law/v2/')
    for i, t in enumerate(PROTECT):
        html = html.replace(f'@@P{i}@@', t)
    html = html.replace('href="@@CSS@@', 'href="/almahfuz-law/v2/assets/css/')
    out = os.path.join(V2, rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)
print(f'built {len(pages)} pages, css v={ver}')
