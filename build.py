"""Blend geostationary IR and polar-orbiter VIIRS cloud into one global cloud map.

usage: build.py CACHE_DIR OUT_DIR [WIDTH] [--layers]
"""
import sys, glob, re, os, json
from datetime import datetime, timezone
from multiprocessing import Pool
import numpy as np, h5py
from scipy import ndimage as nd
from PIL import Image
from common import LATMIN, N, R, ss

RAMP = (55.0, 65.0)           # geostationary fades out, polar passes fade in
HOLD = 6.0                    # degrees the hand-over moves poleward where the polar pass is hours old

def stamp(p):
    return datetime.strptime(re.search(r'_(\d{14})\.', p)[1], '%Y%m%d%H%M%S').replace(tzinfo=timezone.utc).timestamp()

def b2t(b):                   # GMGSI 0-255 count to brightness temperature, K
    return np.where(b > 176, 418 - b, (660 - b) / 2)

def geo(cache):
    """Cloud opacity from how much colder than the recent clear-sky surface each pixel is."""
    fs = sorted(glob.glob(f'{cache}/geo_*.nc')); fs = [f for f in fs if f[-5:] == fs[-1][-5:]][-11:]
    T = []
    for f in fs:
        with h5py.File(f) as h:
            d = h['data'][0]; T.append(np.where((d > 0) & (d <= 255), b2t(d), np.nan).astype('f4'))
            lat, lon = h['lat'][:, 0], h['lon'][0]
            when = int(h['time'][0]); bad = h['dqf'][0] > 0
    cur = T[-1]
    # second-warmest of the 11 days is a robust clear-sky estimate
    bg = np.sort(np.where(np.isnan(T), -1, T), 0)[-2]
    bg = nd.median_filter(bg, 5)
    # over open water the surface is known, so persistent low cloud can't pass for sea
    with h5py.File(f'{cache}/sst.nc') as h:
        a = h['sst'][0, 0].astype('f4'); a[a < -900] = np.nan; a = a * h['sst'].attrs['scale_factor'][0] + 273.15
        ice = h['ice'][0, 0]; a[ice > 15] = np.nan      # percent
    # SST comes in 25 km blocks: interpolate it and fade it out before coasts and ice edges so no blocks show
    water = ~np.isnan(a); i = nd.distance_transform_edt(~water, return_distances=False, return_indices=True); a = a[tuple(i)]
    dist = np.minimum(nd.distance_transform_edt(np.pad(water, ((0, 0), (8, 8)), 'wrap'))[:, 8:-8], 4)
    c = np.meshgrid((lat + 90) * 4 - .5, (lon % 360) * 4 - .5, indexing='ij')
    sea = nd.map_coordinates(a, c, order=1, mode='grid-wrap'); near = ss(nd.map_coordinates(dist, c, order=1, mode='grid-wrap'), .7, 3)
    # atmosphere makes clear sea look colder than it is, more so in warm moist air and at slant views
    sea = sea - 2 - 5 * np.clip((sea - 273) / 30, 0, 1) - 3 * ss(np.abs(lat), 45, 65)[:, None]
    bg = bg + near * np.maximum(sea - bg, 0)
    op = ss(bg - cur, 1, 46) ** 0.65
    ok = ~np.isnan(cur) & (bg > 150) & ((cur > 185) | (np.abs(lat)[:, None] < 60)) & ~nd.binary_dilation(bad, iterations=3)
    op = np.where(ok, op, 0).astype('f4')
    # columns start at +180, which is the same meridian as -180; pad both sides so the date line has no gap
    lon = lon.astype('f8'); lon[0] -= 360 if lon[0] > 0 else 0
    lon = np.r_[lon[-1] - 360, lon, lon[0] + 360]
    op, ok = (np.concatenate([a[:, -1:], a, a[:, :1]], 1) for a in (op, ok))
    assert (np.diff(lon) > 0).all() and (np.diff(lat) < 0).all()
    return lat, lon, op, ok, when

