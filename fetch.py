"""Fetch the newest inputs for the cloud map from NOAA's public S3 buckets.

usage: fetch.py CACHE_DIR [HOURS]
  * GMGSI longwave IR mosaic (GOES-18/19, Meteosat-9/10, Himawari-9): latest hour plus
    the same hour on the 10 previous days, used to estimate the clear-sky surface.
  * NOAA-20 and NOAA-21 VIIRS cloud mask + cloud-top temperature for polar passes in the last HOURS.
Only the needed variables are read, with HTTP range requests.
"""
import sys, re, io, os, math, urllib.request, urllib.parse
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np, h5py
from common import grid

out = sys.argv[1]; hours = float(sys.argv[2]) if len(sys.argv) > 2 else 14
GEO = 'https://noaa-gmgsi-pds.s3.amazonaws.com'
SATS = {'n20': 'https://noaa-nesdis-n20-pds.s3.amazonaws.com', 'n21': 'https://noaa-nesdis-n21-pds.s3.amazonaws.com'}
PERIOD, INCL = 101.44 * 60, math.radians(98.7)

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

class Remote(io.RawIOBase):
    """Seekable HTTP file with a 512 KB block cache, enough for h5py."""
    B = 1 << 19
    def __init__(s, url, size): s.u, s.n, s.p, s.c = url, size, 0, {}
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o + (0, s.p, s.n)[w]; return s.p
    def readinto(s, b):
        n = min(len(b), s.n - s.p); a = s.p; e = a + n
        if n <= 0: return 0
        miss = [i for i in range(a // s.B, (e - 1) // s.B + 1) if i not in s.c]
        if miss:
            lo, hi = miss[0], miss[-1]
            d = get(s.u, f'bytes={lo*s.B}-{min((hi+1)*s.B, s.n)-1}')
            for i in range(lo, hi + 1): s.c[i] = d[(i-lo)*s.B:(i-lo+1)*s.B]
        b[:n] = b''.join(s.c[i] for i in range(a // s.B, (e - 1) // s.B + 1))[a - a//s.B*s.B:][:n]
        s.p = e; return n

def stamp(k):
    m = re.search(r'_s(\d{14})', k)
    return datetime.strptime(m[1], '%Y%m%d%H%M%S').replace(tzinfo=timezone.utc)

now = datetime.now(timezone.utc)
geo = []
for d in range(2):
    geo += [k for k, _ in ls(GEO, f'GMGSI_LW/{now - timedelta(days=d):%Y/%m/%d}/')]
latest = max(geo, key=stamp); t0 = stamp(latest)
want = [latest]
for d in range(1, 11):
    w = [k for k, _ in ls(GEO, f'GMGSI_LW/{t0 - timedelta(days=d):%Y/%m/%d/%H}/')]
    want += w[:1]
def fgeo(k):
    p = f'{out}/geo_{stamp(k):%Y%m%d%H}.nc'
    if not os.path.exists(p): open(p, 'wb').write(get(f'{GEO}/{k}'))
with ThreadPoolExecutor(4) as ex: list(ex.map(fgeo, want))
SST = 'https://noaa-cdr-sea-surface-temp-optimum-interpolation-pds.s3.amazonaws.com'
sst = [k for d in (0, 28) for k, _ in ls(SST, f'data/v2.1/avhrr/{now - timedelta(days=d):%Y%m}/')]
sst = max(sst, key=lambda k: re.search(r'\.(\d{8})', k)[1])
open(f'{out}/sst.nc', 'wb').write(get(f'{SST}/{sst}')); print('sea surface', sst)
print('geostationary', t0, len(want), 'files')

def rd(f, v, step=1):
    d = f[v][::step, ::step]
    return d

if not os.path.exists(f'{out}/bluemarble.jpg'):
    q = dict(SERVICE='WMS', REQUEST='GetMap', VERSION='1.1.1', LAYERS='BlueMarble_NextGeneration', STYLES='', SRS='EPSG:4326',
             BBOX='-180,-90,180,90', WIDTH=8192, HEIGHT=4096, FORMAT='image/jpeg')
    open(f'{out}/bluemarble.jpg', 'wb').write(get('https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?' + urllib.parse.urlencode(q)))

# forget inputs that have aged out
for f in os.listdir(out):
    m = re.match(r'(geo|viirs_n\d\d)_(\d{10})', f)
    if m and (now - datetime.strptime(m[2], '%Y%m%d%H').replace(tzinfo=timezone.utc)).total_seconds() > (12 * 86400 if m[1] == 'geo' else (hours + 1) * 3600):
        os.remove(f'{out}/{f}')

jobs = []
for sat, base in SATS.items():
    days = sorted({(now - timedelta(hours=h)).strftime('%Y/%m/%d') for h in (0, hours)})
    cm = [x for d in days for x in ls(base, f'VIIRS-JRR-CloudMask/{d}/')]
    ch = {re.search(r'_s\d+', k)[0]: (k, s) for d in days for k, s in ls(base, f'VIIRS-JRR-CloudHeight/{d}/')}
    cm.sort(key=lambda x: stamp(x[0]))
    # orbit phase from the nadir latitude of the newest granule
    k, s = cm[-1]
    with h5py.File(Remote(f'{base}/{k}', s), 'r') as f: la = f['Latitude'][:, 1600]
    la = la[la > -90]; asc = la[-1] > la[0]
    u = math.asin(max(-1, min(1, math.sin(math.radians(float(la[len(la)//2]))) / math.sin(INCL))))
    if not asc: u = math.pi - u
    tref = stamp(k)
    print(sat, 'newest pass', tref, 'candidates', len(cm))
    for k, s in cm:
        t = stamp(k)
        if (now - t).total_seconds() > hours * 3600: continue
        ph = u + 2 * math.pi * (t - tref).total_seconds() / PERIOD
        nad = math.degrees(math.asin(math.sin(INCL) * math.sin(ph)))
        key = re.search(r'_s\d+', k)[0]
        if abs(nad) > 48 and key in ch: jobs.append((sat, base, k, s, *ch[key]))

def fpol(j):
    sat, base, k, s, k2, s2 = j
    p = f'{out}/viirs_{sat}_{stamp(k):%Y%m%d%H%M%S}.npz'
    if os.path.exists(p): return 0
    with h5py.File(Remote(f'{base}/{k}', s), 'r') as f:
        la, lo, pr = f['Latitude'][:], f['Longitude'][:], f['CloudProbability'][:]
    with h5py.File(Remote(f'{base}/{k2}', s2), 'r') as f: tc = f['CldTopTemp'][:]
    g = grid(la, lo, pr, np.where(tc < 100, 0, tc))
    np.savez_compressed(p + '.tmp.npz', **(g or dict(k=np.zeros(0, 'i4'), n=np.zeros(0, 'u1'), v=np.zeros(0, 'u1'), row=np.zeros(0, 'u2'), edge=np.zeros(0, 'u2'), sg=0, rows=768)))
    os.rename(p + '.tmp.npz', p); return 1
with ProcessPoolExecutor(12) as ex: n = sum(ex.map(fpol, jobs))
if len(jobs) < 100: sys.exit(f'only {len(jobs)} polar granules available')
print('polar granules', len(jobs), 'new', n)
