"""PE runner (pyram = RAM split-step Pade) and the frozen metric (TL_s, BL)."""
import numpy as np
from pyram.PyRAM import PyRAM

SEABED = {'primary': (1600.0, 1.6, 0.5), 'basalt': (2400.0, 2.2, 0.2)}
FLAT_REF_DEPTH = 5500.0
ZR_BAND = (10.0, 50.0)
R_WIN = 5e3


def run_pe(env, freq, zs, seabed='primary', flat=False, dz=None, dr=None, np_pade=8, zr=30.0):
    """Returns ranges (m), depths (m), TL grid (dB) for depths <= 60 m."""
    cb, rho, att = SEABED[seabed]
    r, zb = env['r'], env['zb'].copy()
    if flat:
        zb = np.full_like(zb, FLAT_REF_DEPTH)
    # decimate bathymetry to the points where it changes (pyram interpolates linearly)
    rbzb = np.c_[r, zb]
    zss, c = env['zss'], env['c']
    zmax_needed = max(zb.max(), zs) + 10
    if zss[-1] < zmax_needed:
        raise ValueError('SSP grid too shallow')
    z_sb = np.array([0.0])
    rp_sb = np.array([0.0])
    lam = 1500.0 / freq
    kw = dict(np=np_pade, zmplt=60.0, ndz=1, ndr=1, rmax=float(r[-1]), c0=1500.0)
    kw['dz'] = dz if dz is not None else 0.025 * lam  # refined per C0b (FREEZE A2)
    kw['dr'] = dr if dr is not None else 2.0 * lam  # refined per C0b (FREEZE A2)
    pr = PyRAM(freq, zs, zr, zss.astype(float), env['rp'].astype(float), c.astype(float),
               z_sb, rp_sb, np.array([[cb]]), np.array([[rho]]), np.array([[att]]), rbzb, **kw)
    out = pr.run()
    return out['Ranges'], out['Depths'], out['TL Grid']


def tl_s(ranges, depths, tlg, r_cell):
    """Frozen metric: incoherent mean of 10^(-TL/10) over depths 10-50 m and ranges r_cell +- 5 km."""
    zi = (depths >= ZR_BAND[0] - 1e-6) & (depths <= ZR_BAND[1] + 1e-6)
    ri = np.abs(ranges - r_cell) <= R_WIN
    I = 10 ** (-tlg[np.ix_(zi, ri)] / 10)
    return -10 * np.log10(I.mean())


def tl_s_profile(ranges, depths, tlg, win=R_WIN):
    """TL_s as a function of range (sliding +-win), for plots/controls."""
    zi = (depths >= ZR_BAND[0] - 1e-6) & (depths <= ZR_BAND[1] + 1e-6)
    I = (10 ** (-tlg[zi] / 10)).mean(0)
    dr = ranges[1] - ranges[0]
    k = max(1, int(round(win / dr)))
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    Is = np.convolve(I, ker, mode='same')
    return -10 * np.log10(np.maximum(Is, 1e-300))


def francois_garrison_db_per_km(f_hz, T=4.0, S=35.0, D=1.0, pH=8.0):
    """Francois-Garrison (1982) absorption, dB/km (f in Hz). Low-frequency boric-acid term dominates at 5-15 Hz."""
    f = f_hz / 1000.0
    c = 1412 + 3.21 * T + 1.19 * S + 0.0167 * D * 1000
    A1 = 8.86 / c * 10 ** (0.78 * pH - 5)
    P1 = 1.0
    f1 = 2.8 * np.sqrt(S / 35) * 10 ** (4 - 1245 / (T + 273))
    A2 = 21.44 * S / c * (1 + 0.025 * T)
    P2 = 1 - 1.37e-4 * D * 1000 + 6.2e-9 * (D * 1000) ** 2
    f2 = 8.17 * 10 ** (8 - 1990 / (T + 273)) / (1 + 0.0018 * (S - 35))
    A3 = 4.937e-4 - 2.59e-5 * T + 9.11e-7 * T ** 2 - 1.5e-8 * T ** 3
    P3 = 1 - 3.83e-5 * D * 1000 + 4.9e-10 * (D * 1000) ** 2
    return (A1 * P1 * f1 * f ** 2 / (f1 ** 2 + f ** 2) + A2 * P2 * f2 * f ** 2 / (f2 ** 2 + f ** 2) + A3 * P3 * f ** 2)


# ---------------- v2 (FREEZE A3) ----------------
def run_pe_full(env, freq, zs, seabed='primary', flat=False, dz=None, dr=None, np_pade=8):
    """Full-depth TL grid at ~5 m depth and ~1 km range output spacing."""
    cb, rho, att = SEABED[seabed]
    r, zb = env['r'], env['zb'].copy()
    if flat:
        zb = np.full_like(zb, FLAT_REF_DEPTH)
    zss, c = env['zss'], env['c']
    if zss[-1] < max(zb.max(), zs) + 10:
        raise ValueError('SSP grid too shallow')
    lam = 1500.0 / freq
    dz = dz if dz is not None else 0.025 * lam
    dr = dr if dr is not None else 2.0 * lam
    ndz = max(1, int(round(5.0 / dz)))
    ndr = max(1, int(round(1000.0 / dr)))
    kw = dict(np=np_pade, zmplt=float(min(zb.max(), 6000.0)), ndz=ndz, ndr=ndr, rmax=float(r[-1]), c0=1500.0, dz=dz, dr=dr)
    pr = PyRAM(freq, zs, 30.0, zss.astype(float), env['rp'].astype(float), c.astype(float),
               np.array([0.0]), np.array([0.0]), np.array([[cb]]), np.array([[rho]]), np.array([[att]]),
               np.c_[r, zb], **kw)
    out = pr.run()
    return out['Ranges'], out['Depths'], out['TL Grid'], zb


def metric(ranges, depths, tlg, zb_r, zb, r_cell, win, kind):
    """kind 'M1': depths 10-50 m; 'M2': depths 200 m to min(2000, seafloor-50) per range column.
    Incoherent mean over the band and over |r - r_cell| <= win. Returns dB (NaN if no valid samples)."""
    ri = np.where(np.abs(ranges - r_cell) <= win)[0]
    I = 10 ** (-tlg[:, ri] / 10)
    zloc = np.interp(ranges[ri], zb_r, zb)
    if kind == 'M1':
        mask = (depths[:, None] >= 10 - 1e-6) & (depths[:, None] <= 50 + 1e-6) & (depths[:, None] < zloc[None, :])
    else:
        top = np.minimum(2000.0, zloc - 50.0)
        mask = (depths[:, None] >= 200.0) & (depths[:, None] <= top[None, :])
    if not mask.any():
        return float('nan')
    return float(-10 * np.log10(I[mask].mean()))


def all_metrics(ranges, depths, tlg, zb_r, zb, r_cell):
    return dict(v1=metric(ranges, depths, tlg, zb_r, zb, r_cell, 5e3, 'M1'),
                M1=metric(ranges, depths, tlg, zb_r, zb, r_cell, 40e3, 'M1'),
                M2=metric(ranges, depths, tlg, zb_r, zb, r_cell, 40e3, 'M2'))