def one_pass(a):
    """Assemble one satellite pass: mean opacity and a weight that fades towards the swath edges."""
    p, sg = a
    s = np.zeros(N*N, 'f4'); w = s.copy(); c = s.copy(); hit = False
    rows = 768 * len(p)
    for i, f in enumerate(p):
        z = np.load(f)
        if int(z['sg']) != sg: continue
        hit = True; k = z['k']; n = z['n'].astype('f4'); row = z['row'] + 768. * i
        e = ss(z['edge'].astype('f4'), 0, 450) * ss(np.minimum(row, rows - 1 - row), 0, 500)
        s[k] += z['v'] / 255. * n; w[k] += e * n; c[k] += n
    if not hit: return None
    s, w, c = (x.reshape(N, N) for x in (s, w, c))
    # close pinholes between scan lines from their neighbours
    hole = (c == 0) & nd.binary_closing(c > 0, iterations=4)
    if hole.any():
        g = nd.gaussian_filter(c, 1.5) + 1e-6
        s = np.where(hole, nd.gaussian_filter(s, 1.5) / g, s); w = np.where(hole, nd.gaussian_filter(w, 1.5) / g, w)
        c = np.where(hole, 1, c)
    m = np.maximum(c, 1)
    return (s / m).astype('f2'), np.where(c > 0, w / m, 0).astype('f2')

def find_passes(cache):
    sats = {}
    for f in sorted(glob.glob(f'{cache}/viirs_*.npz')): sats.setdefault(f.split('viirs_')[1][:3], []).append(f)
    out = []
    for fs in sats.values():
        cur = []
        for f in fs:
            if cur and stamp(f) - stamp(cur[-1]) > 100: out.append(cur); cur = []
            cur.append(f)
        out.append(cur)
    return sorted(out, key=lambda p: stamp(p[-1]))

