"""Turn per-star search results into vetted candidates.

Stage A (population): collect single events and BLS peaks from every searched
star; flag epochs where many stars dip at once (spacecraft systematics) and BLS
periods shared by many stars.
Stage B (per signal, from the light curve): centroid shift, background jump,
momentum-dump proximity, odd/even and secondary checks, individual-transit
consistency, planet radius from TIC stellar radius.

Run: python -m planethunt.vet
Writes data/processed/signals.csv and candidates/candidates.csv
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import poisson

from . import lightcurves, search

CEN_STEP_MAX = 10.0  # known pointing jumps score 11.5, 18.7; single candidates <= 4.7 (2026-12-04)
VET_CACHE = Path("data/processed/vet_cache.json")


def TARGET_SECTORS(_c={}):
    """tic -> comma-separated sector list, from the target table (cached)."""
    if not _c:
        t = pd.read_csv("data/processed/targets.csv", usecols=["tic", "sectors"])
        _c.update(zip(t["tic"].astype(int), t["sectors"]))
    return _c

TARGETS = Path("data/processed/targets.csv")
SIGNALS = Path("data/processed/signals.csv")
CANDS = Path("candidates/candidates.csv")
RSUN_RE = 109.2
G = 6.674e-11
MSUN, RSUN = 1.989e30, 6.957e8

# thresholds
SINGLE_SNR = 9.0
BLS_SDE = 9.0
BLS_SNR = 10.0
MAX_RP_RE = 25.0


def collect():
    rows_s, rows_b = [], []
    for p in search.OUT_DIR.glob("*.json"):
        r = json.loads(p.read_text())
        for e in r.get("singles", []):
            rows_s.append(dict(tic=r["tic"], kind="single", **e, cdpp_1h_ppm=r["cdpp_1h_ppm"],
                               n_sectors=r["n_sectors"], baseline_d=r["baseline_d"]))
        b = r.get("bls")
        if b:
            rows_b.append(dict(tic=r["tic"], kind="periodic", **b, cdpp_1h_ppm=r["cdpp_1h_ppm"],
                               n_sectors=r["n_sectors"], baseline_d=r["baseline_d"]))
    return pd.DataFrame(rows_s), pd.DataFrame(rows_b)


def epoch_crowding(s: pd.DataFrame, win=0.15, ref=10.0):
    """For each single event, how many other stars dip within +-win d, vs a local Poisson rate."""
    if s.empty:
        return s
    t = np.sort(s["t0"].values)
    tic_at = s.sort_values("t0")["tic"].values
    n_near = np.empty(len(s), int)
    p_val = np.empty(len(s))
    for i, (t0, tic) in enumerate(zip(s["t0"].values, s["tic"].values)):
        lo, hi = np.searchsorted(t, [t0 - win, t0 + win])
        n = len(set(tic_at[lo:hi]) - {tic})
        rlo, rhi = np.searchsorted(t, [t0 - ref, t0 + ref])
        rate = max((rhi - rlo - 1), 1) / (2 * ref) * (2 * win)
        n_near[i] = n
        p_val[i] = poisson.sf(n - 1, rate) if n > 0 else 1.0
    s = s.copy()
    s["n_other_stars_same_time"] = n_near
    s["p_crowd"] = p_val
    s["systematic_epoch"] = (p_val < 1e-3) & (n_near >= 3)
    return s


def period_crowding(b: pd.DataFrame, tg: pd.DataFrame, tol=0.003, near_deg=0.2):
    """Periods shared by stars close on the sky (one variable blending into its neighbours)
    or by a large share of all stars (spacecraft systematics)."""
    if b.empty:
        return b
    b = b.merge(tg[["tic", "ra", "dec"]], on="tic", how="left")
    lp = np.log(b["period"].values)
    ra, dec = np.radians(b["ra"].values), np.radians(b["dec"].values)
    n_all = np.empty(len(b), int)
    n_near = np.empty(len(b), int)
    for i, x in enumerate(lp):
        same = np.abs(lp - x) < tol
        same[i] = False
        n_all[i] = same.sum()
        cosd = np.sin(dec[i]) * np.sin(dec) + np.cos(dec[i]) * np.cos(dec) * np.cos(ra - ra[i])
        sep = np.degrees(np.arccos(np.clip(cosd, -1, 1)))
        n_near[i] = (same & (sep < near_deg)).sum()
    b = b.drop(columns=["ra", "dec"])
    b["n_stars_same_period"] = n_all
    b["n_nearby_same_period"] = n_near
    b["systematic_period"] = n_all >= max(5, 0.01 * len(b))
    return b


def implied_period_d(dur_h, rad, mass):
    D = dur_h * 3600
    mass = np.where(np.isfinite(mass) & (mass > 0), mass, rad)
    R, M = rad * RSUN, mass * MSUN
    return D ** 3 * np.pi * G * M / (4 * R ** 3) / 86400


def centroid_step(t, lc, t0, dur, half=0.15, span=1.5):
    """Largest step (median 0.15 d after minus before) in either raw centroid within dur/2+0.1 d of t0,
    in units of the robust scatter of the same statistic elsewhere within +-1.5 d."""
    near = np.where(np.abs(t - t0) < span)[0]
    if len(near) < 40:
        return np.nan
    best = 0.0
    for col in ("c1", "c2"):
        c = lc[col].astype(float)[near]
        tt = t[near]
        ok = np.isfinite(c)
        tt, c = tt[ok], c[ok]
        steps, where = [], []
        for k in range(len(tt)):
            b = c[(tt >= tt[k] - half) & (tt < tt[k])]
            a = c[(tt > tt[k]) & (tt <= tt[k] + half)]
            if len(b) >= 4 and len(a) >= 4:
                steps.append(np.median(a) - np.median(b)); where.append(tt[k])
        if len(steps) < 20:
            continue
        steps, where = np.array(steps), np.array(where)
        win = np.abs(where - t0) < dur / 2 + 0.1
        rest = steps[~win]
        if not win.any() or len(rest) < 10:
            continue
        s = 1.4826 * np.median(np.abs(rest - np.median(rest)))
        if s > 0:
            best = max(best, float(np.max(np.abs(steps[win] - np.median(rest))) / s))
    return best


def lc_checks(row, lc, flat_cache={}):
    """Centroid, background, dump and per-transit checks around a signal."""
    tic = int(row["tic"])
    if tic not in flat_cache:
        flat_cache.clear()
        t = lc["t"].astype(float)
        flat, edge = search.detrend(t, lc["f"].astype(float))
        cen = {}
        for col in ("c1", "c2"):
            cv = lc[col].astype(float)
            off = np.nanmedian(cv) + 1000.0  # keep the ratio detrend well away from zero
            ct, _ = search.detrend(t, cv + off)
            cen[col] = (ct - 1) * off  # centroid with slow drifts and sector offsets removed (px)
        flat_cache[tic] = (t, flat, edge, cen)
    t, flat, edge, cen = flat_cache[tic]
    dur = row["dur_h"] / 24
    if row["kind"] == "periodic":
        P, t0 = row["period"], row["t0"]
        n0, n1 = np.floor((t.min() - t0) / P), np.ceil((t.max() - t0) / P)
        epochs = t0 + P * np.arange(n0, n1 + 1)
    else:
        epochs = np.array([row["t0"]])
    out = dict(cen_shift_sigma=np.nan, cen_offset_px=np.nan, bkg_jump_sigma=np.nan, near_dump=False,
               near_edge=False, n_transits_seen=0, max_single_frac=np.nan, bkg_ratio=np.nan,
               n_in_lc=0, frac_low=np.nan)
    gapflag = search.near_gap(t, pad=search.EDGE_PAD_D)
    bkg_all = lc["bkg"].astype(float)
    bkg_med = np.nanmedian(bkg_all)
    bratio = []
    in_m = np.zeros(len(t), bool)
    oot_m = np.zeros(len(t), bool)
    depths = []
    n_edge = n_dump = 0
    for ep in epochs:
        i_in = np.abs(t - ep) < dur / 2
        i_oot = (np.abs(t - ep) > dur) & (np.abs(t - ep) < dur + max(dur, 0.25))
        if i_in.sum() < 2 or i_oot.sum() < 4:
            continue
        in_m |= i_in
        oot_m |= i_oot
        depths.append(np.nanmedian(flat[i_oot]) - np.nanmedian(flat[i_in]))
        if edge[np.abs(t - ep) < dur].any() or gapflag[np.abs(t - ep) < dur].any():
            n_edge += 1
        wide = np.abs(t - ep) < dur / 2 + 0.5
        if wide.any() and bkg_med > 0:
            bratio.append(np.nanmax(bkg_all[wide]) / bkg_med)
        # single dips: pointing drifts before a momentum dump can fake a dip up to ~0.3 d away
        dump_win = dur / 2 + (0.3 if row["kind"] == "single" else 0.05)
        if len(lc["dumps"]) and np.min(np.abs(lc["dumps"] - ep)) < dump_win:
            n_dump += 1
    out["n_transits_seen"] = len(depths)
    if row["kind"] == "single":
        # local variability: scatter of duration-long bins within +-2 d, excluding the dip itself
        ok = np.isfinite(flat) & ~edge
        w = ok & (np.abs(t - row["t0"]) < 2.0) & (np.abs(t - row["t0"]) > dur)
        if w.sum() > 30:
            b = np.floor((t[w] - row["t0"]) / dur)
            meds = np.array([np.median(flat[w][b == k]) for k in np.unique(b) if (b == k).sum() >= 3])
            if len(meds) >= 6:
                out["local_var"] = float(1.4826 * np.median(np.abs(meds - np.median(meds))))
        # scattered light switching on/off during the dip
        wd = np.isfinite(bkg_all) & (np.abs(t - row["t0"]) < dur)
        if wd.sum() > 5 and bkg_med > 0:
            out["bkg_change"] = float((np.nanmax(bkg_all[wd]) - np.nanmin(bkg_all[wd])) / bkg_med)
        # moving objects (asteroids) crossing the aperture make a bump next to a dip
        near = ok & (np.abs(t - row["t0"]) < 1.0) & (np.abs(t - row["t0"]) > dur / 2)
        if near.sum() > 10:
            bump = pd.Series(flat[near]).rolling(5, center=True, min_periods=3).median().max() - 1
            out["bump_ratio"] = float(bump / row["depth"]) if row["depth"] > 0 else np.nan
        # pointing jumps: an abrupt, lasting centroid step at the dip (a transit's shift goes away again)
        out["cen_step_sigma"] = centroid_step(t, lc, row["t0"], dur)
    if row["kind"] == "periodic":
        # out-of-transit flatness of the fold: a transit is a box, variability is a wave
        ph = ((t - row["t0"]) / row["period"] + 0.5) % 1 - 0.5
        x = ph * row["period"]
        ok = np.isfinite(flat) & ~edge
        w = ok & (np.abs(x) > dur) & (np.abs(x) < min(6 * dur, row["period"] / 2))
        if w.sum() > 50:
            bins = np.arange(-min(6 * dur, row["period"] / 2), min(6 * dur, row["period"] / 2) + dur / 2, dur / 2)
            idx = np.digitize(x[w], bins)
            ks = [k for k in np.unique(idx) if (idx == k).sum() >= 10]
            med = np.array([np.median(flat[w][idx == k]) for k in ks])
            # per observing block: is the transit seen at this period in each block on its own?
            ok2 = np.isfinite(flat) & ~edge
            n_sig = n_blk = 0
            for blk in search.segments(t, gap=30.0):
                bm = np.zeros(len(t), bool)
                bm[blk] = True
                i_ = bm & ok2 & (np.abs(x) < dur / 2)
                o_ = bm & ok2 & (np.abs(x) > dur) & (np.abs(x) < 3 * dur)
                if i_.sum() >= 3 and o_.sum() >= 10:
                    n_blk += 1
                    d_ = np.median(flat[o_]) - np.mean(flat[i_])
                    e_ = 1.4826 * np.median(np.abs(flat[o_] - np.median(flat[o_]))) / np.sqrt(i_.sum())
                    n_sig += bool(e_ > 0 and d_ / e_ >= 3)
            out["blocks_with_data"] = n_blk
            out["blocks_3sigma"] = n_sig
            # secondary eclipse anywhere in phase 0.15-0.85 (eccentric orbits put it away from 0.5)
            phs = ((t - row["t0"]) / row["period"]) % 1
            okp = np.isfinite(flat) & ~edge
            base = np.median(flat[okp & (np.abs(x) > 2 * dur)])
            sd = search.robust_std(flat[okp])
            half = 0.5 * dur / row["period"]
            best = (0.0, 0.0, np.nan)
            # bin the fold at half the transit duration, then slide a 2-bin (one-duration) window
            bw = max(half, 0.001)
            nb = int(np.ceil(1 / bw))
            fv = np.clip(flat[okp], base - 6 * sd, base + 6 * sd)
            bi = np.minimum((phs[okp] / bw).astype(int), nb - 1)
            ssum = np.bincount(bi, weights=fv, minlength=nb)
            scnt = np.bincount(bi, minlength=nb).astype(float)
            s2, c2 = ssum + np.roll(ssum, -1), scnt + np.roll(scnt, -1)
            pcen = (np.arange(nb) + 1) * bw
            sel = (pcen > 0.15) & (pcen < 0.85) & (c2 >= 10)
            if sel.any():
                d_ = base - s2[sel] / c2[sel]
                sg = d_ / (sd / np.sqrt(c2[sel]))
                k = int(np.argmax(sg))
                best = (d_[k], sg[k], pcen[sel][k])
            out["sec_scan_depth"], out["sec_scan_sigma"], out["sec_scan_phase"] = map(float, best)
            if len(med) >= 4:
                nmin = min((idx == k).sum() for k in ks)
                noise = 1.253 * search.robust_std(flat[w]) / np.sqrt(nmin)
                out["oot_amp"] = float(np.max(med) - np.min(med))
                out["oot_amp_sigma"] = float(out["oot_amp"] / noise) if noise > 0 else np.nan
    # a single dip is suspect if it touches a dump/edge; a periodic one only if most transits do
    need = 1 if len(depths) <= 1 else max(2, 0.5 * len(depths))
    out["near_edge"] = n_edge >= need
    out["near_dump"] = n_dump >= need
    out["n_in_lc"] = int(in_m.sum())
    if in_m.any() and row["depth"] > 0:
        out["frac_low"] = float(np.mean(flat[in_m] < np.nanmedian(flat[oot_m]) - row["depth"] / 2))
    if bratio:
        out["bkg_ratio"] = float(np.nanmedian(bratio))
    if not depths:
        return out
    d = np.array(depths)
    if row["kind"] == "periodic" and d.sum() > 0:
        out["max_single_frac"] = float(np.max(d) / d.sum())
    depth = float(np.nanmedian(d))
    sh = []
    for col in ("c1", "c2"):
        c = cen[col]
        ci, co = c[in_m & np.isfinite(c)], c[oot_m & np.isfinite(c)]
        rs = search.robust_std(co)
        err = rs * np.sqrt(1 / max(len(ci), 1) + 1 / max(len(co), 1))
        sh.append(((np.nanmean(ci) - np.nanmedian(co)), err))
    dx, ex = sh[0]
    dy, ey = sh[1]
    sig = np.hypot(dx / ex if ex > 0 else 0, dy / ey if ey > 0 else 0)
    out["cen_shift_sigma"] = float(sig)
    out["cen_offset_px"] = float(np.hypot(dx, dy) / depth) if depth > 0 else np.nan
    b = lc["bkg"].astype(float)
    bi, bo = b[in_m], b[oot_m]
    eb = np.nanstd(bo) / np.sqrt(max(in_m.sum(), 1))
    out["bkg_jump_sigma"] = float((np.nanmean(bi) - np.nanmean(bo)) / eb) if eb > 0 else np.nan
    return out


def main(argv=None):
    s, b = collect()
    tg = pd.read_csv(TARGETS)[["tic", "Tmag", "Teff", "rad", "mass", "logg", "contratio", "ra", "dec", "nsec"]]
    s = epoch_crowding(s)
    b = period_crowding(b, tg)
    sig = pd.concat([s, b], ignore_index=True).merge(tg, on="tic", how="left")
    sig["rp_re"] = np.sqrt(sig["depth"].clip(lower=0)) * sig["rad"] * RSUN_RE
    sig["implied_period_d"] = implied_period_d(sig["dur_h"], sig["rad"], sig["mass"])
    for c in ("systematic_epoch", "systematic_period"):
        sig[c] = sig.get(c, False)
        sig[c] = sig[c].fillna(False).astype(bool)
    # first cut (cheap)
    if "snr_median" not in sig:
        sig["snr_median"] = np.nan
    strong_single = ((sig["kind"] == "single") & (sig["snr"] >= SINGLE_SNR) & (sig["snr_median"] >= 0.75 * SINGLE_SNR)
                     & ~sig["systematic_epoch"])
    strong_bls = ((sig["kind"] == "periodic") & (sig["sde"] >= BLS_SDE) & (sig["snr"] >= BLS_SNR)
                  & ~sig["systematic_period"] & (sig["n_transits_with_data"] >= 3))
    sig["pass_stage_a"] = strong_single | strong_bls
    n_strong = sig[strong_single].groupby("tic").size()
    sig["n_strong_dips_star"] = sig["tic"].map(n_strong).fillna(0).astype(int)
    # singles that fold onto a strong BLS signal of the same star belong to it
    bl = sig[strong_bls].set_index("tic")
    for i in sig.index[strong_single]:
        tic = sig.at[i, "tic"]
        if tic in bl.index:
            r = bl.loc[tic]
            r = r.iloc[0] if isinstance(r, pd.DataFrame) else r
            ph = ((sig.at[i, "t0"] - r["t0"]) / r["period"] + 0.5) % 1 - 0.5
            if abs(ph * r["period"]) < r["dur_h"] / 24:
                sig.at[i, "pass_stage_a"] = False
                sig.at[i, "note"] = "part of periodic signal"
    # stage B on survivors
    cand = sig[sig["pass_stage_a"]].copy()
    rows = []
    # cache light-curve checks per signal; any edit to this file invalidates the cache
    import hashlib
    code_hash = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:12]
    cache = {}
    if VET_CACHE.exists():
        try:
            cache = json.loads(VET_CACHE.read_text())
        except ValueError:
            cache = {}
    if cache.get("_code") != code_hash:
        cache = {"_code": code_hash}

    def ckey(row):
        p = row.get("period")
        return f"{int(row['tic'])}|{row['kind']}|{row['t0']:.4f}|{p:.6f}" if pd.notna(p) else f"{int(row['tic'])}|{row['kind']}|{row['t0']:.4f}"

    for tic, grp in cand.groupby("tic"):
        lc = None
        for i, row in grp.iterrows():
            k = ckey(row)
            if k not in cache:
                if lc is None:
                    if not (lightcurves.LC_DIR / f"{int(tic)}.npz").exists():
                        # searched on another computer: only the search result came back, so fetch it here
                        secs = TARGET_SECTORS().get(int(tic))
                        if secs is None or lightcurves.fetch(int(tic), [int(s) for s in str(secs).split(",")]) is None:
                            continue
                    lc = lightcurves.load(int(tic))
                res = lc_checks(row, lc)
                cache[k] = {a: (None if isinstance(b, float) and not np.isfinite(b) else (b.item() if hasattr(b, "item") else b))
                            for a, b in res.items()}
            rows.append(dict(idx=i, **{a: (np.nan if b is None else b) for a, b in cache[k].items()}))
    VET_CACHE.write_text(json.dumps(cache))
    if rows:
        chk = pd.DataFrame(rows).set_index("idx")
        cand = cand.join(chk)
    flags = []
    for _, r in cand.iterrows():
        f = []
        if r.get("rp_re", 0) > MAX_RP_RE:
            f.append("too big for a planet (EB?)")
        if r.get("cen_shift_sigma", 0) > 5 and r.get("cen_offset_px", 0) > 0.5:
            f.append("centroid shift: dip likely from a star ~%.0f\" away" % (21 * r["cen_offset_px"]))
        if abs(r.get("bkg_jump_sigma", 0) or 0) > 5:
            f.append("background jump")
        if r.get("n_in_lc", 0) < 4:
            f.append("too few points in dip")
        elif (r.get("frac_low", 1) if pd.notna(r.get("frac_low", np.nan)) else 1) < 0.6:
            f.append("dip made by a few outlying points")
        if (r.get("bkg_ratio", 0) or 0) > 2:
            f.append("scattered light")
        if r.get("near_dump", False):
            f.append("at momentum dump")
        if r.get("near_edge", False):
            f.append("at data edge")
        if r["kind"] == "periodic":
            dd = abs(r["depth_odd"] - r["depth_even"])
            de = np.hypot(r["depth_odd_err"], r["depth_even_err"])
            if de > 0 and dd / de > 3:
                f.append("odd/even depth differ")
            if (r.get("sec_scan_sigma", 0) > 7 and r.get("sec_scan_depth", 0) > 0.05 * r["depth"]):
                f.append(f"secondary eclipse at phase {r.get('sec_scan_phase', np.nan):.2f}")
            if r["depth_phased_err"] > 0 and r["depth_phased"] / r["depth_phased_err"] > 3:
                f.append("secondary eclipse")
            if r.get("n_nearby_same_period", 0) >= 1:
                f.append("nearby star shows the same period (blend)")
            if (pd.notna(r.get("oot_amp", np.nan)) and r["oot_amp"] > 0.4 * r["depth"]
                    and r.get("oot_amp_sigma", 0) > 6):
                f.append("folded light curve is a wave, not a box (variability)")
            if r.get("blocks_with_data", 0) >= 2 and r.get("blocks_3sigma", 0) < 2:
                f.append("not seen in 2+ observing blocks on its own")
            if r.get("max_single_frac", 0) > 0.5:
                f.append("one transit dominates")
            dexp = 24 * r["period"] / np.pi / ((G * (r["mass"] if r["mass"] > 0 else 1) * MSUN * (r["period"] * 86400) ** 2
                                                / (4 * np.pi ** 2)) ** (1 / 3) / (r["rad"] * RSUN))
            if r["dur_h"] > 2.5 * dexp:
                f.append("too long for this star")
        else:
            if r.get("implied_period_d", 99) < 2:
                f.append("too short for a long-period transit of this star")
            lv = r.get("local_var", np.nan)
            if pd.notna(lv) and lv > 0 and r["depth"] < 4 * lv:
                f.append("dip no deeper than nearby variability")
            bc = r.get("bkg_change", np.nan)
            if pd.notna(bc) and bc > 0.25:
                f.append("background changing during dip (scattered light)")
            br = r.get("bump_ratio", np.nan)
            if pd.notna(br) and br > 1.0:
                f.append("brightening next to dip (moving object or flare)")
            cs = r.get("cen_step_sigma", np.nan)
            if pd.notna(cs) and cs > CEN_STEP_MAX:
                f.append("centroid jumps during dip (pointing jump)")
            if r.get("n_strong_dips_star", 0) >= 4:
                f.append("many dips on this star (systematics or variability)")
            if r.get("n_other_stars_same_time", 0) >= 3:
                f.append("other stars dip at same time")
        flags.append("; ".join(f))
    cand["flags"] = flags
    cand["vet_status"] = np.where(cand["flags"] == "", "pass", "flagged")
    sig.to_csv(SIGNALS, index=False)
    CANDS.parent.mkdir(exist_ok=True)
    cols = ["tic", "kind", "vet_status", "flags", "snr", "snr_median", "sde", "n_blocks", "n_blocks_detected", "period", "t0", "dur_h", "depth", "rp_re",
            "implied_period_d", "Tmag", "Teff", "rad", "ra", "dec", "nsec", "n_transits_seen",
            "cen_shift_sigma", "cen_offset_px", "bkg_jump_sigma", "bkg_ratio", "near_dump", "n_in_lc", "frac_low", "oot_amp", "oot_amp_sigma", "blocks_with_data", "blocks_3sigma", "local_var", "bump_ratio", "bkg_change", "cen_step_sigma", "sec_scan_depth", "sec_scan_sigma", "sec_scan_phase",
            "n_other_stars_same_time", "cdpp_1h_ppm"]
    cand = cand.sort_values(["vet_status", "snr"], ascending=[False, False])
    cand[[c for c in cols if c in cand]].to_csv(CANDS, index=False, float_format="%.6g")
    print(f"signals {len(sig)}  stage A {int(sig['pass_stage_a'].sum())}  pass {int((cand['vet_status'] == 'pass').sum())}")
    return cand


if __name__ == "__main__":
    main()
