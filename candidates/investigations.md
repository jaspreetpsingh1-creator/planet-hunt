# Signals investigated by hand

Each entry is a signal that passed (or nearly passed) automated vetting and was then checked in detail.
None of these is a planet candidate on the searched star. Dates are UTC.

## TIC 219875126: blend from a new(?) eclipsing binary, TIC 219875130 (2026-12-03)

- **Signal in TIC 219875126** (Tmag 11.1, K dwarf, 0.69 Rsun): 871 ppm box-shaped dip, P = 23.1757 d,
  2.5 h, 37 transits across sectors 15-86, significant on its own in all 5 observing blocks,
  odd/even equal, no secondary. On the light curve alone it looked like a 2.2 Earth-radius planet.
- **ExoFOP:** no TOI, CTOI or follow-up of any kind.
- **Centroid:** detrended in-transit centroid shift of 1.2 millipixel (27 sigma), implying the
  source is about 0.7 px (15") from the target; per-sector offsets point south.
- **Difference imaging** (TESSCut, `scripts/diffimg.py`, 37 sectors): the pixel that dims most is at
  about +5" RA, -53" Dec from the target in essentially every sector, despite the field rotating
  between sectors. That is the position of **TIC 219875130** (Tmag 13.0, Gaia DR3 1650717976675448576).
- **Aperture photometry on TIC 219875130** (`scripts/apphot.py`): eclipses 1.9% deep (121 sigma) at
  P = 23.18 d, with odd and even eclipses of 1.2% and 2.5%. So the true period is about **46.35 d**:
  a detached eclipsing binary with unequal eclipses.
- **Catalogs:** TIC 219875130 is not in VSX, the TESS EB catalog (Prsa et al. 2022), Gaia DR3
  eclipsing binaries (I/358/veb) or Gaia DR3 variability classes, and has no TOI/CTOI.
  It looks like an **uncatalogued long-period eclipsing binary candidate**.
- **Verdict:** not a planet. Possible new EB on TIC 219875130 (could be reported to VSX).

## TIC 348839628: blend from CTOI 348842168.01 (2026-12-03)

- 565 ppm dip every 13.9125 d in TIC 348839628 (Tmag 10.9, M dwarf), seen in all three years.
- CTOI 348842168.01, 94" away, has P = 13.92 d and a ~5% dip on a 1.37 Rsun star; epochs agree
  within the period uncertainty (5.9 h offset after 51 cycles). Our signal is its light leaking in.
- **Verdict:** known signal, not new.

## TIC 219755626 (2026-12-03)

- BLS peak at 1.048 d, but the fold is a smooth 0.21-d wave, not a transit: short-period variability.

## TIC 300449121 (2026-12-03)

- Single 6 h, 1800 ppm dip inside wiggles of similar amplitude, with background rising: not credible.

## TIC 260369825 (2026-12-03)

- Single 4 h, 3100 ppm dip at BTJD 3174.98 that ends 0.2 d before a momentum dump; centroids jump at
  the dump and the flux ramps down into it. Instrumental. The dump check for single dips now looks
  0.3 d either side.

## TIC 229738794: blend from an uncatalogued eclipsing signal on TIC 229738803 (2026-12-03)

- **Signal in TIC 229738794** (Tmag 12.1, K dwarf, 0.69 Rsun): 790 ppm, 1.5 h dip, P = 6.80923 d,
  74 transits, seen in all three observing blocks, odd = even, no secondary. Would be 2.1 Earth radii.
  VSX lists the star itself only as a 31.9 d rotational variable.
- **Centroid:** 10 sigma in-transit shift, 0.32 px.
- **Difference imaging** (43 TESSCut sectors): the dimming pixel sits at +37", -37" from the target in
  nearly every sector, never on the target. That matches **TIC 229738803** (Tmag 14.2, 0.82 Rsun,
  Gaia DR3 2257094825465426688) to 1.4"; TIC 229738806 (Tmag 13.1, 9.5" further) fits worse.
- **Aperture photometry** (`scripts/apphot.py`, now with median statistics and outlier clipping):
  11,960 +- 86 ppm (140 sigma) at TIC 229738803; 395 ppm on the target; odd 11,830 / even 12,120 ppm;
  no secondary (-72 +- 82 ppm).
- Shares its pixel with the 3x brighter TIC 229738806, so the undiluted depth on TIC 229738803 is
  about 5%, i.e. ~20 Earth radii (1.8 Jupiter radii), with a short (grazing?) 1.5 h duration:
  most likely an eclipsing binary (a grazing EB with near-equal eclipses at P = 13.6 d is also possible).
- **Catalogs:** no TOI, CTOI, planet, TESS EB, VSX, Gaia DR3 EB or Gaia variability entry within 10-60".
- **Verdict:** not a planet on TIC 229738794. **Uncatalogued eclipsing signal on TIC 229738803**,
  most likely an EB.