def stack(pool, passes, sg):
    """Lay passes over each other, oldest first, so the newest view of each place wins."""
    num = np.zeros((N, N), 'f4'); den = num.copy(); age = num.copy(); n = 0
    for p, g in zip(passes, pool.imap(one_pass, [(p, sg) for p in passes])):
        if g is None: continue
        v, al = (x.astype('f4') for x in g); n += 1
        num = num * (1 - al) + v * al; den = den * (1 - al) + al
        age = age * (1 - al) + (stamp(p[len(p)//2]) - 1.7e9) * al
    d = np.maximum(den, 1e-6)
    return num / d, den, age / d, n

def main():
    cache, out = sys.argv[1:3]; W = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 8192; H = W // 2
    os.makedirs(out, exist_ok=True)
    with Pool(4) as pool:
        g = pool.apply_async(geo, (cache,)); passes = find_passes(cache)
        P = [stack(pool, passes, sg) for sg in (1, -1)]
        glat, glon, gop, gok, when = g.get()
    lat = 90 - (np.arange(H) + .5) * 180 / H; lon = -180 + (np.arange(W) + .5) * 360 / W
    yi = np.interp(-lat, -glat, np.arange(len(glat)), left=-9, right=-9)
    xi = np.interp(lon, glon, np.arange(len(glon)))
    Y, X = np.meshgrid(yi, xi, indexing='ij')
    G = nd.map_coordinates(gop, [Y, X], order=1, cval=0)
    gv = nd.map_coordinates(ss(nd.distance_transform_edt(np.pad(gok, ((1, 1), (0, 0)))), 0, 40)[1:-1].astype('f4'), [Y, X], order=1, cval=0)
    del Y, X
    pol = np.zeros((H, W), 'f4'); pv = pol.copy(); ag = pol.copy()
    for (o, d, a, _), sg in zip(P, (1, -1)):
        sel = np.where(lat * sg > LATMIN + .2)[0]
        r = (90 - lat[sel] * sg)[:, None] * R; th = np.radians(lon)[None]
        c = [N/2 - .5 + r*np.cos(th), N/2 - .5 + r*np.sin(th)]
        pol[sel] = nd.map_coordinates(o, c, order=1); pv[sel] = nd.map_coordinates(d, c, order=1); ag[sel] = nd.map_coordinates(a, c, order=1)
    al = np.abs(lat)[:, None]
    # one brightness scale: map polar opacity onto the geostationary distribution where both see the same clouds
    stats = {}
    for n, sl in (('north', slice(0, H//2)), ('south', slice(H//2, H))):
        b = (al[sl] > 53) & (al[sl] < 64) & (pv[sl] > .9) & (gv[sl] > .9)
        q = np.linspace(0, 1, 101); wts = np.quantile(pol[sl][b], q); tgt = np.quantile(G[sl][b], q)
        u, inv = np.unique(wts, return_inverse=True); t = np.bincount(inv, tgt) / np.bincount(inv)
        u = np.r_[0, u[u > 0]] ; t = np.r_[0, t[-(len(u) - 1):]]
        pol[sl] = np.interp(pol[sl], u, nd.gaussian_filter1d(t, 3, mode='nearest'))
        stats[n] = dict(geo_mean=float(G[sl][b].mean()), polar_mean=float(pol[sl][b].mean()), r=float(np.corrcoef(G[sl][b], pol[sl][b])[0, 1]))
    # an old pass shows clouds where they used to be, so let the current geostationary view reach further there
    old = nd.gaussian_filter(ss((when - 1.7e9 - ag) / 3600, 1, 6), W / 400, mode=('nearest', 'wrap'))
    r = ss(al - HOLD * old, *RAMP)
    wp = pv * r; wg = gv * (1 - r)
    # whatever weight one source can't supply goes to the other
    miss = np.clip(1 - wp - wg, 0, 1)
    wp, wg = wp + np.minimum(miss, pv) , wg + np.minimum(miss, gv)
    tot = wp + wg
    res = (pol * wp + G * wg) / np.maximum(tot, 1e-6)
    hole = tot < .02
    if hole.any():            # nothing saw it: carry in the surrounding cloud, and report how much
        m = (~hole).astype('f4'); f = np.zeros_like(res); done = m.copy()
        for sg_ in (4, 16, 64):
            g = nd.gaussian_filter(m, sg_, mode=('nearest', 'wrap')); x = nd.gaussian_filter(res * m, sg_, mode=('nearest', 'wrap'))
            t = (done == 0) & (g > .01); f[t] = x[t] / g[t]; done[t] = 1
        res = np.where(hole, f, res)
    area = np.broadcast_to(np.cos(np.radians(lat))[:, None], hole.shape)
    stats.update(filled_area_pct=float(100 * area[hole].sum() / area.sum()), filled_cells=int(hole.sum()), left_empty=int((hole & (done == 0)).sum()) if hole.any() else 0)
    band = (np.abs(lat) > 70)
    wt = np.cos(np.radians(lat))[band]; hrs = (when - 1.7e9 - ag[band]) / 3600
    step = lambda i, j: float(np.abs(res[:, i] - res[:, j]).mean())
    stats.update(geostationary_time=datetime.fromtimestamp(when, timezone.utc).isoformat(),
                 newest_polar_pass=datetime.fromtimestamp(stamp(passes[-1][-1]), timezone.utc).isoformat(),
                 passes_north=P[0][3], passes_south=P[1][3],
                 polar_hours_behind_mean=float(np.average(hrs.mean(1), weights=wt)), polar_hours_behind_max=float(hrs.max()),
                 dateline_step=step(0, -1), typical_step=step(W//3, W//3 - 1))
    if '--layers' in sys.argv:
        np.savez(f'{out}/layers.npz', res=res.astype('f2'), G=G.astype('f2'), gv=gv.astype('f2'), pol=pol.astype('f2'), pv=pv.astype('f2'), age=ag, wp=(wp/np.maximum(tot, 1e-6)).astype('f2'), when=when)
    print(json.dumps(stats, indent=1))
    if stats['left_empty'] or stats['filled_area_pct'] > 1:
        sys.exit('too much of the map is missing, keeping the previous one')
    save(res, out, stats)

def save(res, out, stats):
    H, W = res.shape; c = (np.clip(res, 0, 1) * 255 + .5).astype('u1')
    im = Image.fromarray(c)
    bm = f'{sys.argv[1]}/bluemarble.jpg'
    for w in (W, 4096, 2048, 1024):
        d = f'{out}/{w}x{w//2}'; os.makedirs(d, exist_ok=True)
        m = im if w == W else im.resize((w, w//2), Image.LANCZOS)
        m.save(f'{d}/clouds.jpg', quality=90)
        a = Image.new('LA', m.size, 255); a.putalpha(m); a.save(f'{d}/clouds-alpha.png', compress_level=4)
        e = Image.open(bm).convert('RGB').resize(m.size, Image.LANCZOS)
        e.paste((255, 255, 255), (0, 0), m); e.save(f'{d}/earth.jpg', quality=88)
    json.dump(stats, open(f'{out}/status.json', 'w'), indent=1)

if __name__ == '__main__': main()
