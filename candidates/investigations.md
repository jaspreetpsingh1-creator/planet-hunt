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

## Stacked difference imaging (`scripts/diffstack.py`)

For shallow signals (< 1000 ppm) single-sector difference images are too noisy. `diffstack.py` puts every
sector's in-minus-out-of-transit image on a common sky grid (6" bins, 12" kernel) so the field rotation
between sectors pins down where the dimming is. Checked on TIC 229738794: peak at +36", -36", on the
known source TIC 229738803. Uncertainty is estimated from random halves of the sectors.

## TIC 350861890: candidate, not found in any catalog (2026-12-03)

- Tmag 11.6, Teff 5280 K, 0.82 Rsun, 0.91 Msun, 199 pc, near the south ecliptic pole (31 SPOC sectors,
  42 TESSCut sectors).
- **Signal:** P = 16.56986 d, T0 = BTJD 1336.315, depth 632 ppm, duration 4.05 h, S/N 17.0,
  37 transits in 4 of 4 observing blocks. Rp ~ 2.2 Earth radii.
- Box-shaped; odd and even depths agree; no secondary at phase 0.5. The expected duration of a central
  transit for this star at this period is 3.9 h, matching the 4.05 h observed.
- **Location:** SPOC centroid shift 0.9 sigma (0.03 px). Stacked difference imaging peaks on the target;
  the centroid is (+3.5", -6.2") with about 4" scatter between random halves of the sectors. The two
  Gaia neighbours that could make the dip (G = 15.7 at 19" needing a 1.9% eclipse; G = 17.9 at 17" needing
  15%) are ~24" from the measured position and excluded. A source within a few arcsec (unresolved
  companion) cannot be excluded with TESS alone.
- **Prior work:** nothing on ExoFOP (no TOI/CTOI, no follow-up); not in TOI, CTOI, confirmed planets,
  TESS EBs, VSX, Gaia DR3 variability or EB catalogs, DIAmante (Montalto+ 2020) or Olmschenk+ 2021.
  SIMBAD was unreachable.
- **Status:** strongest candidate so far. Next steps would be a CTOI submission on ExoFOP after a careful
  look, then high-resolution imaging and radial velocities by others.

## TIC 229688275: weaker candidate (2026-12-03)

- Tmag 12.4, 0.67 Rsun. P = 17.3135 d, 825 ppm, 4.05 h, S/N 12.9, 38 transits; significant in 5 of 7
  blocks. Odd = even, no secondary. SPOC centroid shift 3.7 sigma (0.13 px).
- Too faint for stacked difference imaging to see the dip, so its location is unconfirmed.
- Not on ExoFOP or in any catalog checked.

## TIC 237208720: likely blend (2026-12-03)

- P = 17.608 d, 697 ppm, 2.3 Earth radii if on target; looked clean in the SPOC fold.
- SPOC centroid shift 14 sigma (0.45 px). Stacked difference imaging peaks ~22" SW of the target in the
  full stack and in 4 of 6 half-samples, near TIC 1884532854 (G = 17.6, 27" away), which would need an
  ~11% eclipse. TESSCut photometry at the target shows no dip (-67 +- 57 ppm); at TIC 1884532854 it
  shows 880 +- 114 ppm.
- **Verdict:** likely a blend from TIC 1884532854.

## TIC 229477721 and TIC 229411303 (2026-12-03)

- 229477721: brightening followed by a dip with a 0.1 px centroid swing: a moving object (asteroid).
  Vetting now flags single dips with a brightening larger than the dip within 1 day.
- 229411303: 9 h lopsided V-shaped dip starting as the background rises. Doubtful, rejected by hand.

## TIC 30194759: candidate, not found in any catalog (2026-12-03)

- Tmag 12.2, Teff 4070 K, 0.70 Rsun, 0.64 Msun, 124 pc (Gaia parallax 8.0 mas), about 3 deg from the LMC
  centre, so the field is crowded (TIC contamination ratio 0.23; PDCSAP corrects for it).
- **Signal:** P = 13.94709 d, T0 = BTJD 1360.184, depth 1640 ppm, duration 2.55 h, S/N 16.9,
  26 transits, significant in 6 of 7 observing blocks. Rp ~ 3.1 Earth radii.
- Odd and even depths agree; no secondary. The duration is shorter than a central transit (3.5 h),
  consistent with impact parameter ~0.7. The fold is slightly V-shaped at this S/N.
- **Location:** SPOC centroid shift 5.6 sigma but only 0.15 px. Stacked difference imaging (45 sectors):
  dimming centroid (+0.7", -1.0") from the target; five of six random half-samples within 1".
  Every other Gaia star within 10" would need an eclipse deeper than 50% (closest: G = 18.8 at 2.9", 51%).
- **Catalogs:** VSX has an RR Lyrae (RRab, P = 0.589 d) 16" away; it cannot produce 13.9 d box dips.
  Nothing on ExoFOP; no TOI, CTOI, known planet or TESS EB nearby.
- **Status:** second good candidate.

## TIC 309616710: candidate, not found in any catalog (2026-12-04)

- Tmag 11.6, Teff 5330 K, 0.86 Rsun, 0.92 Msun, 218 pc; contamination ratio 0.007 (isolated).
- **Signal:** P = 21.68741 d, T0 = BTJD 1374.871, depth 660 ppm, duration 4.05 h, S/N 16.3,
  31 transits, significant in 4 of 4 observing blocks. Rp ~ 2.4 Earth radii.
