"""Grid shared by fetch.py and build.py."""
import re, urllib.request, urllib.parse
import numpy as np

LATMIN = 50.0                 # polar grids reach from the pole to this latitude
N = 2800                      # polar grid size, about 3.2 km per cell
R = N / 2 / (90 - LATMIN)

def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def vis_op(prob, tc):
    """Cloud opacity from VIIRS cloud probability, brighter for colder tops."""
    p = ss(prob, 0.35, 0.95)
    return p * (0.30 + 0.70 * np.clip((285 - np.where(tc > 0, tc, 262)) / 60, 0, 1))

def grid(la, lo, prob, tc):
    """Average one VIIRS granule onto the polar grid. Returns None if it has no polar pixels."""
    good = (np.abs(la) <= 90) & (prob >= 0)
    if not good.any(): return None
    sg = 1 if np.median(la[good]) > 0 else -1
    ok = good & (la * sg > LATMIN)
    if not ok.any(): return None
    r = (90 - la[ok] * sg) * R; th = np.radians(lo[ok])
    k = np.minimum((N/2 + r*np.cos(th)).astype('i4'), N-1) * N + np.minimum((N/2 + r*np.sin(th)).astype('i4'), N-1)
    row, col = np.nonzero(ok)
    u, inv, n = np.unique(k, return_inverse=True, return_counts=True)
    m = lambda x: np.bincount(inv, x) / n
    return dict(k=u.astype('i4'), n=np.minimum(n, 255).astype('u1'), v=np.round(m(vis_op(prob[ok], tc[ok])) * 255).astype('u1'),
                row=m(row).astype('u2'), edge=m(np.minimum(col, la.shape[1] - 1 - col)).astype('u2'), sg=sg, rows=la.shape[0])

def get(url, rng=None):
    for k in range(4):
        try:
            r = urllib.request.Request(url, headers={'Range': rng} if rng else {})
            with urllib.request.urlopen(r, timeout=60) as f: return f.read()
        except Exception:
            if k == 3: raise

def ls(base, prefix):
    out, tok = [], ''
    while True:
        x = get(f'{base}/?list-type=2&prefix={prefix}' + (f'&continuation-token={urllib.parse.quote(tok, safe="")}' if tok else '')).decode()
        out += [(k, int(s)) for k, s in re.findall(r'<Key>(.*?)</Key>.*?<Size>(\d+)', x, re.S)]
        m = re.search('<NextContinuationToken>(.*?)<', x)
        if not m: return out
        tok = m[1]
