"""C0a: pyram vs an independent normal-mode sum for a Pekeris waveguide (lossy fluid half-space bottom).
Pass (FREEZE): RMS difference of the frozen metric profile TL_s (depths 10-50 m, +-5 km) <= 1.5 dB over 20-200 km."""
import os, sys, json
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
import pe

D, C1, RHO1 = 1000.0, 1500.0, 1.0
C2, RHO2, ATT = 1600.0, 1.6, 0.5
ZS = 500.0
ETA = 1 / (40 * np.pi * np.log10(np.e))


def modes(f):
    w = 2 * np.pi * f
    k1 = w / C1
    k2r = w / C2
    k2 = k2r * (1 + 1j * ETA * ATT)

    def F(kr, k2v):
        kz = np.sqrt(k1 ** 2 - kr ** 2 + 0j)
        g = np.sqrt(kr ** 2 - k2v ** 2 + 0j)
        return RHO1 * g * np.sin(kz * D) + RHO2 * kz * np.cos(kz * D)

    # lossless real roots in (k2r, k1)
    xs = np.linspace(k2r * (1 + 1e-9), k1 * (1 - 1e-9), 20000)
    fv = np.real(F(xs, k2r))
    roots = []
    for i in range(len(xs) - 1):
        if np.sign(fv[i]) != np.sign(fv[i + 1]):
            roots.append(brentq(lambda x: np.real(F(x, k2r)), xs[i], xs[i + 1]))
    out = []
    for kr0 in roots:  # Newton (secant) to the lossy complex root
        a, b = kr0 + 0j, kr0 * (1 + 1e-7) + 0j
        fa, fb = F(a, k2), F(b, k2)
        for _ in range(60):
            c = b - fb * (b - a) / (fb - fa)
            a, fa, b, fb = b, fb, c, F(c, k2)
            if abs(b - a) < 1e-14 * abs(b):
                break
        kr = b
        kz = np.sqrt(k1 ** 2 - kr ** 2 + 0j)
        g = np.sqrt(kr ** 2 - k2 ** 2 + 0j)
        norm = (D / 2 - np.sin(2 * kz * D) / (4 * kz)) / RHO1 + np.sin(kz * D) ** 2 / (2 * g * RHO2)
        A = 1 / np.sqrt(norm)
        out.append((kr, kz, A))
    return out


def field(f, r, z):
    p = np.zeros((len(z), len(r)), complex)
    for kr, kz, A in modes(f):
        psi_s = A * np.sin(kz * ZS)
        psi_z = A * np.sin(kz * z)
        p += np.outer(psi_z, psi_s * np.sqrt(2 / (np.pi * kr * r)) * np.exp(1j * (kr * r - np.pi / 4)))
    p *= 1j / (4 * RHO1)
    return -20 * np.log10(np.abs(4 * np.pi * p))


def main():
    res = {}
    env = dict(r=np.array([0.0, 210e3]), zb=np.array([D, D]), rp=np.array([0.0]),
               zss=np.array([0.0, 2000.0]), c=np.array([[C1], [C1]]))
    for f in (5.0, 15.0):
        rr, zz, tlg = pe.run_pe(env, f, ZS, seabed='primary')  # seabed primary = 1600, 1.6, 0.5
        tlm = field(f, rr, zz)
        a = pe.tl_s_profile(rr, zz, tlg)
        b = pe.tl_s_profile(rr, zz, tlm)
        m = (rr >= 20e3) & (rr <= 200e3)
        rms = float(np.sqrt(np.mean((a[m] - b[m]) ** 2)))
        res[f'{f:g}Hz'] = dict(rms_db=rms, n_modes=len(modes(f)), mean_diff_db=float(np.mean(a[m] - b[m])),
                               tl_pe_100km=float(np.interp(100e3, rr, a)), tl_nm_100km=float(np.interp(100e3, rr, b)),
                               passed=rms <= 1.5)
        print(f, res[f'{f:g}Hz'])
    res['pass'] = all(v['passed'] for k, v in res.items() if k.endswith('Hz'))
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'c0a_result.json'), 'w'), indent=1)
    print('C0a PASS' if res['pass'] else 'C0a FAIL')


if __name__ == '__main__':
    main()
