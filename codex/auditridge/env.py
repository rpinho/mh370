"""Environment for the N x 2D PE runs: bathymetry mosaic (GMRT), WOA23 JFM sound speed, geodesic paths."""
import os, glob
import numpy as np
import netCDF4
from pyproj import Geod

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
GEOD = Geod(ellps='WGS84')
RE = 6371e3

# ---------------- bathymetry ----------------
MOS_RES = 1 / 120.0  # 30 arc-sec
REGION = os.environ.get('HS_REGION', 'indian')  # 'atlantic' only for control C5 (FREEZE A5)
if REGION == 'atlantic':
    MOS_LAT0, MOS_LAT1, MOS_LON0, MOS_LON1 = -50.0, -5.0, -65.0, -10.0
    TILE_DIR, MOS_FILE, WOA_LON = 'gmrt_atl', 'bathy_mosaic_30s_atl.npy', (-70.0, -5.0)
else:
    MOS_LAT0, MOS_LAT1, MOS_LON0, MOS_LON1 = -45.0, 10.0, 40.0, 125.0
    TILE_DIR, MOS_FILE, WOA_LON = 'gmrt', 'bathy_mosaic_30s.npy', (35.0, 125.0)
_MOS = None


def build_mosaic():
    """Resample the GMRT 'low' tiles (regular lat/lon, row 0 = north) onto one 30" grid (bilinear), NaN-aware."""
    out = os.path.join(DATA, MOS_FILE)
    if os.path.exists(out):
        return np.load(out, mmap_mode='r')
    from scipy.interpolate import RegularGridInterpolator
    lat = np.arange(MOS_LAT0, MOS_LAT1 + 1e-9, MOS_RES)
    lon = np.arange(MOS_LON0, MOS_LON1 + 1e-9, MOS_RES)
    acc = np.zeros((lat.size, lon.size), np.float64)
    cnt = np.zeros((lat.size, lon.size), np.float32)
    for f in sorted(glob.glob(os.path.join(DATA, TILE_DIR, 'tile_*.nc'))):
        d = netCDF4.Dataset(f)
        nx, ny = [int(v) for v in d['dimension'][:]]
        z = np.asarray(d['z'][:], dtype=np.float64).reshape(ny, nx)[::-1]  # flip to south->north
        x = np.linspace(*d['x_range'][:], nx)
        y = np.linspace(*d['y_range'][:], ny)
        d.close()
        i0, i1 = np.searchsorted(lat, y[0]), np.searchsorted(lat, y[-1], side='right')
        j0, j1 = np.searchsorted(lon, x[0]), np.searchsorted(lon, x[-1], side='right')
        if i1 <= i0 or j1 <= j0:
            continue
        it = RegularGridInterpolator((y, x), z, bounds_error=False, fill_value=np.nan)
        LA, LO = np.meshgrid(lat[i0:i1], lon[j0:j1], indexing='ij')
        v = it((LA, LO))
        ok = np.isfinite(v)
        acc[i0:i1, j0:j1][ok] += v[ok]
        cnt[i0:i1, j0:j1][ok] += 1
    mos = np.where(cnt > 0, acc / np.maximum(cnt, 1), np.nan).astype(np.float32)
    # tile edges can be NaN in GMRT output: fill NaN cells that have finite neighbours (2 passes, 3x3 mean)
    # Done in row chunks so the 9-way stack stays small (referee R2 item 7); same result as the unchunked version.
    ny_, nx_ = mos.shape
    for _ in range(2):
        p = np.pad(mos, 1, constant_values=np.nan)
        new = mos.copy()
        for r0 in range(0, ny_, 512):
            r1 = min(ny_, r0 + 512)
            blk = mos[r0:r1]
            stack = np.stack([p[1 + di + r0:1 + di + r1, 1 + dj:1 + dj + nx_]
                              for di in (-1, 0, 1) for dj in (-1, 0, 1)])
            with np.errstate(all='ignore'):
                fill = np.nanmean(stack, 0)
            new[r0:r1] = np.where(np.isnan(blk) & np.isfinite(fill), fill, blk)
        mos = new.astype(np.float32)
    nmiss = int(np.isnan(mos).sum())
    print(f'mosaic {mos.shape}, NaN cells {nmiss}')
    np.save(out, mos)
    return mos


def mosaic():
    global _MOS
    if _MOS is None:
        _MOS = np.asarray(build_mosaic())
    return _MOS


def elevation(lat, lon):
    """Bilinear elevation (m, + up) from the mosaic."""
    m = mosaic()
    fi = (np.asarray(lat) - MOS_LAT0) / MOS_RES
    fj = (np.asarray(lon) - MOS_LON0) / MOS_RES
    i = np.clip(np.floor(fi).astype(int), 0, m.shape[0] - 2)
    j = np.clip(np.floor(fj).astype(int), 0, m.shape[1] - 2)
    a, b = fi - i, fj - j
    outside = (fi < 0) | (fi > m.shape[0] - 1) | (fj < 0) | (fj > m.shape[1] - 1)
    v = np.where(outside, np.nan, 1.0) * (m[i, j] * (1 - a) * (1 - b) + m[i + 1, j] * a * (1 - b) + m[i, j + 1] * (1 - a) * b + m[i + 1, j + 1] * a * b)
    return v


