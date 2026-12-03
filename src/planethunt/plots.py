"""Diagnostic plots for candidates: candidates/plots/<tic>_<kind>_<n>.png

single: raw + detrended flux, centroids and background, +-3 d around the dip
periodic: phase-folded detrended flux, odd vs even, secondary phase, per-transit depths
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import lightcurves, search  # noqa: E402
from .vet import CANDS  # noqa: E402

OUT = Path("candidates/plots")


def _bin(x, y, w):
    if len(x) == 0:
        return x, y
    e = np.arange(x.min(), x.max() + w, w)
    i = np.digitize(x, e)
    xs = np.array([x[i == k].mean() for k in np.unique(i)])
    ys = np.array([np.median(y[i == k]) for k in np.unique(i)])
    return xs, ys


def plot(row, name: str) -> Path:
    lc = lightcurves.load(int(row["tic"]))
    t, f = lc["t"].astype(float), lc["f"].astype(float)
    flat, edge = search.detrend(t, f)
    dur = row["dur_h"] / 24
    title = (f"TIC {int(row['tic'])}  Tmag {row['Tmag']:.1f}  R* {row['rad']:.2f}  {row['kind']}  "
             f"S/N {row['snr']:.1f}  depth {row['depth'] * 1e6:.0f} ppm  Rp {row['rp_re']:.1f} Re")
    if row["kind"] == "single":
        m = np.abs(t - row["t0"]) < 3
        fig, ax = plt.subplots(4, 1, figsize=(8, 8), sharex=True)
        x = t[m] - row["t0"]
        ax[0].plot(x, f[m], ".", ms=2, color="0.5")
        ax[0].set_ylabel("PDCSAP")
        ax[1].plot(x, flat[m], ".", ms=2, color="0.5")
        xb, yb = _bin(x, flat[m], 1 / 24)
        ax[1].plot(xb, yb, "o", ms=3, color="C3")
        ax[1].axvspan(-dur / 2, dur / 2, color="C0", alpha=0.15)
        ax[1].set_ylabel("detrended")
        sec = lc["sector"][m]
        for col, lab in (("c1", "col"), ("c2", "row")):
            c = lc[col][m].astype(float).copy()
            for s_ in np.unique(sec):
                c[sec == s_] -= np.median(c[sec == s_])
            ax[2].plot(x, c, ".", ms=2, label=lab)
        ax[2].legend(fontsize=7)
        ax[2].set_ylabel("centroid (px)")
        ax[3].plot(x, lc["bkg"][m], ".", ms=2, color="C2")
        ax[3].set_ylabel("background")
        for d in lc["dumps"]:
            if abs(d - row["t0"]) < 3:
                for a in ax:
                    a.axvline(d - row["t0"], color="k", lw=0.5, ls=":")
        ax[3].set_xlabel(f"days from BTJD {row['t0']:.3f}")
    else:
        P, t0 = row["period"], row["t0"]
        ph = ((t - t0) / P + 0.5) % 1 - 0.5
        n = np.round((t - t0) / P).astype(int)
        ok = np.isfinite(flat) & ~edge
        fig, ax = plt.subplots(2, 2, figsize=(9, 7))
        x = ph[ok] * P * 24
        win = np.abs(x) < 4 * row["dur_h"]
        ax[0, 0].plot(x[win], flat[ok][win], ".", ms=1.5, color="0.6")
        xb, yb = _bin(x[win], flat[ok][win], max(row["dur_h"] / 8, 0.25))
        ax[0, 0].plot(xb, yb, "o", ms=3, color="C3")
        ax[0, 0].set_xlabel("hours from transit")
        ax[0, 0].set_title(f"P = {P:.5f} d", fontsize=9)
        for k, c, lab in ((0, "C0", "even"), (1, "C1", "odd")):
            s = ok & (n % 2 == k)
            xx = ph[s] * P * 24
            w = np.abs(xx) < 3 * row["dur_h"]
            xb, yb = _bin(xx[w], flat[s][w], max(row["dur_h"] / 6, 0.25))
            ax[0, 1].plot(xb, yb, "o-", ms=3, color=c, label=lab)
        ax[0, 1].legend(fontsize=7)
        ax[0, 1].set_title("odd / even", fontsize=9)
        ph2 = ((t - t0) / P) % 1 - 0.5
        x2 = ph2[ok] * P * 24
        w2 = np.abs(x2) < 4 * row["dur_h"]
        xb, yb = _bin(x2[w2], flat[ok][w2], max(row["dur_h"] / 6, 0.25))
        ax[1, 0].plot(xb, yb, "o", ms=3, color="C2")
        ax[1, 0].set_title("phase 0.5 (secondary?)", fontsize=9)
        ins = ok & (np.abs(ph * P) < dur / 2)
        ep = np.unique(n[ins])
        dd = [1 - np.median(flat[ins & (n == e)]) for e in ep]
        ax[1, 1].plot(t0 + ep * P, np.array(dd) * 1e6, "o", ms=3)
        ax[1, 1].axhline(row["depth"] * 1e6, color="k", lw=0.5)
        ax[1, 1].set_title("depth of each transit (ppm)", fontsize=9)
        ax[1, 1].set_xlabel("BTJD")
    fig.suptitle(title, fontsize=9)
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=80)
    plt.close(fig)
    return p


def main(argv=None):
    c = pd.read_csv(CANDS)
    sel = c[c["vet_status"] == "pass"]
    for i, r in sel.iterrows():
        name = f"{int(r['tic'])}_{r['kind']}_{i}"
        print(plot(r, name))


if __name__ == "__main__":
    sys.exit(main())
