"""Transit search on one star's light curve.

1. Detrend: per continuous segment, divide by a 1.5-day running median.
2. Single events: box filter at durations 1-13 h, S/N normalised by the
   S/N series' own robust scatter (absorbs red noise). Keeps dips >= SINGLE_MIN.
3. Periodic: BLS on 30-min bins per observing block (periods 1-40 d), strongest
   peaks refined on all data; counts how many blocks found the period.

Output: data/processed/search/<tic>.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.timeseries import BoxLeastSquares

from . import lightcurves

OUT_DIR = Path("data/processed/search")
WINDOW_D = 1.5
GAP_D = 0.5
DURS_H = np.array([1.0, 1.5, 2.5, 4.0, 6.0, 9.0, 13.0])
SINGLE_MIN = 7.0
VERSION = 2  # bump when the search changes; run.py redoes older results
EDGE_PAD_D = 0.4
BLS_DURS_H = np.array([1.5, 2.5, 4.0, 6.0, 9.0])


def segments(t, gap=GAP_D):
    br = np.where(np.diff(t) > gap)[0] + 1
    return np.split(np.arange(len(t)), br)


def detrend(t, f):
    trend = np.empty_like(f)
    for idx in segments(t):
        s = pd.Series(f[idx], index=pd.to_timedelta(t[idx] - t[idx][0], unit="D"))
        trend[idx] = s.rolling(pd.Timedelta(days=WINDOW_D), center=True, min_periods=5).median().to_numpy()
    flat = f / trend
    # drop the ragged 0.25 d at each segment edge where the median is one-sided
    edge = np.zeros(len(t), bool)
    for idx in segments(t):
        tt = t[idx]
        edge[idx] = (tt - tt[0] < 0.25) | (tt[-1] - tt < 0.25)
    return flat, edge


def robust_std(x):
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan


def local_sigma(t, r, window_d=1.0):
    """Running robust scatter (1.4826 * rolling median |r|) in a +-window/2 window."""
    s = pd.Series(np.abs(r), index=pd.to_timedelta(t - t[0], unit="D"))
    return 1.4826 * s.rolling(pd.Timedelta(days=window_d), center=True, min_periods=10).median().to_numpy()


def near_gap(t, pad=EDGE_PAD_D, gap=0.2):
    """True for points within `pad` days of a gap longer than `gap` days (or the data ends)."""
    starts = np.r_[t[0], t[1:][np.diff(t) > gap]]
    ends = np.r_[t[:-1][np.diff(t) > gap], t[-1]]
    i = np.searchsorted(starts, t, side="right") - 1
    return (t - starts[i] < pad) | (ends[i] - t < pad)


def single_events(t, r, sig, cad):
    """r = flat - 1 (residual), sig = per-point local noise, cad = per-point cadence (d)."""
    w = 1.0 / sig ** 2
    cw = np.concatenate([[0], np.cumsum(w)])
    cwr = np.concatenate([[0], np.cumsum(w * r)])
    best = np.zeros(len(t))
    bestd = np.zeros(len(t))
    bestdepth = np.zeros(len(t))
    edge = near_gap(t)
    for d in DURS_H / 24:
        lo = np.searchsorted(t, t - d / 2)
        hi = np.searchsorted(t, t + d / 2, side="right")
        n = hi - lo
        sw = cw[hi] - cw[lo]
        depth = -(cwr[hi] - cwr[lo]) / np.where(sw > 0, sw, 1)
        snr = depth * np.sqrt(sw)
        good = (n >= 0.6 * d / cad) & ~near_gap(t, pad=EDGE_PAD_D + d / 2)
        snr = np.where(good, snr, 0)
        scale = robust_std(snr[good]) if good.sum() > 50 else np.nan
        if not np.isfinite(scale) or scale <= 0:
            continue
        snr = snr / max(scale, 1.0)
        upd = snr > best
        best[upd], bestd[upd], bestdepth[upd] = snr[upd], d, depth[upd]
    events = []
    order = np.argsort(-best)
    taken = np.zeros(len(t), bool)
    for i in order:
        if best[i] < SINGLE_MIN or len(events) >= 15:
            break
        if taken[i]:
            continue
        d = bestd[i]
        sel = np.abs(t - t[i]) < max(1.0, 1.5 * d)
        taken |= sel
        # robustness: median-based depth must also be significant (one bad point can't make it)
        inn = np.abs(t - t[i]) < d / 2
        oot = (np.abs(t - t[i]) > d) & (np.abs(t - t[i]) < d + max(d, 0.5))
        if inn.sum() < 3 or oot.sum() < 6:
            continue
        dmed = np.median(r[oot]) - np.median(r[inn])
        snr_med = dmed / (1.253 * np.median(sig[inn]) / np.sqrt(inn.sum()))
        if snr_med < 0.7 * SINGLE_MIN:
            continue
        events.append(dict(t0=float(t[i]), snr=float(best[i]), snr_median=float(snr_med), dur_h=float(d * 24),
                           depth=float(bestdepth[i]), n_in=int(inn.sum())))
    return events


def _periodogram(tb, rb, eb, pmin, pmax, drift_frac=0.5, nmax=150_000, durs=BLS_DURS_H):
    T = tb[-1] - tb[0]
    dmin = BLS_DURS_H[0] / 24
    ratio = 1 + drift_frac * dmin / T
    n = min(int(np.log(pmax / pmin) / np.log(ratio)) + 2, nmax)
    periods = pmin * np.exp(np.linspace(0, np.log(pmax / pmin), n))
    model = BoxLeastSquares(tb, rb + 1, dy=eb)
    res = model.power(periods, durs / 24, objective="snr")
    p = np.asarray(res.power)
    med = pd.Series(p).rolling(min(2001, len(p) // 5 * 2 + 1), center=True, min_periods=1).median().to_numpy()
    pp = p - med
    sde = (pp - pp.mean()) / pp.std()
    return model, res, sde


def _top_peaks(res, sde, k=3):
    """Up to k peaks separated by >1% in period."""
    order = np.argsort(-sde)
    out = []
    for i in order:
        P = res.period[i]
        if all(abs(P / q - 1) > 0.01 for q, _ in out):
            out.append((float(P), float(sde[i])))
        if len(out) >= k:
            break
    return out


def bls(t, r, sig, max_dur_h=None):
    """Block BLS: periodogram per observing block (split at gaps > 30 d), then
    refine the strongest block peaks on all data. Reports the best signal and how
    many blocks independently found its period."""
    tb_idx = np.floor((t - t[0]) / (30 / 1440)).astype(np.int64)
    u, inv = np.unique(tb_idx, return_inverse=True)
    w = 1 / sig ** 2
    sw = np.bincount(inv, weights=w)
    tb = np.bincount(inv, weights=t * w) / sw
    rb = np.bincount(inv, weights=r * w) / sw
    eb = 1 / np.sqrt(sw)
    durs = BLS_DURS_H if max_dur_h is None else BLS_DURS_H[BLS_DURS_H <= max(max_dur_h, BLS_DURS_H[1])]
    blocks = [b for b in segments(tb, gap=30.0) if tb[b][-1] - tb[b][0] >= 20]
    peaks = []  # (period, sde, block)
    for j, b in enumerate(blocks):
        T = tb[b][-1] - tb[b][0]
        pmax = min(40.0, T / 2)
        if pmax <= 1.5:
            continue
        _, res, sde = _periodogram(tb[b], rb[b], eb[b], 1.0, pmax, durs=durs)
        peaks += [(P, s, j) for P, s in _top_peaks(res, sde)]
    if not peaks:
        return None
    # refine each distinct strong block peak on all data
    best = None
    tried = []
    for P, s, j in sorted(peaks, key=lambda x: -x[1])[:4]:
        if any(abs(P / q - 1) < 0.005 for q in tried):
            continue
        tried.append(P)
        model = BoxLeastSquares(tb, rb + 1, dy=eb)
        T = tb[-1] - tb[0]
        n = int(0.02 * P / (0.25 * BLS_DURS_H[0] / 24 * P / T)) + 50
        grid = P * np.linspace(0.99, 1.01, min(n, 20000))
        res = model.power(grid, durs / 24, objective="snr")
        k = int(np.argmax(res.power))
        cand = (float(res.depth_snr[k]), float(res.period[k]), float(res.transit_time[k]), float(res.duration[k]),
                float(res.depth[k]), s, model)
        if best is None or cand[0] > best[0]:
            best = cand
    snr, P, t0, dur, depth, sde_block, model = best
    n_blocks = len({j for q, s, j in peaks if s >= 6 and min(abs(q / P - 1), abs(q / (2 * P) - 1), abs(2 * q / P - 1)) < 0.01})
    st = model.compute_stats(P, dur, t0)
    ntr = int(np.sum(np.asarray(st["per_transit_count"]) > 0))
    odd, even = st["depth_odd"], st["depth_even"]
    return dict(period=P, t0=t0, dur_h=dur * 24, depth=depth, snr=snr, sde=sde_block,
                n_blocks=len(blocks), n_blocks_detected=n_blocks, n_transits_with_data=ntr,
                depth_odd=float(odd[0]), depth_odd_err=float(odd[1]),
                depth_even=float(even[0]), depth_even_err=float(even[1]),
                depth_half=float(st["depth_half"][0]), depth_half_err=float(st["depth_half"][1]),
                depth_phased=float(st["depth_phased"][0]), depth_phased_err=float(st["depth_phased"][1]),
                harmonic_delta_loglike=float(st["harmonic_delta_log_likelihood"]))


def max_duration_h(rad, mass, P=40.0):
    """1.5x the central-transit duration at period P for this star (hours), clipped to 2.5-13 h."""
    if not (np.isfinite(rad) and rad > 0):
        return None
    m = mass if np.isfinite(mass) and mass > 0 else rad
    a_over_r = (6.674e-11 * m * 1.989e30 * (P * 86400) ** 2 / (4 * np.pi ** 2)) ** (1 / 3) / (rad * 6.957e8)
    return float(np.clip(1.5 * 24 * P / (np.pi * a_over_r), 2.5, 13.0))


def search(tic: int, force: bool = False, rad=np.nan, mass=np.nan) -> dict | None:
    out = OUT_DIR / f"{tic}.json"
    if out.exists() and not force:
        old = json.loads(out.read_text())
        if old.get("version", 1) >= VERSION:
            return old
    res = search_lc(lightcurves.load(tic), tic, max_dur_h=max_duration_h(rad, mass))
    res["version"] = VERSION
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res))
    return res


def search_lc(lc: dict, tic: int = 0, do_bls: bool = True, max_dur_h=None) -> dict:
    t, f = lc["t"].astype(float), lc["f"].astype(float)
    flat, edge = detrend(t, f)
    ok = np.isfinite(flat) & ~edge
    t, flat, sector = t[ok], flat[ok], lc["sector"][ok]
    r = flat - 1
    # per-sector robust noise; clip upward outliers (flares, cosmic rays)
    sig = np.empty_like(r)
    for s in np.unique(sector):
        m = sector == s
        sig[m] = robust_std(r[m])
    keep = (r < 5 * sig) & np.isfinite(sig) & (sig > 0)
    t, r, sig, sector = t[keep], r[keep], sig[keep], sector[keep]
    sig_loc = local_sigma(t, r)
    sig_loc = np.where(np.isfinite(sig_loc) & (sig_loc > 0), np.maximum(sig_loc, 0.8 * sig), sig)
    cad = np.empty_like(t)
    for s_ in np.unique(sector):
        m = sector == s_
        cad[m] = np.median(np.diff(t[m])) if m.sum() > 1 else 1 / 48
    res = dict(tic=int(tic), n_points=int(len(t)), n_sectors=int(len(np.unique(sector))),
               baseline_d=float(t[-1] - t[0]), cdpp_1h_ppm=float(np.median(sig * np.sqrt(cad * 24)) * 1e6),
               singles=single_events(t, r, sig_loc, cad))
    if do_bls:
        try:
            res["bls"] = bls(t, r, sig, max_dur_h)
        except Exception as e:  # noqa: BLE001
            res["bls"] = None
            res["bls_error"] = str(e)
    return res
