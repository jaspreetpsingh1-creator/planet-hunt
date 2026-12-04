"""Per-sector difference-image centroid offsets (TESSCut cubes), combined over sectors.

For each sector: D = median(out of transit) - median(in transit) per transit, averaged over transits.
In a 3x3 pixel box around the target pixel, the flux-weighted centroid of D (the dimming) and of the
out-of-transit image (the light) are converted to sky offsets. Their difference is the "dimming offset":
~0 if the dip is on the target, pointing at the source if it comes from a neighbour (as long as the
neighbour is within or near the box; a source further away shows up as a large offset).

The median offset over sectors, with error 1.25 * MAD / sqrt(N), is printed, plus the same for a null
ephemeris (shifted by 0.3 P) as a check that the method does not invent offsets.

Usage: diffcen.py <dir> ra dec P t0 dur_h [star_ra,star_dec ...]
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


def sector_offset(t, fl, w, t0s):
    x = (((t - t0s) / P + 0.5) % 1 - 0.5) * P
    n = np.round((t - t0s) / P)
    diffs = []
    for e in np.unique(n[np.abs(x) < dur / 2]):
        i = (n == e) & (np.abs(x) < dur / 2)
        o = (n == e) & (np.abs(x) > dur) & (np.abs(x) < 3 * dur)
        if i.sum() >= 4 and o.sum() >= 8:
            diffs.append(np.median(fl[o], axis=0) - np.median(fl[i], axis=0))
    if not diffs:
        return None
    D = np.mean(diffs, axis=0)
    img = np.median(fl, axis=0)
    tx, ty = w.world_to_pixel(tgt)
    px, py = int(round(float(tx))), int(round(float(ty)))
    ny, nx = D.shape
    if not (1 <= px < nx - 1 and 1 <= py < ny - 1):
        return None
    sl = (slice(py - 1, py + 2), slice(px - 1, px + 2))
    yy, xx = np.mgrid[py - 1:py + 2, px - 1:px + 2]
    # noise per pixel of D from pixels away from the box
    mask = np.ones_like(D, bool); mask[py - 3:py + 4, px - 3:px + 4] = False
    sig = 1.4826 * np.median(np.abs(D[mask] - np.median(D[mask])))
    Db = D[sl]; Ib = img[sl] - np.median(img[mask])
    snr = Db.sum() / (3 * sig) if sig > 0 else 0
    if snr < 3:
        return dict(snr=snr)
    cxd, cyd = (Db * xx).sum() / Db.sum(), (Db * yy).sum() / Db.sum()
    cxi, cyi = (Ib * xx).sum() / Ib.sum(), (Ib * yy).sum() / Ib.sum()
    sd = w.pixel_to_world(cxd, cyd); si = w.pixel_to_world(cxi, cyi)
    od = tgt.spherical_offsets_to(sd); oi = tgt.spherical_offsets_to(si)
    return dict(snr=snr, dra=od[0].arcsec, ddec=od[1].arcsec, lra=oi[0].arcsec, ldec=oi[1].arcsec)


real, null = [], []
for f in sorted(glob.glob(d + "/*.fits")):
    with fits.open(f) as h:
        tab = h[1].data
        t = tab["TIME"]; fl = tab["FLUX"]; q = tab["QUALITY"]
        w = WCS(h[2].header)
    ok = np.isfinite(t) & (q == 0) & np.all(np.isfinite(fl.reshape(len(t), -1)), axis=1)
    t, fl = t[ok], fl[ok]
    if len(t) < 100:
        continue
    r = sector_offset(t, fl, w, t0)
    if r:
        real.append(r)
    for s in (0.3, 0.6):
        r = sector_offset(t, fl, w, t0 + s * P)
        if r:
            null.append(r)


def summary(rows, label):
    good = [r for r in rows if "dra" in r]
    snrs = np.array([r["snr"] for r in rows])
    print(f"{label}: sectors with a transit window {len(rows)}, detected (box S/N>3) {len(good)}, "
          f"median box S/N {np.median(snrs) if len(snrs) else float('nan'):.1f}")
    if len(good) < 3:
        return None
    a = np.array([[r["dra"], r["ddec"]] for r in good])
    m = np.median(a, axis=0)
    e = 1.25 * 1.4826 * np.median(np.abs(a - m), axis=0) / np.sqrt(len(a))
    L = np.median(np.array([[r["lra"], r["ldec"]] for r in good]), axis=0)
    print(f"   light centroid offset from target (crowding/WCS bias): {L[0]:+.1f}, {L[1]:+.1f}")
    print(f"   dimming offset from target (dRA, dDec arcsec): {m[0]:+.1f} +- {e[0]:.1f}, {m[1]:+.1f} +- {e[1]:.1f}"
          f"  -> {np.hypot(m[0], m[1]):.1f}\" ({np.hypot(m[0] / e[0], m[1] / e[1]) / np.sqrt(2):.1f} sigma rms per axis)")
    return m, e


res = summary(real, "REAL")
summary(null, "NULL")
if res:
    m, e = res
    for s in sys.argv[7:]:
        sra, sde = map(float, s.split(","))
        o = tgt.spherical_offsets_to(SkyCoord(sra * u.deg, sde * u.deg))
        dx, dy = o[0].arcsec, o[1].arcsec
        print(f"star at {s}: offset {dx:+.1f} {dy:+.1f}; distance from dimming position "
              f"{np.hypot((m[0] - dx) / e[0], (m[1] - dy) / e[1]) / np.sqrt(2):.1f} sigma rms per axis")