- Box-shaped; odd and even depths agree; no secondary; per-transit depths consistent.
  A central transit for this star at this period would last 4.5 h; 4.05 h observed.
- **Location:** SPOC centroid shift 1.8 sigma (0.06 px). Stacked difference imaging (42 sectors):
  dimming centroid (-0.2", +1.0"); all six random half-samples within 2.5". The only Gaia star
  within 35" (G = 19.3 at 7") would need a 48% eclipse.
- **Prior work:** nothing on ExoFOP; not in TOI, CTOI, confirmed planets, TESS EBs, VSX, Gaia DR3
  variability or EB catalogs, DIAmante or Olmschenk+ 2021.
- **Status:** one of the strongest candidates so far.

## Correction: locating shallow signals (2026-12-04)

The stacked-map numbers quoted above for TIC 350861890, 30194759 and 237208720 ("within ~1-4 arcsec",
"peaks ~22 arcsec SW") were not reliable. A null test (same analysis with the ephemeris shifted to times
with no transit) gave centroids just as close to the target and map peaks larger than the real ones: the
positive-pixel centroid is pulled toward the star by noise, and short windows hit scattered-light events.

Replaced by `scripts/diffcen.py`: per-sector difference-image centroid in a 3x3 pixel box around the
target (as in the TESS pipeline's data validation), median over sectors with error from the sector scatter,
plus a null ephemeris. The real signals are clearly present in the box (median per-sector S/N 4.7-6.6,
null ~1). Offsets measured (null offsets are themselves 1-3", so ~2-3" is the floor):

| TIC | dimming offset from target | null offset | note |
|---|---|---|---|
| 350861890 | (-3.6 +- 1.3, -3.8 +- 2.4)" = 5.2" | 2.2" | neighbours at 17-19" excluded at >8 sigma |
| 30194759 | (+2.0 +- 1.6, -2.8 +- 1.2)" = 3.4" | 2.3" | G = 18.8 star at 2.9" only 3 sigma away |
| 309616710 | (+3.2 +- 1.6, +1.2 +- 1.3)" = 3.4" | 3.1" | G = 19.3 star at 7" 3.3 sigma away (needs 48% eclipse) |
| 140969122 | (-2.1 +- 2.0, +1.7 +- 1.4)" = 2.7" | 1.2" | faint stars at 5-7" not excluded |
| 237208720 | (-0.8 +- 2.1, -4.4 +- 2.4)" = 4.5" | 2.8" | the faint star at 27" is 7 sigma away by this test |

The box method cannot see a source well outside the box (for TIC 229738794 it reports "on target"
although the 140-sigma eclipses are on a star 52" away), so the two EB blends found earlier stand: they
rest on direct photometry of the neighbours, not on the stacked maps.

**TIC 237208720 is downgraded from "likely blend" to "possible blend (unresolved)".** Its SPOC centroid
shift (14 sigma, implying ~9") still argues for a nearby source.

## TIC 140969122: weak candidate (2026-12-04)

- Tmag 11.5, Teff 5280 K, 0.90 Rsun, 211 pc, near the LMC (crowded). P = 20.4204 d, T0 = BTJD 1341.986,
  500 ppm, 2.55 h, S/N 10.7, 36 transits, 4 of 4 blocks; odd = even; no secondary. Rp ~ 2.2 Earth radii.
- Duration short for a central transit (4.6 h): grazing, or an eclipsing binary among the several faint
  Gaia stars 5-7" away (they would need 16-35% eclipses), which TESS cannot separate.
- Nothing on ExoFOP; not in TOI, CTOI, TESS EB, VSX, Gaia variability/EB, DIAmante or Olmschenk+ 2021.

## TIC 140801627 (2026-12-04)

- Single 1.2% dip 0.7 d after the sector start while scattered light fades, with a bump in the background
  at the same moment; sharp ingress and slow egress. A known EB (P = 4.67 d) is 58" away. Rejected.

## TIC 350143656: candidate, not found in any catalog (2026-12-04)

- Tmag 12.2, Teff 5130 K, 0.79 Rsun, 0.86 Msun, 230 pc.
- **Signal:** P = 16.85151 d, T0 = BTJD 1335.791, depth 930 ppm, duration 2.55 h, S/N 13.1, 32 transits,
  significant in both observing blocks with data. Rp ~ 2.6 Earth radii. Central-transit duration would be
  3.9 h, so impact parameter ~0.75.
- SPOC odd/even depths 856 +- 100 and 1000 +- 100 ppm (agree). Crude TESSCut 1-px photometry gives
  707 vs 1152 ppm, which would be ~4 sigma: noted as a caution (EB at 2P not fully excluded).
- **Location:** SPOC centroid shift 1.0 sigma. Per-sector difference images: (-2.5 +- 1.8, +1.7 +- 1.1)".
  The only neighbour bright enough within 18" (G = 16.8 at 10", needs a 4.3% eclipse) is ~4 sigma away.
- Nothing on ExoFOP; not in TOI, CTOI, TESS EB, VSX, Gaia variability/EB, DIAmante or Olmschenk+ 2021.

## TIC 388128294 (2026-12-04)

- Single 13 h, 4100 ppm dip exactly as the background rises sharply: scattered light. Vetting now flags
  single dips where the background changes by more than 25% of its median during the dip.

## TIC 374860586 (2026-12-04)

- 480 ppm dips every 2.93211 d (S/N 35, 228 transits), 15 sigma centroid shift. VSX lists KELT KS20C010842,
  an Algol-type eclipsing binary with P = 2.932 d, 78" away: its eclipses leak into this star's aperture.
  The cross-check now also flags a same-period VSX star within 2' as "blend of a known nearby signal".

## TIC 219892238: likely uncatalogued eclipsing binary (2026-12-04)

- Tmag 11.9, 0.92 Rsun, Gaia DR3 1633848753887304704 (RUWE 1.14, parallax 3.43 mas), northern CVZ.
- 4.9% deep, 6 h eclipses every 34.4959 d (T0 = BTJD 1684.786; 29 eclipses), S/N ~1000. Odd = even
  (45,114 vs 44,867 +- 66 ppm); no secondary at phase 0.5 (< 100 ppm). Long ingress/egress.
- Difference images: on the target (0.9" +- 0.7").
- Rp/R* ~ 0.22, i.e. ~2 Jupiter radii: too large for a planet on a 34-day orbit; most likely a low-mass
  star (an "EBLM"-type binary, whose faint secondary eclipse would be hidden in TESS). A brown dwarf or
  inflated giant planet is unlikely but only radial velocities can tell.
- Not a TOI/CTOI, nothing on ExoFOP; not in VSX, the TESS EB catalog (2-min targets only), or Gaia DR3
  eclipsing binaries/variability. Probably uncatalogued because it was only observed in FFIs.

## TIC 142145170: candidate, not found in any catalog (2026-12-04)

- Tmag 11.8, 0.93 Rsun. P = 17.1013 d, 640 ppm, 4.05 h, S/N 16.0, 38 transits, significant in 7 of 8
  observing blocks; odd/even 672 / 602 +- 55 ppm; no secondary; SPOC centroid shift 2.2 sigma.
- Difference images: (-0.9 +- 1.5, -0.4 +- 2.5)" from target. Rp ~ 2.6 Earth radii.
- Nothing on ExoFOP; not in TOI, CTOI, TESS EB, VSX, Gaia variability/EB, DIAmante or Olmschenk+ 2021.

## TIC 235685318 and TIC 373596086: weak candidates (2026-12-04)

- 235685318: P = 13.0198 d, 380 ppm, 1.5 h (a central transit would last ~4 h on this 1.15 Rsun star),
  S/N 12.1; dip on target (1.0" +- 2"). Short duration and scattered per-transit depths: weak.
- 373596086: P = 29.1641 d, 510 ppm, S/N 10.4, in the LMC bar (56 Gaia stars could mimic it, nearest 5");
  dip 5.7" +- 3" from target. Weak.

## TIC 233060199: blend from an uncatalogued eclipsing binary, TIC 233060202 (2026-12-04)

- 1.1% V-shaped dips every 18.5608 d on TIC 233060199 (Tmag 11.3), but per-sector depths range from
  0.5% to 2.4% and the centroid shift is 126 sigma: classic contamination.
- Per-sector difference images put the dimming at (-34.7, -25.7)" in all 36 sectors (scatter ~2"):
  **TIC 233060202** (Tmag 11.9, 1.05 Rsun, Gaia DR3 1436554380262396544), 43" away.
- Aperture photometry on TIC 233060202: 9.6% eclipses (1400 sigma), odd 9.9% / even 9.5% (differ by
  ~30 sigma), so the true period is probably 37.1216 d with two nearly equal eclipses.
- VSX and Gaia DR3 list TIC 233060202 only as a rotational variable (ROT); it is not in the TESS EB or
  Gaia DR3 EB catalogs, and nothing is on ExoFOP. **Uncatalogued eclipsing binary.**
- `apphot.py` fix: the outlier clip now removes only upward outliers (it had been cutting deep eclipses).
  Re-measured TIC 229738803: 1.22% (was 1.20%), unchanged conclusion.

## TIC 199632879: weak candidate (2026-12-04)

- Tmag 12.7, Teff 4630 K, 0.78 Rsun; a catalogued spotted rotator (Gaia DR3 ROT). P = 25.8025 d,
  1460 ppm, 2.55 h, S/N 12.2, 24 transits in 3 of 4 blocks; odd/even 1415 / 1499 +- 173 ppm.
  Rp ~ 3.2 Earth radii. Difference images: 4.3" +- 1.5" from target (null 2.7"): consistent.
- Nothing on ExoFOP; not in TOI, CTOI, TESS EB, Gaia EB, DIAmante or Olmschenk+ 2021.

## TIC 229760291: single-transit candidate (2026-12-04)

- Tmag 12.2, 0.87 Rsun. One 4 h, 6700 ppm dip at BTJD 1918.14 (S/N 11), quiet and slowly declining
  background, no dump nearby, small centroid shift (4.3 sigma, 0.12 px). ~7.7 Earth radii if on target.
  V-shaped, so a grazing eclipsing binary is possible. Nothing on ExoFOP or in the catalogs checked.

## TIC 233238923: blend from an uncatalogued eclipsing binary, TIC 233238925 (2026-12-04)

- 1100 ppm V-shaped dips every 11.6556 d (S/N 52, 82 transits) on TIC 233238923 (Tmag 10.8, 1.22 Rsun);
  2.55 h, much shorter than a central transit (~4.5 h). Centroid shift 10 sigma.
- `diffcen.py`: dimming 11" N of the target (3.9 sigma; null 1.1"). Per-sector difference images
  (`diffimg.py`): (-10.8, +25.8)". That is **TIC 233238925** (Tmag 16.3, G = 17.1) at (-10.1, +29.8)".
- Photometry on TIC 233238925: 0.60% (62 sigma) in a pixel shared with the bright target, ~25% undiluted;
  odd 0.48% / even 0.77%, so an EB with P ~ 23.3112 d and unequal eclipses.
- Not in VSX, Gaia DR3 EB/variability, TESS EB, TOI/CTOI: **another uncatalogued eclipsing binary**.

## TIC 38760164: single-transit candidate (2026-12-04)

- Tmag 12.6, 0.81 Rsun, a spotted rotator. Flat-bottomed 1.5% dip, ~5 h, at BTJD 1510.43 (S/N 16.4);
  no centroid shift; quiet background. ~10 Earth radii: giant-planet-sized, or an eclipsing binary.
- Another 1.1% dip at BTJD 1659.99 lasts only ~2.5 h with few points, so it is probably not the same body.
- Nothing on ExoFOP.

## TIC 459982800 and TIC 140969780 (2026-12-04)

- 459982800 (P = 8.003 d, 750 ppm in SPOC): not seen in the TESSCut pixel boxes; TESSCut photometry gives
  354 +- 53 ppm with very unequal odd/even. Rejected as unconfirmed.
- 140969780 (P = 23.321 d, 935 ppm, S/N 11.5, 2 blocks): dip on target, crowded LMC-edge field. Weak.

## Secondary-eclipse scan (2026-12-04)

Vetting now scans phases 0.15-0.85 for a secondary eclipse (eccentric binaries put it away from phase
0.5) and flags any dip > 7 sigma and > 5% of the primary depth. On the candidates so far the largest
off-phase dip is 5.3 sigma; the three binaries below come out at 30-50 sigma.

## TIC 233007823: eccentric eclipsing binary on the target (2026-12-04)

- 3600 ppm, 1.5 h V-shaped eclipses every 17.4682 d (S/N 63), plus a 50-sigma secondary at phase 0.395,
  83% as deep. Per-sector difference images put the dimming within ~3" of the target; no Gaia star within
  14". An eccentric (grazing) eclipsing binary on TIC 233007823 or an unresolved companion. Not on ExoFOP,
  not in VSX, the TESS EB catalog or Gaia DR3 EBs: **uncatalogued EB** (on the searched star itself).

## TIC 55478372: blend from an uncatalogued eclipsing binary, TIC 55478376 (2026-12-04)

- 3100 ppm dips every 19.8294 d with a secondary eclipse ~6 h after phase 0.5; centroid shift 27 sigma.
- Per-sector difference images: dimming at (-33, -11)" in 35 sectors: **TIC 55478376** (Tmag 13.0,
  0.82 Rsun, Gaia DR3 4663393065282296960), 35" away. Photometry there: 1.7% eclipses (188 sigma).
- VSX/Gaia list TIC 55478376 only as a rotational variable (P = 9.598 d): **uncatalogued EB**.

## TIC 233236594, 350520028 (single-transit candidates) and 357517171 (2026-12-04)

- 233236594: Tmag 11.3, 1.12 Rsun. Flat-bottomed 9 h, 4700 ppm dip at BTJD 3621.00 (S/N 11.2), quiet
  background, no centroid shift. ~8.4 Earth radii (Saturn-size) if on target; could be an EB.
- 350520028: Tmag 11.6, 1.05 Rsun. 9 h, 3100 ppm dip at BTJD 1400.16 (S/N 9.6). Weak.
- 357517171: dip no deeper than the star's variability. Rejected.
- None of the three is on ExoFOP or in the catalogs checked.

## TIC 55525184, 229760394 and 260604550 (2026-12-04)

- 55525184: Tmag 12.6, 0.90 Rsun, in the southern continuous viewing zone. P = 11.5729 d, 683 ppm,
  ~2.6 Earth radii if on target, 46 transits across 2 years, both halves of the data agree (703 vs 665 ppm),
  odd/even consistent, no secondary. Field is crowded but every neighbour within 90" is at least 3.5 mag
  fainter. diffcen over 43 sectors (21 detect it): dimming 4.0" from the target (1.3 sigma, within the
  2-3" floor), null test 1.5"; 10.8 sigma from the G=16.6 star at 28". Not on ExoFOP or in any catalog
  checked. Good candidate.
- 229760394: single 4.7 ppt, 4 h dip at BTJD 1917.09 (sector 22). Frame-by-frame pixels show a bright source
  moving across the cutout, (0,0) -> (7,3) pixels over 0.2 d, passing ~3 px from the target during the dip.
  The dip is the background estimate being pulled up by the passing moving object (an asteroid). Rejected.
- 260604550: flux step at the same time as a centroid jump (pointing). Rejected.

## Centroid-step check, and TIC 407616385 (2026-12-04)

- 407616385: single 1.8 ppt, 9 h "dip" at BTJD 2323.22 is a slow ramp down ending in an abrupt recovery at the
  same moment as a lasting jump in the centroid (pointing). Rejected, the same failure mode as 260604550.
- New automated check (vet.py `centroid_step`): for each cadence within +-1.5 d of a single dip, the median
  raw centroid over the following 0.15 d minus the preceding 0.15 d. The largest step near the dip, in units
  of the robust scatter of the same statistic elsewhere in the window, is `cen_step_sigma`; above 10 the
  signal is flagged "centroid jumps during dip (pointing jump)". A transit on the target barely moves the
  centroid, and a blend's shift reverses at egress, while a pointing jump persists. Calibration on all 335
  single signals: the two known pointing jumps score 18.7 and 11.5; every single-transit candidate scores
  4.7 or less; the highest other passing signal scores 6.1.

## TIC 349522732 and TIC 441741446 (2026-12-04)

- 349522732: Tmag 12.3, 0.99 Rsun, near the southern continuous viewing zone. P = 8.82171 d, 889 ppm,
  ~3.2 Earth radii if on target, 48 transits, all 5 data blocks detect it, odd/even consistent (928 vs
  855 +- 74 ppm), no secondary. diffcen over 45 sectors: dimming 0.3" from the target (0.1 sigma; null
  2.5"), 9.2 sigma from the G=17.8 star at 21". Gaia RUWE 2.8 suggests a companion; if so the depth is
  diluted and the object is larger. Not on ExoFOP or in any catalog checked. Good candidate.
- 441741446: Tmag 12.1, northern continuous viewing zone. 1.2% eclipse every 18.8266 d, V-shaped and only
  ~2.5 h long where a central transit would last ~5 h, so it is grazing and the companion is larger than the
  ~11 Earth radii the depth suggests. No secondary. Dimming 3.2" from the target (within the systematic
  floor), 73 sigma from the brighter G=12.4 star at 54". Gaia RUWE 4.9. Most likely an uncatalogued
  eclipsing binary; not in the TESS EB, Gaia EB or VSX catalogs.