# ---------------- sound speed ----------------
_WOA = None


def mackenzie(T, S, D):
    return (1448.96 + 4.591 * T - 5.304e-2 * T ** 2 + 2.374e-4 * T ** 3 + 1.340 * (S - 35) + 1.630e-2 * D
            + 1.675e-7 * D ** 2 - 1.025e-2 * T * (S - 35) - 7.139e-13 * T * D ** 3)


def woa():
    """WOA23 decav season 13 (JFM) 1-degree: returns depth, lat, lon, c[depth, lat, lon] (NaN where no data)."""
    global _WOA
    if _WOA is None:
        dt = netCDF4.Dataset(os.path.join(DATA, 'woa', 'woa23_decav_t13_01.nc'))
        ds = netCDF4.Dataset(os.path.join(DATA, 'woa', 'woa23_decav_s13_01.nc'))
        lat = dt['lat'][:].data
        lon = dt['lon'][:].data
        dep = dt['depth'][:].data
        la = (lat >= -55) & (lat <= 15)
        lo = (lon >= WOA_LON[0]) & (lon <= WOA_LON[1])
        T = np.ma.filled(dt['t_an'][0][:, la][:, :, lo].astype(float), np.nan)
        S = np.ma.filled(ds['s_an'][0][:, la][:, :, lo].astype(float), np.nan)
        c = mackenzie(T, S, dep[:, None, None])
        _WOA = (dep, lat[la], lon[lo], c)
    return _WOA


def ssp_at(lat, lon, zmax=9500.0):
    """Sound-speed profile at the nearest WOA cell whose column reaches deepest (search radius up to 3 deg).
    Below the deepest valid level: extrapolate with the deep-water pressure gradient 0.017 1/s.
    Returns depth grid (fixed: WOA levels then every 250 m to zmax) and c, with earth-flattening applied."""
    dep, la, lo, c = woa()
    zgrid = np.concatenate([dep, np.arange(dep[-1] + 250, zmax + 1, 250)])
    i0 = np.argmin(np.abs(la - lat))
    j0 = np.argmin(np.abs(lo - lon))
    best = None
    for r in range(0, 4):
        cands = []
        for di in range(-r, r + 1):
            for dj in range(-r, r + 1):
                if max(abs(di), abs(dj)) != r:
                    continue
                i, j = i0 + di, j0 + dj
                if 0 <= i < len(la) and 0 <= j < len(lo):
                    col = c[:, i, j]
                    nv = int(np.isfinite(col).sum())
                    if nv > 0 and np.isfinite(col[0]):
                        cands.append((nv, -(di * di + dj * dj), i, j))
        if cands:
            cands.sort(reverse=True)
            nv, _, i, j = cands[0]
            if best is None or nv > best[0]:
                best = (nv, i, j)
            if nv >= 0.9 * len(dep) or r >= 2:
                break
    nv, i, j = best
    col = c[:, i, j]
    ok = np.isfinite(col)
    zk, ck = dep[ok], col[ok]
    out = np.interp(zgrid, zk, ck)
    deep = zgrid > zk[-1]
    out[deep] = ck[-1] + 0.017 * (zgrid[deep] - zk[-1])
    out = out * (1 + zgrid / RE)  # earth-flattening
    return zgrid, out


# ---------------- paths ----------------
def geodesic(lat0, lon0, lat1, lon1, step_m=1000.0):
    az, _, dist = GEOD.inv(lon0, lat0, lon1, lat1)
    n = max(2, int(np.ceil(dist / step_m)) + 1)
    r = np.linspace(0, dist, n)
    lons, lats, _ = GEOD.fwd(np.full(n, lon0), np.full(n, lat0), np.full(n, az), r)
    return r, lats, lons, dist, az


def path_env(lat0, lon0, lat1, lon1, ssp_step_m=50e3, extend_m=10e3):
    """Station (lat0, lon0) -> cell (lat1, lon1), extended by extend_m beyond the cell (for the +-5 km window).
    Returns dict with r, depth (m, positive down; land -> 5 m), SSP ranges, depth grid, c[z, nprof]."""
    az, _, dist = GEOD.inv(lon0, lat0, lon1, lat1)
    total = dist + extend_m
    n = int(np.ceil(total / 1000.0)) + 1
    r = np.linspace(0, total, n)
    lons, lats, _ = GEOD.fwd(np.full(n, lon0), np.full(n, lat0), np.full(n, az), r)
    zb = -elevation(lats, lons)
    if not np.all(np.isfinite(zb)):
        raise ValueError('path leaves the bathymetry mosaic (NaN)')
    zb = np.maximum(zb, 5.0)
    rp = np.arange(0, total + 1, ssp_step_m)
    profs = []
    for rr in rp:
        lo_, la_, _ = GEOD.fwd(lon0, lat0, az, rr)
        zg, cc = ssp_at(la_, lo_)
        profs.append(cc)
    return dict(r=r, zb=zb, lats=lats, lons=lons, rp=rp, zss=zg, c=np.array(profs).T, dist=dist, az=az)
