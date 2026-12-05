"""Linear ephemeris and upcoming transit windows for TIC 141423461.
Fits a common trapezoid transit shape with a separate mid-time per event (exposure-integrated),
takes mid-time errors from the scaled covariance, fits T(n) = T0 + nP with weights, and predicts transits.
Usage (repo root): python scripts/ephemeris_141423461.py"""
import sys
from pathlib import Path
import warnings
import numpy as np
warnings.filterwarnings("ignore", module="erfa")
from scipy.optimize import least_squares
from astropy.time import Time
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from planethunt import lightcurves  # noqa: E402
import closer_look as CL  # noqa: E402

TIC, P0, EPOCHS, NUM = 141423461, 169.84, [1428.26, 2107.62, 2277.45], [0, 4, 5]
lc = lightcurves.load(TIC); t, f = lc["t"].astype(float), lc["f"].astype(float)
ok = np.isfinite(t) & np.isfinite(f); t, f = t[ok], f[ok]
flat, _ = CL.flatten_masked(t, f, EPOCHS[0], P0, 0.5)
win = [(np.abs(t - e) < 1.0) & np.isfinite(flat) for e in EPOCHS]
expo = [np.full(w.sum(), 1 / 48 if e < 1700 else 1 / 144) for w, e in zip(win, EPOCHS)]  # 30-min, then 10-min


def trap(tt, tc, dep, T14, tau, ex, nsub=9):
    """Trapezoid (total duration T14, ingress tau), integrated over exposure ex."""
    off = (np.arange(nsub) + 0.5) / nsub - 0.5
    x = np.abs(tt[:, None] + off[None, :] * ex[:, None] - tc)
    y = np.clip((T14 / 2 - x) / max(tau, 1e-4), 0, 1)
    return 1 - dep * y.mean(axis=1)


def resid(p):
    dep, T14, tau = p[3:]
    return np.concatenate([flat[w] - trap(t[w], p[k], dep, T14, tau, ex) for k, (w, ex) in enumerate(zip(win, expo))])


best = None
for T14 in (0.30, 0.36, 0.42):
    for tau in (0.02, 0.05):
        r = least_squares(resid, EPOCHS + [0.013, T14, tau],
                          bounds=([e - .1 for e in EPOCHS] + [0.002, 0.1, 0.003], [e + .1 for e in EPOCHS] + [0.05, 0.8, 0.2]))
        best = r if best is None or r.cost < best.cost else best
J = best.jac; s2 = 2 * best.cost / (len(best.fun) - len(best.x))
cov = np.linalg.pinv(J.T @ J) * s2
tm, te = best.x[:3], np.sqrt(np.diag(cov))[:3]
# per-event scatter-based errors can be underestimated by red noise: inflate by beta from residual binning
res = best.fun; beta = max(1.0, np.std([res[i:i + 6].mean() for i in range(0, len(res) - 6, 6)]) / (np.std(res) / np.sqrt(6)))
te = te * beta
print(f"depth={best.x[3]*100:.2f}%  T14={best.x[4]*24:.2f} h  ingress={best.x[5]*24*60:.0f} min  red-noise beta={beta:.2f}")
for n, m, e in zip(NUM, tm, te):
    print(f"epoch {n}: Tmid = {m:.4f} +- {e:.4f} BTJD ({e*24*60:.0f} min)")
A = np.vstack([np.ones(3), NUM]).T; W = np.diag(1 / te ** 2)
C = np.linalg.inv(A.T @ W @ A); T0, P = C @ A.T @ W @ tm
chi2 = float(((tm - A @ [T0, P]) ** 2 / te ** 2).sum())
C = C * max(1.0, chi2 / 1)  # 1 dof: inflate if residuals exceed errors
print(f"T0 = {T0:.4f} +- {np.sqrt(C[0,0]):.4f} BTJD,  P = {P:.4f} +- {np.sqrt(C[1,1]):.4f} d,  chi2 = {chi2:.2f} (1 dof)")
print("Predicted transits (2026-2028):")
for n in range(6, 25):
    tc = T0 + n * P; sig = np.sqrt(C[0, 0] + n ** 2 * C[1, 1] + 2 * n * C[0, 1])
    d = Time(tc + 2457000, format="jd", scale="tdb").utc
    if 2026.9 < float(d.decimalyear) < 2028.6:
        print(f"  n={n}: BTJD {tc:.3f} +- {sig:.3f}  ({d.iso[:16]} UTC, +- {sig*24:.1f} h)")
