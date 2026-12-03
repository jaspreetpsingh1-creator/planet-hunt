# planet-hunt

Search public TESS light curves for transiting-planet candidates that the automated pipelines miss: single transits, long periods and faint stars only covered by full-frame images.

## Pipeline
Each step is a module, runnable on its own and resumable:

```bash
python -m planethunt.catalogs     # TOI, CTOI, confirmed planets, TESS EBs -> data/raw/catalogs
python -m planethunt.targets      # stars within 12 deg of an ecliptic pole, 12+ sectors, not already known, dwarfs
python -m planethunt.run --workers 4   # fetch TESS-SPOC FFI light curves + search each star
python -m planethunt.vet          # population systematics + per-signal light-curve vetting -> candidates/candidates.csv
python -m planethunt.crosscheck   # TOI/CTOI/planets/EBs within 2.5', VSX, SIMBAD, Gaia blends
python -m planethunt.plots        # diagnostic plots -> candidates/plots/
python -m planethunt.report       # tracker data files -> data/processed/dashboard/
```

- **Data:** TESS-SPOC full-frame light curves (MAST HLSP, archive.stsci.edu), read in memory; a compact
  10-min-binned copy per star is kept in `data/processed/lc/`.
- **Search:** 1.5-day running-median detrend; single-transit box search (1-13 h) with local noise and
  a median-depth check, skipping 0.4 d around data gaps; BLS per observing block (1-40 d), best peaks
  refined on all data, counting how many blocks see the period.
- **Vetting flags:** dips shared by many stars at the same time, periods shared by many stars, centroid
  shift, background jump, scattered light, momentum dumps, data edges, odd/even depths, secondary eclipse,
  one transit dominating, duration too long for the star, radius too big, many dips on one star.
- **Sanity check:** recovers TOI-700 c (P = 16.051 d).

Still to do: inject-and-recover sensitivity tests, then CTOI write-ups for anything that survives.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

`lightkurve` is not needed; light curves are read with astropy.
```bash
# (nothing else to install)
```
