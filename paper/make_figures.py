"""Figures for the paper. Run from the repository root: python paper/make_figures.py"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from planethunt import lightcurves, search  # noqa: E402
import closer_look as CL  # noqa: E402

OUT = ROOT / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
C1, C2 = "#257de0", "#f47230"  # validated categorical slots 1-2
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 0.6,
                     "xtick.direction": "in", "ytick.direction": "in", "savefig.dpi": 300})

TOP = [38680704, 149600256, 230112049, 350584067, 309616710, 350861890, 30194759, 29778632]


def fold_panel(ax, tic, fit, tg):
    st = tg.loc[tic]
    lc = lightcurves.load(tic)
    t, f, sec = lc["t"].astype(float), lc["f"].astype(float), lc["sector"]
    ok = np.isfinite(t) & np.isfinite(f)
    t, f, sec = t[ok], f[ok], sec[ok]
    expo = np.zeros(len(t))
    for s_ in np.unique(sec):
        m = sec == s_
        expo[m] = np.median(np.diff(t[m])) if m.sum() > 2 else 1 / 144
    P, t0 = fit.P, fit.t0
    dur = fit.T14_h / 24
    flat, edge = CL.flatten_masked(t, f, t0, P, max(dur, 2 / 24))
    g = np.isfinite(flat) & ~edge
    t, flat, expo = t[g], flat[g], expo[g]
    x = (((t - t0) / P + 0.5) % 1 - 0.5) * P * 24
    w = np.abs(x) < 2.5 * fit.T14_h
    ax.plot(x[w], (flat[w] - 1) * 1e6, ".", ms=0.6, color="#c8c8c8", rasterized=True, zorder=1)
    bw = 0.5 if fit.T14_h > 4 else 0.33
    bins = np.arange(-2.5 * fit.T14_h, 2.5 * fit.T14_h + bw, bw)
    idx = np.digitize(x[w], bins)
    yb = np.array([np.mean(flat[w][idx == k]) if (idx == k).sum() > 5 else np.nan for k in range(1, len(bins))])
    eb = np.array([np.std(flat[w][idx == k]) / np.sqrt((idx == k).sum()) if (idx == k).sum() > 5 else np.nan
                   for k in range(1, len(bins))])
    ax.errorbar(bins[:-1] + bw / 2, (yb - 1) * 1e6, eb * 1e6, fmt="o", ms=2.2, color=INK, lw=0.6, zorder=3)
    xm = np.linspace(-2.5, 2.5, 600) * fit.T14_h
    u1, u2 = CL.ld_coeffs(st.Teff)
    th = [0.0, P, fit.rp_rs, fit.b, np.log(fit.a_rs)]
    mod = CL.model(th, xm / 24, u1, u2, np.full(len(xm), 1 / 144))
    ax.plot(xm, (mod - 1) * 1e6, "-", color=C1, lw=1.2, zorder=4)
    d = fit.depth_ppm
    ax.set_ylim(-2.0 * d, 1.0 * d)
    ax.set_xlim(-2.5 * fit.T14_h, 2.5 * fit.T14_h)
    ax.axhline(0, color=GRID, lw=0.6, zorder=0)
    ax.set_title(f"TIC {tic}:  $P$ = {P:.4f} d,  $R_p$ = {fit.rp_re:.1f} R$_\\oplus$", fontsize=7.5, color=INK, pad=3)


def fig_folds():
    fits = pd.read_csv(ROOT / "candidates/closer_look.csv").set_index("tic")
    tg = pd.read_csv(ROOT / "data/processed/targets.csv").set_index("tic")
    fig, axs = plt.subplots(4, 2, figsize=(7.0, 7.6))
    for ax, tic in zip(axs.ravel(), TOP):
        fold_panel(ax, tic, fits.loc[tic], tg)
    for ax in axs[-1]:
        ax.set_xlabel("Hours from mid-transit")
    for ax in axs[:, 0]:
        ax.set_ylabel("Relative flux (ppm)")
    fig.tight_layout(h_pad=0.8, w_pad=1.0)
    fig.savefig(OUT / "folds.pdf")
    plt.close(fig)


def fig_long_period():
    tic = 141423461
    lc = lightcurves.load(tic)
    t, f = lc["t"].astype(float), lc["f"].astype(float)
    ok = np.isfinite(t) & np.isfinite(f)
    t, f = t[ok], f[ok]
    epochs = [1428.26, 2107.62, 2277.45]
    flat, edge = CL.flatten_masked(t, f, epochs[0], 169.84, 0.4)
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.1), sharey=True)
    for ax, e in zip(axs, epochs):
        w = (np.abs(t - e) < 1.2) & np.isfinite(flat)
        ax.plot((t[w] - e) * 24, (flat[w] - 1) * 100, "o", ms=1.6, color=INK)
        ax.axhline(0, color=GRID, lw=0.6, zorder=0)
        ax.set_title(f"BTJD {e:.2f}", fontsize=7.5, color=INK)
        ax.set_xlabel("Hours from mid-transit")
        ax.set_xlim(-28, 28)
    axs[0].set_ylabel("Relative flux (%)")
    axs[0].set_ylim(-1.8, 0.6)
    fig.tight_layout(w_pad=0.5)
    fig.savefig(OUT / "tic141423461.pdf")
    plt.close(fig)


def fig_injection():
    edges = [1, 2, 3, 4, 6, 9, 12.1]
    fig, ax = plt.subplots(figsize=(3.3, 2.4))
    for kind, col, mk, lab in (("periodic", C1, "o", "Periodic (1-40 d)"), ("single", C2, "s", "Single transit")):
        d = pd.read_csv(ROOT / f"data/processed/inject_{kind}.csv")
        d["bin"] = pd.cut(d.rp_re, edges, right=False)
        g = d.groupby("bin", observed=False).recovered.agg(["mean", "size"])
        x = np.sqrt(np.array(edges[:-1]) * np.array(edges[1:]))
        k = g["size"].to_numpy()
        p = g["mean"].to_numpy()
        e = np.sqrt(np.clip(p * (1 - p), 0.01, None) / np.maximum(k, 1))
        ax.errorbar(x, p * 100, e * 100, fmt=mk + "-", color=col, ms=4, lw=1.4, capsize=0)
        if kind == "periodic":
            ax.text(x[0], p[0] * 100 + 9, lab, color=INK, fontsize=6.5, va="bottom", ha="left")
        else:
            ax.text(x[1] * 1.12, p[1] * 100 - 4, lab, color=INK, fontsize=6.5, va="top", ha="left")
    ax.set_xscale("log")
    ax.set_xticks([1, 2, 3, 5, 10])
    ax.set_xticklabels(["1", "2", "3", "5", "10"])
    ax.set_xlim(1, 14)
    ax.set_ylim(-3, 103)
    ax.set_xlabel(r"Injected radius ($R_\oplus$)")
    ax.set_ylabel("Recovered (%)")
    ax.grid(axis="y", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "injection.pdf")
    plt.close(fig)


def fig_radius_period():
    c = pd.read_csv(ROOT / "candidates/closer_look.csv")
    drop = {349522732, 349406467}
    c = c[~c.tic.isin(drop)]
    graz = c.b > 0.9
    fig, ax = plt.subplots(figsize=(3.3, 2.5))
    ax.plot(c.P[~graz], c.rp_re[~graz], "o", ms=5, color=C1, mec="white", mew=0.8, label="Periodic candidates")
    ax.plot(c.P[graz], c.rp_re[graz], "o", ms=5, mfc="white", mec=C1, mew=1.0, label="Grazing (size uncertain)")
    ax.plot([169.84], [19.0], "s", ms=5, color=C2, mec="white", mew=0.8, label="TIC 141423461 (3 transits)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Orbital period (d)")
    ax.set_ylabel(r"Radius ($R_\oplus$)")
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_yticks([2, 3, 5, 10, 20])
    ax.set_yticklabels(["2", "3", "5", "10", "20"])
    ax.set_xticks([10, 20, 50, 100, 200])
    ax.set_xticklabels(["10", "20", "50", "100", "200"])
    ax.grid(color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(fontsize=6, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "radius_period.pdf")
    plt.close(fig)


if __name__ == "__main__":
    import os
    os.chdir(ROOT)
    fig_folds()
    fig_long_period()
    fig_injection()
    fig_radius_period()
    print("figures written to", OUT)
