"""Simple aperture photometry of a star in TESSCut cubes, fold at P. Usage: apphot.py <dir> ra dec P t0 dur_h"""
import sys, glob, numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
d, ra, dec, P, t0, dur = sys.argv[1], *map(float, sys.argv[2:7])
dur /= 24
src = SkyCoord(ra * u.deg, dec * u.deg)
T, F, S = [], [], []
for f in sorted(glob.glob(d + "/*.fits")):
    with fits.open(f) as h:
        tab = h[1].data; w = WCS(h[2].header)
        t = tab["TIME"]; fl = tab["FLUX"]; q = tab["QUALITY"]
    ok = np.isfinite(t) & (q == 0)
    t, fl = t[ok], fl[ok]
    sx, sy = w.world_to_pixel(src)
    yy, xx = np.mgrid[0:fl.shape[1], 0:fl.shape[2]]
    ap = np.hypot(xx - sx, yy - sy) < 1.0
    if ap.sum() == 0:
        continue
    lc = np.nansum(fl[:, ap], axis=1)
    good = np.isfinite(lc) & (lc > 0)
    t, lc = t[good], lc[good]
    if len(t) < 200:
        continue
    # running-median detrend (1.5 d) per contiguous segment
    s = pd.Series(lc, index=pd.to_timedelta(t - t[0], unit="D"))
    tr = s.rolling(pd.Timedelta(days=1.5), center=True, min_periods=5).median().to_numpy()
    T.append(t); F.append(lc / tr); S.append(np.full(len(t), int(f.split("tess-s")[1][:4])))
t = np.concatenate(T); f = np.concatenate(F)
ok = np.isfinite(f) & (f - 1 < 6 * 1.4826 * np.nanmedian(np.abs(f - 1))) & (f > 0.5); t, f = t[ok], f[ok]  # clip upward outliers (scattered light) only, keep dips
x = (((t - t0) / P + 0.5) % 1 - 0.5) * P
i = np.abs(x) < dur / 2
o = (np.abs(x) > dur) & (np.abs(x) < 3 * dur)
depth = np.median(f[o]) - np.median(f[i])
err = 1.4826 * np.median(np.abs(f[o] - np.median(f[o]))) / np.sqrt(i.sum())
print(f"aperture at {sys.argv[2]},{sys.argv[3]}: depth at P={P} = {depth*1e6:.0f} +- {err*1e6:.0f} ppm ({depth/err:.1f} sigma), n_in={i.sum()}")
ph2 = (((t - t0) / P) % 1 - 0.5) * P
i2 = np.abs(ph2) < dur / 2
o2 = (np.abs(ph2) > dur) & (np.abs(ph2) < 3 * dur)
d2 = np.median(f[o2]) - np.median(f[i2]); e2 = 1.4826 * np.median(np.abs(f[o2] - np.median(f[o2]))) / np.sqrt(i2.sum())
print(f"  secondary (phase 0.5): {d2*1e6:.0f} +- {e2*1e6:.0f} ppm")
n = np.round((t - t0) / P)
odd = i & (n % 2 == 1); even = i & (n % 2 == 0)
print(f"  odd {(np.median(f[o]) - np.median(f[odd]))*1e6:.0f} ppm, even {(np.median(f[o]) - np.median(f[even]))*1e6:.0f} ppm")
