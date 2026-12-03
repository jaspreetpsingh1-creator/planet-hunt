# planet-hunt

Search public TESS light curves for transiting-planet candidates that the automated pipelines miss: single transits, long periods and faint stars only covered by full-frame images.

## Plan
1. `targets`: choose stars (e.g. TIC stars with FFI light curves but no TOI).
2. `fetch`: download light curves with `lightkurve` (MAST), cached in `data/raw/`.
3. `search`: detrend, then run BLS for periodic signals and a box-matched filter for single transits.
4. `vet`: odd/even, secondary, centroid, shape and contamination checks; cross-match TOI/CTOI and EB catalogs.
5. `inject`: inject-and-recover tests for sensitivity.
6. Write surviving signals to `candidates/` and prepare CTOI submissions.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```
