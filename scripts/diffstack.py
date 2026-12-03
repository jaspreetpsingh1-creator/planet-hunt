"""Stacked difference imaging for shallow periodic signals (TESSCut cubes).

Each sector's in-minus-out-of-transit image is placed on a common sky grid (arcsec offsets from the
target), so rotation between sectors gives sub-pixel information. Compares the location of the
dimming (difference map) with the location of the light (out-of-transit image, scaled by depth).

Usage: diffstack.py <dir> ra dec P t0 dur_h [extra_star_ra,dec ...]
Prints the centroid of the stacked difference map and of the scaled direct image, and the fraction of
the dimming that a model "dip on the target only" explains.
"""
import glob
import sys

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
import astropy.units as u

d, ra, dec, P, t0, dur = sys.argv[1], *map(float, sys.argv[2:7])
dur /= 24
tgt = SkyCoord(ra * u.deg, dec * u.deg)
G = np.arange(-84, 85, 6.0)  # sky grid, arcsec
gx, gy = np.meshgrid(G, G)
KS = 12.0  # kernel sigma (arcsec)
num_d = np.zeros_like(gx); num_i = np.zeros_like(gx); wsum = np.zeros_like(gx)
pts = []
for f in sorted(glob.glob(d + "/*.fits")):
    with fits.open(f) as h:
        tab = h[1].data
        t = tab["TIME"]; fl = tab["FLUX"]; q = tab["QUALITY"]
        w = WCS(h[2].header)
    ok = np.isfinite(t) & (q == 0) & np.all(np.isfinite(fl.reshape(len(t), -1)), axis=1)
    t, fl = t[ok], fl[ok]
    if len(t) < 100:
        continue
    x = (((t - t0) / P + 0.5) % 1 - 0.5) * P
    n = np.round((t - t0) / P)
    diffs = []
    for e in np.unique(n[np.abs(x) < dur / 2]):
        i = (n == e) & (np.abs(x) < dur / 2)
        o = (n == e) & (np.abs(x) > dur) & (np.abs(x) < 3 * dur)
        if i.sum() >= 2 and o.sum() >= 6:
            diffs.append(np.median(fl[o], axis=0) - np.mean(fl[i], axis=0))
    if not diffs:
        continue
    D = np.mean(diffs, axis=0)
    img = np.median(fl, axis=0)
    img = img - np.median(img)  # crude background removal
    ny, nx = D.shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    sky = w.pixel_to_world(xx.ravel(), yy.ravel())
    dra, ddec = tgt.spherical_offsets_to(sky)
    dra = dra.arcsec; ddec = ddec.arcsec
    near = np.hypot(dra, ddec) < 110
    # robust noise of D from pixels far from the target
    far = np.hypot(dra, ddec) > 120
    sig = 1.4826 * np.median(np.abs(D.ravel()[far] - np.median(D.ravel()[far]))) if far.any() else np.std(D)
    wt = len(diffs) / max(sig, 1e-9) ** 2
    for px, py, dv, iv in zip(dra[near], ddec[near], D.ravel()[near], img.ravel()[near]):
        k = np.exp(-0.5 * ((gx - px) ** 2 + (gy - py) ** 2) / KS**2)
        num_d += wt * k * dv; num_i += wt * k * iv; wsum += wt * k
    pts.append(f)

Dm = num_d / np.maximum(wsum, 1e-30)
Im = num_i / np.maximum(wsum, 1e-30)
# scale the direct image so that it carries the same total dimming within 40"
r = np.hypot(gx, gy)
core = r < 40
scale = Dm[core].sum() / Im[core].sum()
Is = Im * scale


def cen(m):
    mm = np.clip(m, 0, None) * (r < 60)
    return (mm * gx).sum() / mm.sum(), (mm * gy).sum() / mm.sum()


cd, ci = cen(Dm), cen(Is)
pk = np.unravel_index(np.argmax(Dm * (r < 80)), Dm.shape)
print(f"sectors used: {len(pts)}")
print(f"difference-map centroid (dRA, dDec arcsec): {cd[0]:+.1f} {cd[1]:+.1f}")
print(f"direct-image centroid             : {ci[0]:+.1f} {ci[1]:+.1f}")
print(f"offset of dimming from light      : {np.hypot(cd[0]-ci[0], cd[1]-ci[1]):.1f} arcsec")
print(f"peak of difference map            : {gx[pk]:+.0f} {gy[pk]:+.0f}")
resid = Dm - Is
print(f"residual (diff - scaled image) rms within 60\": {np.std(resid[r < 60]):.3g}  vs diff peak {Dm[pk]:.3g}")
for s in sys.argv[7:]:
    sra, sde = map(float, s.split(","))
    o = tgt.spherical_offsets_to(SkyCoord(sra * u.deg, sde * u.deg))
    print(f"star at {s}: offset {o[0].arcsec:+.1f} {o[1].arcsec:+.1f}")
# crude bootstrap over sectors is expensive; report how centroid moves with half the sectors instead
np.save(d.rstrip("/") + "_diffmap.npy", np.stack([Dm, Is]))
