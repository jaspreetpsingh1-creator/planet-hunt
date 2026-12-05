"""Export real TESS data for the reel's Manim scenes -> reel/data/*.csv. Run from repo root."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from planethunt import lightcurves  # noqa: E402
import closer_look as CL  # noqa: E402
OUT = ROOT / "reel" / "data"; OUT.mkdir(exist_ok=True)

# 1. TIC 38680704 phase fold: binned points + best-fit model
tic = 38680704
fit = pd.read_csv(ROOT / "candidates/closer_look.csv").set_index("tic").loc[tic]
teff = pd.read_csv(ROOT / "data/processed/targets.csv").set_index("tic").loc[tic, "Teff"]
lc = lightcurves.load(tic); t, f = lc["t"].astype(float), lc["f"].astype(float)
ok = np.isfinite(t) & np.isfinite(f); t, f = t[ok], f[ok]
flat, edge = CL.flatten_masked(t, f, fit.t0, fit.P, fit.T14_h / 24)
g = np.isfinite(flat) & ~edge
x = (((t[g] - fit.t0) / fit.P + 0.5) % 1 - 0.5) * fit.P * 24; y = (flat[g] - 1) * 1e6
w = np.abs(x) < 15
bins = np.arange(-15, 15.01, 0.5); idx = np.digitize(x[w], bins)
xb = bins[:-1] + 0.25; yb = np.array([np.mean(y[w][idx == k]) if (idx == k).sum() > 5 else np.nan for k in range(1, len(bins))])
pd.DataFrame(dict(x=xb, y=yb)).dropna().to_csv(OUT / "fold_binned.csv", index=False)
raw = pd.DataFrame(dict(x=x[w], y=y[w])).sample(n=min(1500, w.sum()), random_state=1)
raw.to_csv(OUT / "fold_raw.csv", index=False)
xm = np.linspace(-15, 15, 400); u1, u2 = CL.ld_coeffs(teff)
mod = CL.model([0.0, fit.P, fit.rp_rs, fit.b, np.log(fit.a_rs)], xm / 24, u1, u2, np.full(len(xm), 1 / 144))
pd.DataFrame(dict(x=xm, y=(mod - 1) * 1e6)).to_csv(OUT / "fold_model.csv", index=False)

# 2. TIC 141423461: three single transits
tic = 141423461
lc = lightcurves.load(tic); t, f = lc["t"].astype(float), lc["f"].astype(float)
ok = np.isfinite(t) & np.isfinite(f); t, f = t[ok], f[ok]
flat, _ = CL.flatten_masked(t, f, 1428.26, 169.84, 0.4)
rows = []
for i, e in enumerate([1428.26, 2107.62, 2277.45]):
    m = (np.abs(t - e) < 1.2) & np.isfinite(flat)
    rows.append(pd.DataFrame(dict(event=i, epoch=e, h=(t[m] - e) * 24, y=(flat[m] - 1) * 100)))
pd.concat(rows).to_csv(OUT / "tic141423461.csv", index=False)
print("ok", fit.depth_ppm)
