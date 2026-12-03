"""Inject-and-recover: how sensitive is the search?

Takes searched stars' real light curves, multiplies in a synthetic transit
(trapezoid, depth (Rp/R*)^2, duration from the star's density, random impact
parameter), reruns the same search, and records whether it was recovered with
the same thresholds vetting uses.

Run: python -m planethunt.inject --n 200 --kind single|periodic
Writes data/processed/inject_<kind>.csv and candidates/sensitivity.csv (summary).
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from . import lightcurves, search
from .vet import BLS_SDE, BLS_SNR, G, MSUN, RSUN, RSUN_RE, SINGLE_SNR

TARGETS = Path("data/processed/targets.csv")


def transit_model(t, t0, P, dur, depth, ingress_frac=0.15):
    """Trapezoid; P=None for a single transit."""
    dt = np.abs(t - t0) if P is None else np.abs(((t - t0) / P + 0.5) % 1 - 0.5) * P
    full = dur * (1 - 2 * ingress_frac) / 2
    half = dur / 2
    m = np.ones_like(t)
    m[dt <= full] -= depth
    edge = (dt > full) & (dt < half)
    m[edge] -= depth * (half - dt[edge]) / (half - full)
    return m


def duration_d(P, rad, mass, b):
    a = (G * mass * MSUN * (P * 86400) ** 2 / (4 * np.pi ** 2)) ** (1 / 3) / (rad * RSUN)
    return P / np.pi * np.arcsin(np.sqrt(max((1) ** 2 - b ** 2, 1e-4)) / a)


def one(args):
    tic, rad, mass, kind, rp_re, P, seed = args
    rng = np.random.default_rng(seed)
    lc = lightcurves.load(int(tic))
    t = lc["t"].astype(float)
    b = rng.uniform(0, 0.7)
    depth = (rp_re / (rad * RSUN_RE)) ** 2
    dur = duration_d(P, rad, mass, b)
    # pick an epoch inside the data, away from gaps
    ok = ~search.near_gap(t, pad=search.EDGE_PAD_D + dur)
    t0 = float(rng.choice(t[ok])) if ok.any() else float(rng.choice(t))
    lc = dict(lc)
    lc["f"] = (lc["f"].astype(float) * transit_model(t, t0, None if kind == "single" else P, dur, depth)).astype(np.float32)
    res = search.search_lc(lc, tic, do_bls=(kind == "periodic"))
    rec = False
    best = np.nan
    if kind == "single":
        for e in res["singles"]:
            if abs(e["t0"] - t0) < max(dur, 1 / 24) and e["snr"] >= SINGLE_SNR and e["snr_median"] >= 0.75 * SINGLE_SNR:
                rec, best = True, e["snr"]
                break
    else:
        bl = res.get("bls")
        if bl:
            r = bl["period"] / P
            hit = min(abs(r - 1), abs(r - 0.5), abs(r - 2)) < 0.01
            best = bl["snr"]
            rec = bool(hit and bl["sde"] >= BLS_SDE and bl["snr"] >= BLS_SNR)
    return dict(tic=tic, kind=kind, rp_re=rp_re, period=P, b=b, dur_h=dur * 24, depth_ppm=depth * 1e6,
                cdpp_1h_ppm=res["cdpp_1h_ppm"], recovered=rec, snr=best)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--kind", choices=["single", "periodic"], default="single")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args(argv)
    tg = pd.read_csv(TARGETS)
    have = {int(p.stem) for p in lightcurves.LC_DIR.glob("*.npz")}
    tg = tg[tg["tic"].isin(have)]
    rng = np.random.default_rng(42)
    jobs = []
    for i in range(a.n):
        r = tg.iloc[rng.integers(len(tg))]
        rp = float(np.exp(rng.uniform(np.log(1.0), np.log(12.0))))
        P = float(np.exp(rng.uniform(np.log(20 if a.kind == "single" else 1.0), np.log(400 if a.kind == "single" else 40.0))))
        mass = r["mass"] if np.isfinite(r["mass"]) and r["mass"] > 0 else r["rad"]
        jobs.append((int(r["tic"]), float(r["rad"]), float(mass), a.kind, rp, P, int(rng.integers(1 << 31))))
    with ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(one, jobs))
    df = pd.DataFrame(rows)
    out = Path(f"data/processed/inject_{a.kind}.csv")
    if out.exists():
        df = pd.concat([pd.read_csv(out), df], ignore_index=True)
    df.to_csv(out, index=False)
    bins = [1, 2, 3, 4, 6, 9, 12.1]
    df["rp_bin"] = pd.cut(df["rp_re"], bins, right=False)
    summ = df.groupby("rp_bin", observed=True)["recovered"].agg(["mean", "size"]).reset_index()
    summ["rp_bin"] = summ["rp_bin"].astype(str)
    print(a.kind, "recovered fraction by planet radius (Re):")
    print(summ.to_string(index=False))
    sens = Path("candidates/sensitivity.csv")
    summ.insert(0, "kind", a.kind)
    if sens.exists():
        old = pd.read_csv(sens)
        summ = pd.concat([old[old["kind"] != a.kind], summ], ignore_index=True)
    summ.to_csv(sens, index=False)


if __name__ == "__main__":
    sys.exit(main())
