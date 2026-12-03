"""Difference imaging for a periodic signal from TESSCut cubes. Usage: diffimg.py <dir> ra dec P t0 dur_h"""
import sys, glob, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
d, ra, dec, P, t0, dur = sys.argv[1], *map(float, sys.argv[2:7])
dur /= 24
tgt = SkyCoord(ra * u.deg, dec * u.deg)
rows = []
stack_n = 0
for f in sorted(glob.glob(d + "/*.fits")):
    with fits.open(f) as h:
        tab = h[1].data
        t = tab["TIME"]; fl = tab["FLUX"]; q = tab["QUALITY"]
        w = WCS(h[2].header)
    ok = np.isfinite(t) & (q == 0) & np.all(np.isfinite(fl.reshape(len(t), -1)), axis=1)
    t, fl = t[ok], fl[ok]
    x = (((t - t0) / P + 0.5) % 1 - 0.5) * P
    n = np.round((t - t0) / P)
    diffs = []
    for e in np.unique(n[np.abs(x) < dur / 2]):
        i = (n == e) & (np.abs(x) < dur / 2)
        o = (n == e) & (np.abs(x) > dur) & (np.abs(x) < 3 * dur)
        if i.sum() >= 2 and o.sum() >= 6:
            diffs.append(np.median(fl[o], axis=0) - np.mean(fl[i], axis=0))
    if len(diffs) < 1:
        continue
    D = np.mean(diffs, axis=0)
    img = np.median(fl, axis=0)
    tx, ty = w.world_to_pixel(tgt)
    # noise per pixel from scatter between transits
    noise = np.std(diffs, axis=0) / np.sqrt(len(diffs)) if len(diffs) > 2 else np.full_like(D, np.nan)
    py, px = np.unravel_index(np.nanargmax(D), D.shape)
    # flux-weighted centroid of the positive difference in a 3x3 box around its peak
    y0, y1, x0, x1 = max(py - 1, 0), min(py + 2, D.shape[0]), max(px - 1, 0), min(px + 2, D.shape[1])
    sub = np.clip(D[y0:y1, x0:x1], 0, None)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    cy, cx = (sub * yy).sum() / sub.sum(), (sub * xx).sum() / sub.sum()
    sky = w.pixel_to_world(cx, cy)
    dra = (sky.ra - tgt.ra).to(u.arcsec).value * np.cos(tgt.dec.rad)
    dde = (sky.dec - tgt.dec).to(u.arcsec).value
    snr_peak = D[py, px] / noise[py, px] if np.isfinite(noise[py, px]) and noise[py, px] > 0 else np.nan
    # also: diff value at the target pixel vs peak
    tpx = (int(round(float(ty))), int(round(float(tx))))
    at_t = D[tpx] / noise[tpx] if noise[tpx] > 0 else np.nan
    rows.append((f.split("/")[-1][:14], len(diffs), round(float(tx) - cx, 2), round(float(ty) - cy, 2), round(dra, 1), round(dde, 1), round(snr_peak, 1), round(at_t, 1)))
import pandas as pd
df = pd.DataFrame(rows, columns=["sector", "n_tr", "dx_px", "dy_px", "dRA", "dDec", "snr_peak", "snr_at_target"])
print(df.to_string(index=False))
g = df[df.snr_peak > 3]
print("sectors with snr_peak>3:", len(g), " median offset of dimming source (arcsec): dRA", g.dRA.median(), "dDec", g.dDec.median())
print("fraction of those where peak pixel is the target pixel (|dx|,|dy|<0.6):", ((g.dx_px.abs() < 0.6) & (g.dy_px.abs() < 0.6)).mean())
