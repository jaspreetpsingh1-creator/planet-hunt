"""Closer look at periodic candidates: transit-model fit, stellar-density check, shape, odd/even, secondary.

For each TIC (must be a periodic signal in data/processed/signals.csv with a light curve in data/processed/lc):
  * re-detrends with the transits masked (so the running median does not eat into the dip)
  * fits a limb-darkened transit model (circular orbit; free t0, P, Rp/R*, b, a/R*),
    integrated over the binned cadence
  * stellar density from the fit vs the TIC density (mass / radius^3): a large mismatch
    points to a wrong host star (blend), an eccentric orbit, or a bad TIC radius
  * odd/even depths with the shape fixed; a scan for a secondary eclipse at any phase
  * a phase-folded plot in candidates/closer_look/<tic>.png
Usage: closer_look.py TIC [TIC ...]  -> prints a table and writes candidates/closer_look.csv
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from planethunt import lightcurves, search  # noqa: E402

OUT = Path("candidates/closer_look")
G = 6.674e-8
RHO_SUN = 1.41  # g/cc
RG = np.linspace(0.0005, 0.9995, 400)  # radial grid on the stellar disc


def ld_coeffs(teff):
    """Rough quadratic limb darkening in the TESS band (Claret 2017 trend for dwarfs)."""
    teff = np.clip(teff if np.isfinite(teff) else 5500, 3000, 7000)
    u1 = np.interp(teff, [3000, 4000, 5000, 6000, 7000], [0.20, 0.45, 0.42, 0.33, 0.26])
    u2 = np.interp(teff, [3000, 4000, 5000, 6000, 7000], [0.38, 0.20, 0.20, 0.24, 0.28])
    return u1, u2


def occult(z, p, u1, u2):
    """Fractional flux drop for planet radius p (stellar radii) at sky separation z, quadratic LD."""
    z = np.atleast_1d(z)[:, None]
    r = RG[None, :]
    mu = np.sqrt(1 - RG ** 2)
    I = 1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2
    with np.errstate(invalid="ignore", divide="ignore"):
        c = (r ** 2 + z ** 2 - p ** 2) / (2 * r * z)
        ang = 2 * np.arccos(np.clip(c, -1, 1))
    ang = np.where(r + z <= p, 2 * np.pi, ang)        # ring fully inside the planet disc
    ang = np.where((r >= z + p) | (r <= z - p), 0, ang)  # ring untouched
    dr = RG[1] - RG[0]
    blocked = (ang * r * I[None, :]).sum(1) * dr
    total = 2 * np.pi * (I * RG).sum() * dr
    return blocked / total


def model(theta, t, u1, u2, exp_d, nsub=9):
    t0, P, p, b, lar = theta
    a = np.exp(lar)
    off = (np.arange(nsub) - (nsub - 1) / 2) / nsub
    tt = (t[:, None] + np.broadcast_to(exp_d, t.shape)[:, None] * off[None, :]).ravel()  # per-point exposure
    ph = 2 * np.pi * (((tt - t0) / P + 0.5) % 1 - 0.5)
    x = a * np.sin(ph)
    y = b * np.cos(ph)
    z = np.hypot(x, y)
    front = np.cos(ph) > 0
    d = np.zeros_like(tt)
    m = front & (z < 1 + p)
    if m.any():
        d[m] = occult(z[m], p, u1, u2)
    return 1 - d.reshape(len(t), nsub).mean(1)


def flatten_masked(t, f, t0, P, dur):
    ph = ((t - t0) / P + 0.5) % 1 - 0.5
    intr = np.abs(ph * P) < 1.0 * dur
    fm = f.copy()
    fm[intr] = np.nan
    trend = np.empty_like(f)
    for idx in search.segments(t):
        s = pd.Series(fm[idx], index=pd.to_timedelta(t[idx] - t[idx][0], unit="D"))
        tr = s.rolling(pd.Timedelta(days=search.WINDOW_D), center=True, min_periods=5).median()
        trend[idx] = tr.interpolate(limit_direction="both").to_numpy()
    flat = f / trend
    _, edge = search.detrend(t, f)
    return flat, edge


def box_depth(t, f, P, t0, dur):
    ph = ((t - t0) / P + 0.5) % 1 - 0.5
    i = np.abs(ph * P) < dur / 2
    o = (np.abs(ph * P) > dur) & (np.abs(ph * P) < 3 * dur)
    if i.sum() < 3:
        return np.nan, np.nan
    return 1 - np.mean(f[i]) / np.median(f[o]), search.robust_std(f[o]) / np.sqrt(i.sum())


def secondary_scan(t, f, P, t0, dur):
    """Deepest box dip of the transit duration at any phase away from the transit, in sigma."""
    best = (0, np.nan, np.nan)
    ph = ((t - t0) / P) % 1
    sig = search.robust_std(f)
    for c in np.arange(0.1, 0.9, dur / P / 3):
        i = np.abs(ph - c) < dur / P / 2
        if i.sum() < 5:
            continue
        d = 1 - np.mean(f[i])
        s = d / (sig / np.sqrt(i.sum()))
        if s > best[0]:
            best = (s, c, d)
    i5 = np.abs(ph - 0.5) < dur / P / 2
    d5 = (1 - np.mean(f[i5]), sig / np.sqrt(max(i5.sum(), 1))) if i5.sum() >= 5 else (np.nan, np.nan)
    return best, d5


def look(tic, sig, tg):
    row = sig[(sig.tic == tic) & (sig.kind == "periodic")].iloc[0]
    st = tg.loc[tic]
    lc = lightcurves.load(tic)
    t = lc["t"].astype(float)
    f = lc["f"].astype(float)
    ok = np.isfinite(t) & np.isfinite(f)
    sec = lc["sector"][ok]
    t, f = t[ok], f[ok]
    # exposure per point: the cadence of its sector (30 min in sectors 1-26, 10 min in 27-55, 200 s binned to 10 min after)
    expo = np.zeros(len(t))
    for s_ in np.unique(sec):
        m = sec == s_
        expo[m] = np.median(np.diff(t[m])) if m.sum() > 2 else 1 / 144
    P, t0, dur = float(row.period), float(row.t0), float(row.dur_h) / 24
    flat, edge = flatten_masked(t, f, t0, P, dur)
    good = np.isfinite(flat) & ~edge
    t, flat, expo = t[good], flat[good], expo[good]
    u1, u2 = ld_coeffs(st.Teff)
    ph = ((t - t0) / P + 0.5) % 1 - 0.5
    win = np.abs(ph * P) < 3 * dur
    tw, fw, exp_d = t[win], flat[win], expo[win]
    sig_pt = search.robust_std(flat[~win])
    depth = max(float(row.depth), 2e-4)
    rho_tic = st.mass / st.rad ** 3 * RHO_SUN if np.isfinite(st.mass) and np.isfinite(st.rad) else np.nan
    a0 = (G * (rho_tic if np.isfinite(rho_tic) else 1.4) * (P * 86400) ** 2 / (3 * np.pi)) ** (1 / 3)
    fix = None
    # same fit with a/R* fixed by the TIC stellar density (circular orbit): how much worse is it?
    dchi2 = np.nan
    if np.isfinite(rho_tic):
        la = np.log(a0)
        for b0 in (0.1, 0.5, 0.8):
            r = least_squares(lambda q: (fw - model([*q, la], tw, u1, u2, exp_d)) / sig_pt,
                              [t0, P, np.sqrt(depth) * 1.1, b0],
                              bounds=([t0 - dur / 2, P * 0.999, 0.005, 0], [t0 + dur / 2, P * 1.001, 0.5, 1.5]),
                              x_scale=[dur / 10, P * 1e-4, 0.005, 0.1])
            if fix is None or r.cost < fix.cost:
                fix = r
    best = None
    starts = [[t0, P, np.sqrt(depth) * 1.1, b0, np.log(a0 * k)] for b0 in (0.1, 0.5, 0.8) for k in (0.6, 1.0, 1.6)]
    if fix is not None:
        starts.append([*fix.x, np.log(a0)])
    for x0 in starts:
        lo = [t0 - dur / 2, P * 0.999, 0.005, 0, np.log(1.5)]
        hi = [t0 + dur / 2, P * 1.001, 0.5, 1.5, np.log(500)]
        x0 = np.clip(x0, np.array(lo) + 1e-9, np.array(hi) - 1e-9)
        r = least_squares(lambda th: (fw - model(th, tw, u1, u2, exp_d)) / sig_pt, x0, bounds=(lo, hi),
                          x_scale=[dur / 10, P * 1e-4, 0.005, 0.1, 0.1])
        if best is None or r.cost < best.cost:
            best = r
    dchi2 = 2 * (fix.cost - best.cost) if fix is not None else np.nan
    th = best.x
    dof = max(len(fw) - 5, 1)
    chi2r = 2 * best.cost / dof
    try:
        cov = np.linalg.inv(best.jac.T @ best.jac) * max(chi2r, 1)
        err = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        err = np.full(5, np.nan)
    t0f, Pf, p, b, lar = th
    a = np.exp(lar)
    rho_fit = 3 * np.pi * a ** 3 / (G * (Pf * 86400) ** 2)
    rho_err = 3 * rho_fit * err[4]
    # chi2 of the best fit vs a no-transit line, for the transit S/N
    snr = np.sqrt(max(np.sum((fw - 1) ** 2) / sig_pt ** 2 - 2 * best.cost, 0))
    # shape: T14 and T23 (flat bottom) from the fit
    def tdur(k):
        arg = ((1 + k * p) ** 2 - b ** 2)
        return Pf / np.pi * np.arcsin(min(np.sqrt(arg) / a, 1)) if arg > 0 else 0.0
    T14, T23 = tdur(1), tdur(-1)
    # odd / even with the shape fixed: scale the model depth
    n = np.round((tw - t0f) / Pf).astype(int)
    mfit = model(th, tw, u1, u2, exp_d)
    oe = {}
    for name, sel in (("odd", n % 2 == 1), ("even", n % 2 == 0)):
        mm = 1 - mfit[sel]
        if mm.sum() > 0:
            k = np.sum((1 - fw[sel]) * mm) / np.sum(mm ** 2)
            oe[name] = (k, 1 / np.sqrt(np.sum(mm ** 2)) * sig_pt)
        else:
            oe[name] = (np.nan, np.nan)
    oe_sig = abs(oe["odd"][0] - oe["even"][0]) / np.hypot(oe["odd"][1], oe["even"][1])
    (sec_s, sec_ph, sec_d), (d5, d5e) = secondary_scan(t, flat, Pf, t0f, max(T14, dur))
    rp = p * st.rad * 109.1
    out = dict(tic=tic, P=round(Pf, 5), P_err=float(f"{err[1]:.1g}"), t0=round(t0f, 4), rp_rs=round(p, 4),
               rp_re=round(rp, 2), b=round(b, 2), b_err=round(err[3], 2), a_rs=round(a, 1),
               T14_h=round(T14 * 24, 2), flat_frac=round(T23 / T14, 2) if T14 > 0 else 0,
               depth_ppm=round((1 - mfit.min()) * 1e6), snr=round(snr, 1),
               rho_fit=round(rho_fit, 2), rho_fit_err=round(rho_err, 2), rho_tic=round(rho_tic, 2),
               rho_ratio=round(rho_fit / rho_tic, 2) if np.isfinite(rho_tic) else np.nan,
               dchi2_tic_density=round(dchi2, 1),
               oddeven_sigma=round(oe_sig, 1), sec_phase05_ppm=round(d5 * 1e6), sec_phase05_err=round(d5e * 1e6),
               sec_best_sigma=round(sec_s, 1), sec_best_phase=round(sec_ph, 3) if np.isfinite(sec_ph) else np.nan,
               chi2r=round(chi2r, 2))
    # plot
    OUT.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    x = (((tw - t0f) / Pf + 0.5) % 1 - 0.5) * Pf * 24
    o = np.argsort(x)
    ax[0].plot(x, (fw - 1) * 1e6, ".", ms=1.5, color="0.6")
    bins = np.arange(-3 * dur * 24, 3 * dur * 24, 0.25)
    bi = np.digitize(x, bins)
    bm = [np.median(fw[bi == k]) for k in range(1, len(bins))]
    ax[0].plot(bins[:-1] + 0.125, (np.array(bm) - 1) * 1e6, "o", ms=3, color="k")
    ax[0].plot(x[o], (mfit[o] - 1) * 1e6, "-", color="C3")
    ax[0].set(xlabel="hours from mid-transit", ylabel="ppm",
              title=f"TIC {tic}  P={Pf:.4f} d  Rp={rp:.1f} R_E  b={b:.2f}")
    lim = 3 * max(depth * 1e6, 300)
    ax[0].set_ylim(-lim, lim / 2)
    ph_all = ((t - t0f) / Pf) % 1
    pb = np.linspace(0, 1, 201)
    pi = np.digitize(ph_all, pb)
    pm = [np.median(flat[pi == k]) if (pi == k).sum() > 3 else np.nan for k in range(1, len(pb))]
    ax[1].plot(pb[:-1] + 0.0025, (np.array(pm) - 1) * 1e6, ".", color="k")
    ax[1].axvline(0.5, color="C0", lw=0.5)
    ax[1].set(xlabel="phase", ylabel="ppm", title="full phase (binned): secondary eclipse?")
    ax[1].set_ylim(-lim, lim / 2)
    fig.tight_layout()
    fig.savefig(OUT / f"{tic}.png", dpi=90)
    plt.close(fig)
    return out


if __name__ == "__main__":
    sig = pd.read_csv("data/processed/signals.csv")
    tg = pd.read_csv("data/processed/targets.csv").set_index("tic")
    rows = []
    for tic in map(int, sys.argv[1:]):
        try:
            r = look(tic, sig, tg)
        except Exception as e:  # noqa: BLE001
            r = dict(tic=tic, error=repr(e))
        rows.append(r)
        print(r, flush=True)
    import os
    pd.DataFrame(rows).to_csv(os.environ.get("CL_OUT", "candidates/closer_look.csv"), index=False)
