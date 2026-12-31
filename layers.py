"""Build the ground and every extra layer, each as a transparent map and over the ground.

usage: layers.py CACHE_DIR OUT_DIR
Run after fetch.py and build.py: it reads OUT_DIR/8192x4096/clouds.jpg and OUT_DIR/status.json.
Writes OUT_DIR/{W}x{H}/{layer}-alpha.png, {layer}-earth.jpg, ground.jpg, earth.jpg and OUT_DIR/layers.json.
A layer whose source is down is left out of layers.json; the others still build.
"""
import sys, re, io, os, json, traceback, urllib.parse
from datetime import datetime, timedelta, timezone
from time import sleep
from concurrent.futures import ThreadPoolExecutor
import numpy as np, h5py
from PIL import Image, UnidentifiedImageError
from scipy import ndimage as nd
from common import ss, get, ls

Image.MAX_IMAGE_PIXELS = None
cache, out = sys.argv[1:3]
W, H = 4096, 2048
status = json.load(open(f'{out}/status.json'))
now = datetime.fromisoformat(status['geostationary_time'])
lat = 90 - (np.arange(H) + .5) * 180 / H; lon = -180 + (np.arange(W) + .5) * 360 / W
GIBS = 'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?'
MOSAIC = 'https://noaa-gmgsi-pds.s3.amazonaws.com'
CHEM = 'https://noaa-gefs-pds.s3.amazonaws.com'
day = lambda n: (now - timedelta(days=n)).strftime('%Y-%m-%d')