## TIC 38680704 and TIC 233060086 (2026-12-04)

- 38680704: Tmag 10.8, F star (6370 K, 1.44 Rsun). P = 26.1705 d, 324 ppm, 6 h, ~2.8 Earth radii if on target,
  31 transits in all 3 data blocks (S/N 15.7). diffcen over 45 sectors detects the dimming in 30 of 43 sectors
  with a transit (median box S/N 7.9) and puts it 0.5" from the target (0.2 sigma; null 3.2"). The nearest
  neighbour (G = 14.9, 3.7 mag fainter, 53") is excluded at >15 sigma. Gaia RUWE 0.84 (no sign of a companion).
  Odd/even 368 vs 285 ppm, about 2 sigma: worth watching but not significant. Not on ExoFOP or in any catalog
  checked. Good candidate.
- 233060086: single "dip" at BTJD 1980.12 in a noisy stretch with many low outliers, background spikes and a deeper
  dip-like feature 1.6 d later. Rejected (data quality).

## TIC 149600256, 230112049 and 220398364 (2026-12-04)

- 149600256: Tmag 11.9, 1.13 Rsun. P = 11.501 d, 592 ppm, ~3.0 Earth radii if on target, 49 transits, 7 of 9
  blocks, odd/even 640 vs 541 +- 55 ppm. diffcen (42 sectors): dimming 0.8" from the target (0.3 sigma; null
  3.3"), >20 sigma from the G = 15.5-16.7 neighbours at ~48". The only closer sources are G = 20.3 (9.7") and
  20.9 (17"), too faint to make this depth. Gaia RUWE 1.08. Not on ExoFOP or in any catalog. Good candidate.
- 230112049: Tmag 12.1, 1.12 Rsun, northern continuous viewing zone. P = 37.041 d, 740 ppm, 6 h, ~3.3 Earth
  radii, 20 transits, 5 of 6 blocks. diffcen: dimming +7.4" east (2.8 sigma), but the light centroid is
  itself biased +2.4" east, Gaia has no other source within 20", and the only bright neighbour (G = 12.2,
  75") is excluded at 27 sigma. A source below Gaia's limit cannot make a 740 ppm dip on a G = 12.5 star, so
  the dimming is on the target and the offset is systematic. RUWE 1.03. Not on ExoFOP or in any catalog.
  Candidate.
- 220398364: P = 18.356 d, 974 ppm, weak (3 of 5 blocks). Dimming at (+2.7, -6.7)" +- 2.7", between the
  target and a G = 18.9 star 10.5" south (about 1 sigma from it); that star would need an ~18% eclipse,
  which is easy for an eclipsing binary. Possible blend (unresolved).

## TIC 140658639: long-period eclipsing binary (2026-12-04)

- The flagged signal is a single 3.1%, ~13 h eclipse at BTJD 2152.06 (Tmag 11.3, 1.34 Rsun; ~22 Earth radii
  if a transit, too large for a planet). The full light curve (BTJD 1325-3206) has three more eclipses, each
  9-10% deep, at BTJD 1601.19, 2330.69 and 3060.06, spaced 729.50 and 729.37 d. Data coverage rules out
  P = 729.44/n for n >= 3 (each predicts eclipses at times with data and no dip), leaving P = 729.44 d
  (secondary at phase 0.755, eccentric) or 364.72 d (secondary at phase 0.510). The secondary was seen only
  once, so the two cannot be separated from TESS alone. No centroid shift in either eclipse. Not in VSX, the
  Gaia DR3 EB catalog or the TESS EB catalog. Not a planet candidate, but an uncatalogued long-period
  eclipsing binary worth noting.

## TIC 198206942 (2026-12-04)

- Single "dip" at BTJD 1973.47 sits at the start of a sector where the raw flux drifts by 25% under a strong,
  falling background, with similar dips about 2 d later that follow the centroid. Rejected (scattered light).

## TIC 55479421 (2026-12-04)

- P = 16.427 d, 1080 ppm, only 1.5 h long where a central transit of this 1.06 Rsun star would last ~4.5 h.
  Crowded field (G = 16.3-18.6 stars at 6-16"). diffcen detects the dimming in only 9 of 28 sectors and the null
  ephemeris shows the same ~5" offset (crowding bias), so the location is not constrained well enough: the G = 17.4
  star at 12.6" is excluded at only 3 sigma and would need an ~8% eclipse. Not the nearby EB TIC 55478376
  (different period). Possible blend (unresolved).

## TIC 142148431: blend from a known eclipsing binary with a wrong catalog period (2026-12-04)

- 1064 ppm every 19.195 d (S/N 25.9) with a 22 sigma centroid shift. diffcen: dimming 12.5" southeast of the target
  (3.5 sigma; null 1.9"), pointing at Gaia DR3 5261998325366025984 (G = 15.7, 42" away, just outside the
  diffcen box). Aperture photometry at that star: 2.0% eclipses at P = 19.195 d (224 sigma), odd/even equal, no
  secondary at phase 0.5. At the target: only 369 ppm. VSX lists that star as an eclipsing binary ("E") with
  P = 0.99288 d, but there is no signal at that period, so the VSX period appears to be wrong; TESS gives 19.195 d
  (or a multiple). Not a planet candidate.

## TIC 29778632, 229451673 and 233161762 (2026-12-05)

- 29778632: Tmag 11.7, 1.37 Rsun, near the southern continuous viewing zone. P = 25.6297 d, 833 ppm, 6 h, ~4.3 Earth
  radii if on target, 32 transits in all 5 blocks (S/N 25.0), odd/even 825 vs 842 +- 46 ppm, no secondary. diffcen
  (44 sectors; 30 of 42 with a transit detect it): dimming 0.7" from the target (0.3 sigma; null 1.4"). The only
  Gaia star brighter than G = 18.5 within 70" is 5 mag fainter at 61" and is excluded at 37 sigma. RUWE 0.82. Not on
  ExoFOP or in any catalog. Strong candidate.
- 229451673: Tmag 11.6, F star (6680 K, 1.41 Rsun). P = 29.3573 d, 1632 ppm, ~6.2 Earth radii, 18 transits in all 5
  blocks. Dimming 0.9" from the target (0.5 sigma), neighbours excluded at 15-25 sigma, RUWE 1.03. But the transit
  lasts only ~2.5 h where a central one would last ~6 h, so it is grazing and the object may be larger than the depth
  suggests; an eclipsing binary is possible. Odd/even 1753 vs 1529 +- 108 ppm (1.5 sigma). Candidate with caveat.
- 233161762: 2% V-shaped eclipse lasting ~2 h every 25.6575 d (S/N 244), on the target (0.8"), Gaia RUWE 8.9.
  Likely an uncatalogued eclipsing binary (grazing); no secondary at phase 0.5.

## TIC 233197893 (2026-12-05)

- 5% V-shaped eclipse lasting ~2 h every 5.8013 d (S/N 347, 70 eclipses, odd/even equal, no secondary at phase 0.5)
  on a Tmag 12.8, 1.10 Rsun K star. The implied ~23 Earth radii (~2 Jupiter radii) and V shape mean an eclipsing
  binary. Centroid shift is negligible relative to the depth, so it is on the target. VSX lists the star only as a
  rotational variable ("ROT"); not in the Gaia DR3 or TESS EB catalogs. Likely uncatalogued EB.

## TIC 350584067 (2026-12-05)

- Tmag 11.4, F star (6200 K, 1.55 Rsun). P = 11.2227 d, 493 ppm, 2.6 h, ~3.8 Earth radii if on target, 54 transits in
  all 5 blocks (S/N 14.3), odd/even 499 vs 488 +- 48 ppm, no secondary. The duration is a bit short for a central
  transit of this star (~5 h), so the impact parameter is probably high. diffcen (42 sectors; 24 of 41 with a transit
  detect it): dimming 0.4" from the target (0.1 sigma; null 2.0"); all neighbours (G = 16.9-18.3 at 39-50") excluded
  at >14 sigma. RUWE 0.88. Not on ExoFOP or in any catalog. Candidate.

## TIC 350518980, 353872746 and 349406467 (2026-12-05)

- 350518980: identified automatically as light from the known TESS EB TIC 350518984 (same 23.92 d period, 68").
- 353872746: Tmag 11.1, F star (6240 K, 1.70 Rsun), northern sky. P = 12.1768 d, 620 ppm, 2.6 h, ~4.6 Earth radii,
  73 transits in all 4 blocks (S/N 25.2), odd/even 630 vs 612 +- 36 ppm, no secondary. diffcen (42 sectors; 28 of 42
  detect it): dimming 6.6" west at only 1.8 sigma; Gaia has no other source within 20", and the nearest neighbour
  (G = 17.3 at 31", itself RUWE 7.1) is excluded at 6.9 sigma, so the dimming is on the target. Target RUWE 2.45:
  a companion is possible and would dilute the depth. Not on ExoFOP or in any catalog. Candidate.
- 349406467: Tmag 12.3, 1.25 Rsun. P = 30.7934 d, 2323 ppm, ~6.6 Earth radii, 13 transits in all 3 blocks. Dimming
  0.7" from the target (0.6 sigma), G = 15.7 star at 16" excluded at 16.5 sigma; RUWE 1.27. Only ~1.5 h long where a
  central transit would last ~6.5 h: strongly grazing, so the object may be larger than the depth implies (possibly an
  eclipsing binary). Candidate with caveat.

## TIC 332503907 (2026-12-05)

- 2% eclipse every 24.9885 d (S/N 76.5, 11 eclipses in all 7 blocks), odd/even 17006 vs 17907 +- 309 ppm, no
  secondary at phase 0.5, on the target (negligible centroid shift), Gaia RUWE 1.01, not on ExoFOP. The depth alone
  implies ~1.6 Jupiter radii on this 1.23 Rsun star, and the eclipse lasts only ~2.5 h where a central transit would
  last ~5.5 h, so it is grazing and the companion is larger than that, too large for a non-inflated warm Jupiter at
  25 d. Most likely a low-mass star (uncatalogued eclipsing binary). An eccentric orbit or a hidden secondary
  elsewhere in phase cannot be ruled out from this alone.

## TIC 375056681 and TIC 271890281 (2026-12-05)

- 375056681: Tmag 12.2, F star (6760 K, 1.38 Rsun). P = 23.8438 d, 2499 ppm, 2.6 h, ~7.5 Earth radii (sub-Saturn to
  Saturn size) if on target, 23 transits in all 3 blocks (S/N 28.7), odd/even 2524 vs 2468 +- 116 ppm, no secondary.
  diffcen (44 sectors; 31 of 40 detect it): dimming 1.3" from the target (1.0 sigma; null 2.9"); the G = 15.7 star at
  29" and the star at 36" are excluded at 20 and 33 sigma. RUWE 1.18. The transit is shorter than a central one
  (~5.5 h), so the impact parameter is high. Not on ExoFOP or in any catalog. Candidate.
- 271890281: P = 12.2779 d, 490 ppm. diffcen puts the dimming 13.3" north-east of the target (3.8 sigma; null 1.9"),
  pointing at a G = 16.85 star 41" away (just outside the diffcen box). Aperture photometry at that star: the dip at
  61 sigma (0.56% in a single pixel, diluted by the brighter target's wings), odd/even equal, possible secondary at
  phase 0.5 (292 +- 86 ppm). At the target: 211 ppm. Blend from an uncatalogued eclipsing binary.

## TIC 229786159 (2026-12-05)

- P = 12.4619 d, 819 ppm, ~4.4 Earth radii if on target, weak (S/N 11.4, 3 of 4 blocks), odd/even consistent. diffcen
  (43 sectors, only 20 detect it, median box S/N 2.8): dimming 5.8" north of the target (1.9 sigma; Dec error 4.1").
  The G = 18.1 star 22" north and the G = 18.4 star 28" north are excluded at only 3.4 and 4.0 sigma; either would
  need an ~10% eclipse. Target RUWE 1.9. Not on ExoFOP. Possible blend (unresolved).

## TIC 229761179 and TIC 141682338 (2026-12-05)

- 229761179: single "dip" at BTJD 1980.11, in the same noisy stretch (same sky region and time) as TIC 233060086,
  rejected earlier: scattered low points, background spikes and a deeper dip-like feature 1.6 d later. Shared
  systematic in that sector. Rejected.
- 141682338: P = 36.535 d, 1245 ppm, but the per-transit depths split into two groups: about half the 12 transits are
  ~0 ppm and the rest 2000-3600 ppm. A transit repeats with the same depth, so this is several unrelated dips that
  line up at this period. Rejected.

## Final sweep: passing signals without a hand check (2026-12-05)

When the search finished, 12 passing signals had no hand-check entry (they passed before the hand-check file
existed). Three were already tied to known neighbours by the catalog cross-check (278825347: CTOI 278825345.01;
350518980: TESS EB TIC 350518984; 272086857: TESS EB TIC 272086869). The rest:

- **141423461: long-period candidate.** Three flat-bottomed transits of equal depth (1.25-1.31%, 8-9 h) at BTJD
  1428.26, 2107.62 and 2277.45. The gaps (679.36 and 169.83 d, ratio 4.00) give P = 169.84 d / n, and every n >= 2
  predicts transits at times with data and no dip, so P = 169.84 d. diffcen (3 sectors with a detection, box S/N
  12): dimming 0.8" from the target; the G = 16.5 star at 17.7" is excluded at 36 sigma, and the G = 18.5 star at 3.9"
  (excluded at 6.4 sigma) is too faint to make a 1.3% dip in any case. No secondary at phase 0.5 (154 +- 106 ppm).
  Gaia RUWE 0.88, not on ExoFOP, not in VSX or the EB catalogs. With the TIC radius (1.62 Rsun) the companion is
  ~19 Earth radii (1.7 Jupiter radii): large for a giant planet on a 170 d orbit, so a low-mass star is just as
  plausible. The expected central duration is ~15 h vs 8-9 h observed (impact parameter ~0.8). Radial velocities would
  decide. Interesting either way: a long-period transiting companion not in any catalog.
- 258829000: P = 37.0256 d, 1680 ppm, only ~2.5 h long where a central transit would last ~8 h (grazing). Dimming 4.2"
  from the target (1.7 sigma), but the G = 18.4 star 6.4" away is only 2.6 sigma from that position and would need an
  ~44% eclipse. Possible blend (unresolved).
- 258826987: 3.5% V-shaped eclipse every 14.117 d (S/N 213), ~25 Earth radii. Likely uncatalogued eclipsing binary.
- 141680417: weak single-transit candidate. Box-shaped 4.6 ppt, ~3 h dip at BTJD 1539.20 in a quiet stretch, no
  centroid shift, away from momentum dumps (S/N 9.7). Not on ExoFOP.
- 149388641 (scattered light), 230116875 (the star is a catalogued pulsator; weak V-shaped dip as the background
  rises) and 243278327 (bright star with several similar dips): rejected.

## Publication check and closer look at the candidates (2026-12-05)

### Has any candidate been published? No.

Every one of the 27 candidates (22 periodic, 5 single-transit) was checked (`scripts/litcheck.py`,
results in `candidates/literature_check.csv`):

- NASA Exoplanet Archive: confirmed planets and TOIs by TIC, plus anything within 30". **None.**
- ExoFOP-TESS: TOIs, community TOIs (CTOIs), observing notes. **None.**
- VizieR, within 10": DIAmante (Montalto+ 2020), human-vetted candidates (Olmschenk+ 2021), the TOI catalogue
  (Guerrero+ 2021), QLP faint-star TOIs (Kunimoto+ 2022), a TCE table, DTARPS, TESS Triple-9, Sector 6 TCE vetting,
  TRICERATOPS, the TESS EB catalogue (Prsa+ 2022), Gaia DR3 EBs, VSX. Only two hits, both in VSX: 199632879 and
  38760164 are listed as rotational variables (Gaia DR3 automated classification, 0.02 mag): spotted stars, not a
  transit or planet publication.
- Salinas et al. 2025, MNRAS 538, 2031 ("Exoplanet transit candidate identification in TESS full-frame images via
  a transformer-based algorithm", sectors 1-26, 204 candidates; candidate tables from the arXiv source,
  2502.07542): **none of our 27, none of our 42,661 targets, nearest candidate 56' from any of ours.**
- Hawthorn et al. 2024, MNRAS 528, 1841 ("TESS duotransit candidates from the Southern Ecliptic Hemisphere",
  arXiv 2310.17268, ~100 TICs in the paper): **no overlap** (their stars have few sectors; ours are near the poles).
- Web search of each TIC number: no page mentions any of them.
- SIMBAD could not be reached from the cloud machine (not checked).

So nothing is marked "already published". Caveat: a star can still appear in a paper's table under a Gaia or 2MASS
name, or in a catalogue not on this list.

### Transit fits (`scripts/closer_look.py`, results in `candidates/closer_look.csv`, plots in `candidates/closer_look/`)

Limb-darkened transit model (circular orbit), fitted to the light curve re-detrended with the transits masked,
smeared over each sector's own cadence (30 min in sectors 1-26, 10 min later). Stellar density from the fit vs
the TIC density, as a chi2 penalty for forcing the TIC density (Δχ², > ~9 is a real mismatch); odd/even depths with
the shape fixed; a secondary eclipse at phase 0.5 and at any phase.

Strongest (flat-bottomed, density consistent with the TIC star, odd/even < 2 sigma, no secondary, S/N >= 15):

| TIC | P (d) | Rp (Re) | b | S/N | density fit / TIC (g/cc) | Δχ² |
|---|---|---|---|---|---|---|
| 38680704 | 26.1703 | 3.1 | 0.50 | 18 | 0.59 / 0.60 | 0.9 |
| 149600256 | 11.5007 | 2.9 | 0.12 | 16 | 0.99 / 1.05 | 1.0 |
| 230112049 | 37.0416 | 3.6 | 0.13 | 17 | 1.23 / 1.10 | 0.5 |
| 350584067 | 11.2228 | 4.1 | 0.83 | 15 | 0.54 / 0.45 | 0.9 |
| 309616710 | 21.6876 | 2.7 | 0.84 | 18 | 0.32 / 2.06 | 0.7 |
| 350861890 | 16.5699 | 2.7 | 0.85 | 19 | 0.32 / 2.35 | 1.7 |
| 30194759 | 13.9472 | 3.2 | 0.74 | 19 | 1.39 / 2.69 | 0.3 |
| 29778632 | 25.6296 | 5.2 | 0.89 | 30 | 0.06 / 0.56 | 6.1 |

(For high-b fits the density is poorly constrained, which is why the fitted value can differ while Δχ² stays small.)

Weaker but consistent (S/N 10-14): 55525184, 350143656, 229688275, 140969122, 140969780, 373596086, 235685318.

Flags:
- **349522732: downgraded to possible blend.** Transit far too long for the star (Δχ² = 89; fitted density
  0.45 vs 1.42 g/cc). With Gaia RUWE 2.8 this points to the dip being on a larger unresolved companion star.
- **349406467: downgraded to likely EB.** V-shaped grazing eclipse (b ~1.2), size unconstrained, inconsistent with
  the TIC density (Δχ² = 36).
- 229451673 and 375056681: grazing (b 0.94-0.99, no flat bottom), so the companion could be much larger than the
  depth suggests (fits give 10-12 Re). Kept as candidates, low priority.
- 353872746 (Δχ² = 15), 142145170 (11) and 199632879 (10): transit duration somewhat off for the TIC star
  (an eccentric orbit or a wrong TIC radius can do this). Kept, noted.
