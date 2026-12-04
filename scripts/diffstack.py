"""WARNING: for shallow signals (< ~1000 ppm) the null test shows these map statistics are dominated by
systematics in short windows; use diffcen.py for locating shallow signals. Fine for deep, strong signals.

Stacked difference imaging for shallow periodic signals (TESSCut cubes), with a null test.

Each sector's in-minus-out-of-transit image is placed on a common sky grid (arcsec offsets from the
target), so rotation between sectors gives sub-pixel information. The same is done at NULL phases
(the ephemeris shifted by fractions of the period, where there is no transit) to measure how much the
statistics scatter from noise alone.

Statistics use the SIGNED difference map (noise averages to zero), within 40" of the target:
  S0 = sum D           (total dimming near the target)
  Sx, Sy = sum D * x, sum D * y   (first moments)
Centroid = (Sx/S0, Sy/S0); its error = scatter of the null Sx, Sy divided by S0.
Detection significance = S0 / scatter of null S0.

Usage: diffstack.py <dir> ra dec P t0 dur_h [star_ra,star_dec ...]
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
G = np.arange(-84, 85, 6.0)
gx, gy = np.meshgrid(G, G)
KS = 12.0
SHIFTS = [0.0] + [round(x, 3) for x in np.linspace(0.12, 0.88, 20) if abs(x - 0.5) > 0.03]  # first = real
num = np.zeros((len(SHIFTS),) + gx.shape)
wsum = np.zeros(gx.shape)
img_num = np.zeros(gx.shape)
nsec = 0


def diff_image(t, fl, t0s):
    x = (((t - t0s) / P + 0.5) % 1 - 0.5) * P
    n = np.round((t - t0s) / P)
    out = []
    for e in np.unique(n[np.abs(x) < dur / 2]):
        i = (n == e) & (np.abs(x) < dur / 2)
        o = (n == e) & (np.abs(x) > dur) & (np.abs(x) < 3 * dur)
        if i.sum() >= 2 and o.sum() >= 6:
            out.append(np.median(fl[o], axis=0) - np.median(fl[i], axis=0))
    return out


for f in sorted(glob.glob(d + "/*.fits")):
    with fits.open(f) as h:
        tab = h[1].data
        t = tab["TIME"]; fl = tab["FLUX"]; q = tab["QUALITY"]
        w = WCS(h[2].header)
    ok = np.isfinite(t) & (q == 0) & np.all(np.isfinite(fl.reshape(len(t), -1)), axis=1)
    t, fl = t[ok], fl[ok]
    if len(t) < 100:
        continue
    ny, nx = fl.shape[1:]
    yy, xx = np.mgrid[0:ny, 0:nx]
    sky = w.pixel_to_world(xx.ravel(), yy.ravel())
    dra, ddec = tgt.spherical_offsets_to(sky)
    dra = dra.arcsec; ddec = ddec.arcsec
    near = np.hypot(dra, ddec) < 110
    far = np.hypot(dra, ddec) > 120
    K = np.exp(-0.5 * ((gx[None] - dra[near][:, None, None]) ** 2 + (gy[None] - ddec[near][:, None, None]) ** 2) / KS**2)
    Ds = []
    for s in SHIFTS:
        Ds.append(diff_image(t, fl, t0 + s * P))
    if not Ds[0]:
        continue
    D0 = np.median(Ds[0], axis=0).ravel()
    sig = 1.4826 * np.median(np.abs(D0[far] - np.median(D0[far]))) if far.any() else np.std(D0)
    wt = len(Ds[0]) / max(sig, 1e-9) ** 2
    wsum += wt * K.sum(0)
    img = np.median(fl, axis=0).ravel()
    img = img - np.median(img)
    img_num += wt * np.tensordot(img[near], K, axes=1)
    for k, dl in enumerate(Ds):
        if dl:
            num[k] += wt * np.tensordot(np.median(dl, axis=0).ravel()[near], K, axes=1)
    nsec += 1

M = num / np.maximum(wsum, 1e-30)
I = img_num / np.maximum(wsum, 1e-30)
r = np.hypot(gx, gy)
core = r < 40
S0 = (M * core).sum(axis=(1, 2)); Sx = (M * gx * core).sum(axis=(1, 2)); Sy = (M * gy * core).sum(axis=(1, 2))
rstd = lambda a: 1.4826 * np.median(np.abs(a - np.median(a)))
n0, nx_, ny_ = rstd(S0[1:]), rstd(Sx[1:]), rstd(Sy[1:])
cx, cy = Sx[0] / S0[0], Sy[0] / S0[0]
ex, ey = nx_ / abs(S0[0]), ny_ / abs(S0[0])
Ic = ((I * gx * core).sum() / (I * core).sum(), (I * gy * core).sum() / (I * core).sum())
print(f"sectors used: {nsec}")
print(f"dimming near target: {S0[0] / n0:.1f} sigma above null (null S0 values: {np.round(S0[1:] / n0, 1).tolist()})")
print(f"dimming centroid (dRA, dDec arcsec): {cx:+.1f} +- {ex:.1f}, {cy:+.1f} +- {ey:.1f}")
print(f"light centroid                       : {Ic[0]:+.1f}, {Ic[1]:+.1f}")
print(f"offset dimming - light: {np.hypot(cx - Ic[0], cy - Ic[1]):.1f} arcsec  "
      f"({np.hypot((cx - Ic[0]) / ex, (cy - Ic[1]) / ey) / np.sqrt(2):.1f} sigma per axis, rms)")
pk = np.unravel_index(np.argmax(M[0] * (r < 80)), M[0].shape)
print(f"peak of real difference map: {gx[pk]:+.0f} {gy[pk]:+.0f}  (value {M[0][pk]:.3g}; null peaks within 80\": "
      f"{np.round([np.max(m * (r < 80)) for m in M[1:]], 3).tolist()})")
for s in sys.argv[7:]:
    sra, sde = map(float, s.split(","))
    o = tgt.spherical_offsets_to(SkyCoord(sra * u.deg, sde * u.deg))
    dx, dy = o[0].arcsec, o[1].arcsec
    print(f"star at {s}: offset {dx:+.1f} {dy:+.1f}; distance from dimming centroid "
          f"{np.hypot((cx - dx) / ex, (cy - dy) / ey) / np.sqrt(2):.1f} sigma per axis")
np.save(d.rstrip("/") + "_diffmap.npy", np.concatenate([M, I[None]]))