def gibs(layer, time, w=W, fmt='image/png', tries=3):
    q = dict(SERVICE='WMS', REQUEST='GetMap', VERSION='1.1.1', LAYERS=layer, STYLES='', SRS='EPSG:4326', BBOX='-180,-90,180,90',
             WIDTH=w, HEIGHT=w // 2, FORMAT=fmt, TRANSPARENT='true', TIME=time)
    for k in range(tries):   # when busy, NASA can answer with an error message in place of a picture
        try: return np.asarray(Image.open(io.BytesIO(get(GIBS + urllib.parse.urlencode(q)))).convert('RGBA'))
        except UnidentifiedImageError:
            if k == tries - 1: raise
            sleep(10 * (k + 1))

def decode(rgba, cmap):
    """Turn a NASA GIBS picture back into numbers with its published colour table. NaN where there is no data."""
    x = get(f'https://gibs.earthdata.nasa.gov/colormaps/v1.3/{cmap}.xml').decode()
    lut = {}
    for e in re.findall('<ColorMapEntry[^>]*>', x):
        v = re.search(r' value="[\[(]([^,\])]+)', e); c = re.search(r'rgb="(\d+),(\d+),(\d+)"', e)
        if not v or 'transparent="true"' in e or 'nodata="true"' in e: continue
        r, g, b = map(int, c.groups()); lut.setdefault(r << 16 | g << 8 | b, 0. if 'INF' in v[1] else float(v[1]))
    keys = np.array(sorted(lut)); vals = np.array([lut[k] for k in keys], 'f4')
    p = rgba[..., 0].astype('i4') << 16 | rgba[..., 1].astype('i4') << 8 | rgba[..., 2]
    i = np.minimum(np.searchsorted(keys, p), len(keys) - 1)
    return np.where((keys[i] == p) & (rgba[..., 3] > 0), vals[i], np.nan).astype('f4')

def newest(layers, days, cmap, limit=np.inf):
    """Newest valid value of each pixel over several days of passes. Also returns the newest day that had data."""
    res = np.full((H, W), np.nan, 'f4'); when = None
    jobs = [(l, day(d)) for d in days for l in layers]
    def one(j):
        try: return decode(gibs(*j), cmap)
        except Exception: return None
    with ThreadPoolExecutor(4) as ex:
        for (l, d), v in zip(jobs, ex.map(one, jobs)):
            if v is None: continue
            v = np.where(v <= limit, v, np.nan)
            if when is None and np.isfinite(v).mean() > .02: when = d
            res = np.where(np.isnan(res), v, res)
    if when is None: raise RuntimeError(f'no data for {layers}')
    return res, when

def mosaic(kind, t):
    """One hour of the geostationary mosaic, regridded to the output map."""
    k = ls(MOSAIC, f'GMGSI_{kind}/{t:%Y/%m/%d/%H}/')
    if not k: return None
    with h5py.File(io.BytesIO(get(f'{MOSAIC}/{k[0][0]}'))) as f:
        d = f['data'][0]; la = f['lat'][:, 0]; lo = f['lon'][0].astype('f8'); bad = f['dqf'][0] > 0
    lo[0] -= 360 if lo[0] > 0 else 0
    d = np.where(bad | (d < 0), np.nan, d); d = np.concatenate([d[:, -1:], d, d[:, :1]], 1); lo = np.r_[lo[-1] - 360, lo, lo[0] + 360]
    y = np.interp(-lat, -la, np.arange(len(la))); x = np.interp(lon, lo, np.arange(len(lo)))
    r = nd.map_coordinates(np.nan_to_num(d), np.meshgrid(y, x, indexing='ij'), order=1).astype('f4')
    r[np.abs(lat) > 72.5] = np.nan
    return r

def sun():
    """Cosine of the sun's angle from overhead, everywhere, at the map's time."""
    t = (now - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400
    g = np.radians(357.529 + .98560028 * t); q = 280.459 + .98564736 * t
    l = np.radians(q + 1.915 * np.sin(g) + .02 * np.sin(2 * g)); e = np.radians(23.439)
    dec = np.arcsin(np.sin(e) * np.sin(l)); ra = np.degrees(np.arctan2(np.cos(e) * np.sin(l), np.cos(l)))
    ha = np.radians((280.46062 + 360.98564737 * t) % 360 + lon - ra)
    la = np.radians(lat)[:, None]
    return (np.sin(la) * np.sin(dec) + np.cos(la) * np.cos(dec) * np.cos(ha)[None]).astype('f4')

def aerosol():
    """GEFS-Aerosols forecast fields for the hour nearest the map."""
    import eccodes as ec
    for back in range(0, 36, 6):
        c = now - timedelta(hours=now.hour % 6 + back); f = round((now - c).total_seconds() / 3600 / 3) * 3
        p = f'gefs.{c:%Y%m%d}/{c:%H}/chem/pgrb2ap25/gefs.chem.t{c:%H}z.a2d_0p25.f{f:03d}.grib2'
        if len(ls(CHEM, p)) >= 2: break
    else: raise RuntimeError('no aerosol forecast')
    idx = [l.split(':') for l in get(f'{CHEM}/{p}.idx').decode().splitlines()]
    want = {'dust': ('AOTK', 'Dust dry'), 'salt': ('AOTK', 'Sea salt dry'), 'sulphate': ('AOTK', 'Sulphate dry'),
            'organic': ('AOTK', 'Particulate organic'), 'soot': ('AOTK', 'Black carbon'), 'pm25': ('PMTF', 'Total aerosol')}
    r = {}
    for n, (var, what) in want.items():
        i = next(i for i, e in enumerate(idx) if e[3] == var and f'aerosol={what}' in ':'.join(e)
                 and (var == 'PMTF' or '5.45e-07' in ':'.join(e)))
        h = ec.codes_new_from_message(get(f'{CHEM}/{p}', f'bytes={idx[i][1]}-{int(idx[i+1][1]) - 1}'))
        v = ec.codes_get_values(h).reshape(721, 1440); ec.codes_release(h)
        c_ = np.meshgrid((90 - lat) * 4, (lon % 360) * 4, indexing='ij')
        r[n] = np.maximum(nd.map_coordinates(v, c_, order=3, mode='grid-wrap'), 0).astype('f4')
    return r, (c + timedelta(hours=f)).isoformat()

def shades(v, stops):
    """Colour ramp: stops are (value, (r, g, b), alpha 0-1). Returns RGBA."""
    x = [s[0] for s in stops]; v = np.nan_to_num(v, nan=-1e9)
    ch = [np.interp(v, x, [s[1][i] for s in stops]) for i in range(3)] + [np.interp(v, x, [s[2] * 255 for s in stops])]
    a = np.stack(ch, -1); a[v < -1e8] = 0
    return (a + .5).astype('u1')

def make_ground():
    """Real recent ground: cloud-free daily MODIS colour, today's snow and sea ice, monthly Blue Marble underneath."""
    p = f'{cache}/bluemarble-{now.month}.jpg'
    if not os.path.exists(p):
        open(p, 'wb').write(get(f'https://raw.githubusercontent.com/matteason/live-cloud-maps/main/static_images/monthly/earth/{now.month}.jpg'))
    w = 8192; base = np.asarray(Image.open(p).convert('RGB').resize((w, w // 2), Image.LANCZOS)).astype('f4')
    real = np.zeros_like(base); have = np.zeros(base.shape[:2], bool); used = None
    def one(n):
        try: return gibs('MODIS_Combined_L3_Nadir-BRDF_Daily', day(n), w)
        except Exception: return None
    ground_ = base[..., 2] < base[..., 0] + 25           # leave the sea to the monthly picture
    days = (1, 2, 5, 9, 13, 17, 21, 25, 29, 33)
    with ThreadPoolExecutor(3) as ex:
        for n, a in zip(days, ex.map(one, days)):
            if a is None: continue
            rgb = a[..., :3]; r_, g_, b_ = (rgb[..., i].astype('i2') for i in range(3))
            grey = (np.abs(g_ - 128) < 16) & (np.abs(r_ - g_) < 9) & (np.abs(b_ - g_) < 9)       # missing data is drawn mid-grey, with fuzzy edges
            gap = (np.abs(r_ - 128) < 4) & (np.abs(g_ - 128) < 4) & (np.abs(b_ - 128) < 4)
            grey &= nd.binary_dilation(gap, iterations=4)
            odd = (b_ > g_ + 12) & (r_ < 170)                                                   # failed retrievals come out blue or purple
            # leftover grey specks: colourless, mid-bright, and lighter than the ground should be there
            speck = (rgb.max(-1).astype('i2') - rgb.min(-1) < 16) & (g_ > 80) & (g_ < 178) & (g_ > base[..., 1] + 20)
            ok = ~nd.binary_dilation(gap | grey | odd | speck | (rgb.max(-1) == 0), iterations=2) & (a[..., 3] > 0) & ground_ & ~have
            if used is None and ok.mean() > .02: used = day(n)
            real[ok] = rgb[ok]; have |= ok
    area = np.cos(np.radians(90 - (np.arange(w // 2) + .5) * 360 / w))[:, None]
    edge = ss(np.minimum(nd.distance_transform_edt(have), 5), 0, 5)[..., None]
    # shift the monthly picture towards the live colours around each gap, so filled gaps don't show as patches
    q = 8; e = edge[::q, ::q]; diff = (real - base)[::q, ::q] * e
    blur = lambda x: nd.gaussian_filter(x, (12, 12, 0), mode=('nearest', 'wrap', 'nearest'))
    conf = blur(e); shift = blur(diff) / np.maximum(conf, .02) * np.minimum(conf / .15, 1)
    shift = nd.zoom(shift, (q, q, 1), order=1); bare = (ground_ & (base.min(-1) < 110))[..., None]
    base = base + shift * bare
    g = base * (1 - edge) + real * edge
    up = lambda x: np.asarray(Image.fromarray((np.clip(x, 0, 1) * 255).astype('u1')).resize((w, w // 2), Image.BICUBIC)).astype('f4')[..., None] / 255
    if 'snow' in raw:
        a = up(ss(np.nan_to_num(raw['snow'][0]), 20, 80) * snow_fade()[:, None]) * .7 * (1 - edge); g = g * (1 - a) + np.array([236, 241, 248.]) * a
    if 'ice' in raw: a = up(ss(np.nan_to_num(raw['ice'][0]), 15, 85)) * .92; g = g * (1 - a) + np.array([228, 236, 244.]) * a
    return Image.fromarray(np.clip(g, 0, 255).astype('u1')), used or 'monthly average only', float(((edge[..., 0] > .5) * area).sum() / (ground_ * area).sum())

def snow_fade():
    """Daylight, and with it the snow map, ends at some latitude in winter: fade out before that line."""
    seen = np.isfinite(raw['snow'][0]).mean(1) > .02; n, s = lat[seen].max(), lat[seen].min()
    return (ss(n - lat, 1, 8) if n < 80 else 1) * (ss(lat - s, 1, 8) if s > -80 else 1) * np.ones(H)

raw, entries, made = {}, [], {}
def attempt(name, fn):
    try: raw[name] = fn()
    except Exception: traceback.print_exc(); print('skipping', name)

NOAA2 = ['VIIRS_NOAA20_NDSI_Snow_Cover', 'VIIRS_NOAA21_NDSI_Snow_Cover']
attempt('snow', lambda: newest(NOAA2, range(0, 8), 'MODIS_NDSI_Snow_Cover', 100))
attempt('ice', lambda: newest(['GHRSST_L4_MUR_Sea_Ice_Concentration'], (1, 2, 3), 'GHRSST_Sea_Ice_Concentration'))
ground, ground_time, ground_real = make_ground()
print('ground', ground_time, 'share of land from live imagery', round(ground_real, 3))
sizes = [(w, w // 2) for w in (8192, 4096, 2048, 1024)]
grounds = {s: ground if s == ground.size else ground.resize(s, Image.LANCZOS) for s in sizes}
for s in sizes:
    os.makedirs(f'{out}/{s[0]}x{s[1]}', exist_ok=True); grounds[s].save(f'{out}/{s[0]}x{s[1]}/ground.jpg', quality=90)

def publish(id, title, desc, source, time, rgba, kind='measured', top=4096, dark=False, names=None):
    """Save one layer at every size as a transparent PNG and over the ground."""
    im = rgba if isinstance(rgba, Image.Image) else Image.fromarray(rgba, 'RGBA'); done = []
    alpha, earth = names or (f'{id}-alpha.png', f'{id}-earth.jpg')
    for s in sizes:
        if s[0] > top: continue
        # premultiplied resize, so empty pixels can't tint the edges
        m = im if im.size == s else im.convert('RGBa').resize(s, Image.LANCZOS).convert('RGBA')
        d = f'{out}/{s[0]}x{s[1]}'
        if not names: m.save(f'{d}/{alpha}', compress_level=4)
        g = grounds[s].point(lambda v: v * .16) if dark else grounds[s].copy()
        g.paste(m, (0, 0), m); g.save(f'{d}/{earth}', quality=88); done.append(f'{s[0]}x{s[1]}')
    entries.append(dict(id=id, title=title, description=desc, source=source, kind=kind, time=str(time), sizes=done, alpha=alpha, earth=earth))
    print('layer', id, time)

white = lambda a: Image.merge('RGBA', [Image.new('L', a.size, 255)] * 3 + [a])
def layer(fn):
    try: fn()
    except Exception: traceback.print_exc(); print('skipping', fn.__name__)

ir = Image.open(f'{out}/8192x4096/clouds.jpg').convert('L')
T = now.isoformat()
SAT = 'NOAA GMGSI (GOES-18/19, Meteosat-9/10, Himawari-9)'

@layer
def clouds():
    publish('clouds', 'Clouds', 'Infrared cloud cover, day and night, with real polar passes over both poles.', SAT + '; NOAA-20/21 VIIRS', T,
            white(ir), top=8192, names=('clouds-alpha.png', 'earth.jpg'))

@layer
def daylight():
    mu = sun(); lit = ss(mu, .06, .25)
    with ThreadPoolExecutor(4) as ex: fr = list(ex.map(lambda d: mosaic('VIS', now - timedelta(days=d)), (0, 1, 2, 3, 5, 7, 9)))
    if fr[0] is None: raise RuntimeError('no visible mosaic this hour')
    norm = lambda v: v / np.sqrt(np.clip(mu, .08, 1))
    clear = np.sort([norm(v) for v in fr[1:] if v is not None], 0)[0]       # darkest recent view is the cloud-free ground
    a = np.nan_to_num(ss(norm(fr[0]) - nd.gaussian_filter(np.nan_to_num(clear), 1.5), 14, 120)) * lit * ss(-np.abs(lat), -70, -62)[:, None]
    A = Image.fromarray((a * 255).astype('u1')).resize(ir.size, Image.BICUBIC)
    publish('clouds-daylight', 'Daylight clouds', 'Clouds seen in visible light on the sunlit side only. Picks up small, low clouds that infrared misses.', SAT, T, white(A), top=8192)
    both = Image.fromarray(np.maximum(np.asarray(ir), (np.asarray(A) * .92).astype('u1')))
    made['clouds'] = both
    publish('clouds-full', 'Clouds with daylight detail', 'Infrared clouds everywhere, plus visible-light detail on the sunlit side.', SAT + '; NOAA-20/21 VIIRS', T, white(both), top=8192)

@layer
def vapour():
    v = mosaic('WV', now)
    fade = ss(-np.abs(lat), -70, -62)[:, None]
    r = shades(v, [(168, (120, 170, 230), 0), (188, (150, 195, 240), .35), (205, (225, 240, 255), .8), (235, (255, 255, 255), 1)]); r[..., 3] = r[..., 3] * fade
    publish('water-vapour', 'Water vapour', 'Moisture high in the atmosphere, which shows the jet streams. Stops near 70 degrees.', SAT, T, r)

def air():
    d, t = aerosol(); src = 'NOAA GEFS-Aerosols, 0.25 degree'
    def one(id, title, desc, v, lo, hi, thin, thick):
        publish(id, title, desc, src, t, shades(v, [(lo, thin, 0), (lo + (hi - lo) * .3, thin, .45), (hi, thick, .92)]), kind='model')
    one('dust', 'Dust', 'Desert dust in the air.', d['dust'], .015, .45, (240, 160, 70), (196, 84, 20))
    one('smoke', 'Smoke', 'Smoke and soot from fires and burning fuel.', d['organic'] + d['soot'], .02, .3, (170, 150, 150), (92, 66, 62))
    one('haze', 'Sulphate haze', 'Haze from industry, shipping and volcanoes.', d['sulphate'], .05, .8, (236, 226, 140), (190, 150, 30))
    one('sea-salt', 'Sea salt', 'Salt spray lifted by strong winds over the ocean.', d['salt'], .06, .35, (150, 225, 225), (40, 150, 175))
    publish('pollution', 'Fine particle pollution (PM2.5)', 'Fine particles at ground level, from all sources including dust. Coloured by US air quality bands.', src, t,
            shades(d['pm25'], [(9, (255, 225, 60), 0), (20, (255, 225, 60), .45), (35.5, (255, 150, 30), .7), (55.5, (235, 50, 40), .82), (125.5, (145, 60, 150), .9), (225.5, (110, 0, 35), .95)]), kind='model')
layer(air)

@layer
def no2():
    v, t = newest(['TROPOMI_L2_Nitrogen_Dioxide_Tropospheric_Column'], (0, 1, 2, 3), 'OMI_Nitrogen_Dioxide_Tropo_Column')
    publish('no2', 'Nitrogen dioxide', 'Pollution from traffic, power stations and industry, measured by satellite. Needs daylight, so the polar night is empty.', 'ESA Sentinel-5P TROPOMI via NASA GIBS', t,
            shades(v / 1e15, [(1.5, (255, 190, 90), 0), (4, (255, 150, 50), .5), (10, (225, 50, 40), .8), (20, (120, 0, 60), .95)]))

@layer
def rain():
    for h in range(2, 24):
        t = now - timedelta(hours=h / 2 + 2)
        t = t.replace(minute=30 * (t.minute // 30), second=0)
        try: a = gibs('IMERG_Precipitation_Rate_30min', t.strftime('%Y-%m-%dT%H:%M:00Z'))
        except Exception: continue
        if (a[..., 3] > 0).mean() > .01: break
    else: raise RuntimeError('no recent rain map')
    publish('rain', 'Rain and snowfall', 'How hard it is raining or snowing.', 'NASA GPM IMERG via NASA GIBS', t.isoformat(), a.copy())

@layer
def surface():
    if 'snow' in raw:
        r = shades(raw['snow'][0], [(5, (235, 242, 255), 0), (50, (245, 249, 255), .9), (100, (255, 255, 255), 1)])
        r[..., 3] = r[..., 3] * snow_fade()[:, None]
        publish('snow', 'Snow cover', 'Snow on the ground, newest clear daytime view from the last 8 days. Needs daylight, so it fades out towards the polar night.', 'NOAA-20/21 VIIRS via NASA GIBS', raw['snow'][1], r)
    if 'ice' in raw:
        publish('sea-ice', 'Sea ice', 'Share of the sea covered by ice.', 'GHRSST MUR via NASA GIBS', raw['ice'][1],
                shades(raw['ice'][0], [(10, (120, 190, 235), 0), (50, (175, 220, 245), .7), (100, (240, 250, 255), .97)]))

@layer
def sst():
    v, t = newest(['GHRSST_L4_MUR_Sea_Surface_Temperature'], (1, 2, 3), 'GHRSST_Sea_Surface_Temperature')
    r = shades(v, [(-2, (40, 20, 90), .9), (5, (30, 80, 180), .9), (13, (30, 160, 190), .9), (20, (120, 200, 120), .9), (25, (250, 200, 70), .9), (29, (240, 100, 40), .9), (33, (160, 10, 30), .9)])
    publish('sea-temperature', 'Sea temperature', 'Temperature of the sea surface.', 'GHRSST MUR via NASA GIBS', t, r)

@layer
def fires():
    a = np.zeros((H, W), bool); newest_day = 2
    for l in ('VIIRS_NOAA20_Thermal_Anomalies_375m_All', 'VIIRS_NOAA21_Thermal_Anomalies_375m_All'):
        got = []
        for d in (0, 1, 2):   # today's picture only appears a few hours into the UTC day
            if len(got) == 2: break
            try: a |= gibs(l, day(d), tries=1 if d == 0 else 3)[..., 3] > 128; got.append(d)
            except UnidentifiedImageError: print(l, day(d), 'not available')
        if got: newest_day = min(newest_day, got[0])
    if not a.any(): raise RuntimeError('no fires layer')
    # the source draws every heat spot as a large dot: keep only the middle of each
    e = nd.distance_transform_edt(a); a = (e > 0) & (e == nd.maximum_filter(e, 5))
    glow = np.clip(nd.gaussian_filter(nd.binary_dilation(a, iterations=2).astype('f4'), 1.8) * 1.6, 0, 1)
    r = shades(np.maximum(glow, a * .8), [(0, (255, 60, 0), 0), (.5, (255, 110, 10), .75), (1, (255, 225, 120), 1)])
    publish('fires', 'Fires', 'Heat spots from the last two days: wildfires, farm burning, gas flares and volcanoes.', 'NOAA-20/21 VIIRS via NASA GIBS', day(newest_day), r)

@layer
def lights():
    v, t = newest(['VIIRS_NOAA20_GapFilled_BRDF_Corrected_DayNightBand_Radiance'], (1, 2, 3), 'VIIRS_DayNightBand_At_Sensor_Radiance')
    made['lights'] = shades(v, [(.8, (255, 180, 90), 0), (4, (255, 200, 120), .75), (30, (255, 240, 205), 1)])
    made['lights'][..., 3] = made['lights'][..., 3] * ss(-lat[:, None] - 2 * (np.abs(lon) > 165), -70.2, -69.4)      # beyond this the source mostly shows aurora and swath-edge streaks, a little further south at the date line
    publish('city-lights', 'City lights', 'Lights at night, cloud-free and updated daily. Shown over a darkened ground. Stops at 70 degrees north, where the source shows false lights.', 'NASA Black Marble, NOAA-20 VIIRS, via NASA GIBS', t,
            made['lights'], dark=True)

@layer
def night():
    made['night'] = shades(sun(), [(-.2, (2, 4, 14), .82), (-.05, (4, 8, 24), .6), (.08, (10, 14, 34), 0)])
    publish('night', 'Night shadow', "The night side of the Earth at the map's time, worked out from the sun's position.", 'Calculated', T, made['night'], kind='calculated')

@layer
def day_night():
    """Everything together: clouds, then the night shadow, then city lights where it is dark."""
    big = (8192, 4096); c = made.get('clouds', ir); src = SAT + '; NOAA-20/21 VIIRS'
    sky = Image.alpha_composite(white(c), Image.fromarray(made['night'], 'RGBA').resize(big, Image.BICUBIC))
    publish('day-night', 'Day and night', 'Clouds with the night side in shadow.', src + '; night calculated', T, sky, top=8192)
    if 'lights' not in made: return
    l = made['lights'].copy(); cover = np.asarray(c.resize((W, H), Image.BOX)).astype('f4') / 255
    l[..., 3] = l[..., 3] * ss(-sun(), -.02, .12) * (1 - .85 * cover)       # thick cloud hides the lights below it
    lit = Image.alpha_composite(sky, Image.fromarray(l, 'RGBA').resize(big, Image.BICUBIC))
    publish('day-night-lights', 'Day and night with city lights', 'Clouds with the night side in shadow and city lights glowing through gaps in the cloud.',
            src + '; NASA Black Marble; night calculated', T, lit, top=8192)

json.dump(dict(time=T, ground=dict(file='ground.jpg', time=ground_time, live_share_of_land=round(ground_real, 3), sizes=[f'{a}x{b}' for a, b in sizes]), layers=entries),
          open(f'{out}/layers.json', 'w'), indent=1)
print(len(entries), 'layers')
