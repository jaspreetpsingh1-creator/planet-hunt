"""Write the tracker's data files (data/processed/dashboard/*.json).

funnel.json      selection funnel from all TESS-SPOC stars to new candidates
run.json         search progress
candidates.json  signals that passed vetting, with the catalog cross-check
flags.json       why the other strong signals were rejected
log.json         a hand-kept log (data/processed/log.csv: time,note)

Run: python -m planethunt.report
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import search
from .vet import CANDS, SIGNALS

OUT = Path("data/processed/dashboard")
LOG = Path("data/processed/log.csv")
RUN = Path("data/processed/run_status.json")
COUNTS = Path("data/processed/target_counts.json")


def _rows(df):
    df = df.replace([np.inf, -np.inf], np.nan).astype(object).where(df.notna(), None)
    return df.to_dict(orient="records")


def main(argv=None):
    OUT.mkdir(parents=True, exist_ok=True)
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    counts = json.loads(COUNTS.read_text()) if COUNTS.exists() else {}
    run = json.loads(RUN.read_text()) if RUN.exists() else {}
    sig = pd.read_csv(SIGNALS) if SIGNALS.exists() else pd.DataFrame()
    cand = pd.read_csv(CANDS) if CANDS.exists() else pd.DataFrame()
    n_searched = len(list(search.OUT_DIR.glob("*.json")))
    passed = cand[cand["vet_status"] == "pass"] if len(cand) else cand
    novel = passed[passed["novelty"].fillna("") == "not found in catalogs"] if "novelty" in passed else passed.iloc[0:0]
    funnel = [
        dict(step="Stars with TESS-SPOC full-frame light curves", count=counts.get("all_spoc")),
        dict(step="Within 12° of an ecliptic pole, 12+ sectors", count=counts.get("near_poles")),
        dict(step="Not already a TOI, CTOI, planet host or TESS EB", count=counts.get("not_known")),
        dict(step="Dwarf stars where a small planet is detectable", count=counts.get("targets")),
        dict(step="Searched so far", count=n_searched),
        dict(step="Strong signals (S/N >= 9 singles, SDE >= 9 periodic)", count=int(sig["pass_stage_a"].sum()) if len(sig) else 0),
        dict(step="Passed light-curve vetting", count=len(passed)),
        dict(step="Not found in any catalog", count=len(novel)),
    ]
    (OUT / "funnel.json").write_text(json.dumps(funnel))
    targets = run.get("targets") or counts.get("targets") or 0
    rate = run.get("rate_per_hour") or 0
    run_row = dict(targets=targets, searched=n_searched, failed=run.get("failed", 0), rate_per_hour=rate,
                   eta_hours=round((targets - n_searched) / rate, 1) if rate else None,
                   run_updated=run.get("updated"), report_updated=now)
    (OUT / "run.json").write_text(json.dumps([run_row]))
    keep = ["tic", "kind", "novelty", "snr", "period", "t0", "dur_h", "depth", "rp_re", "Tmag", "Teff", "rad",
            "nsec", "known_nearby", "hand_check", "vsx", "simbad", "blend_possible", "plot_url"]
    if len(passed):
        p = passed.copy()
        p["depth"] = (p["depth"] * 1e6).round(0)
        p["tic"] = p["tic"].astype(int).astype(str)
        p = p[[c for c in keep if c in p]]
        (OUT / "candidates.json").write_text(json.dumps(_rows(p)))
    else:
        (OUT / "candidates.json").write_text("[]")
    if len(cand):
        fl = cand.loc[cand["vet_status"] == "flagged", "flags"].fillna("").str.split("; ").explode()
        fl = fl[fl != ""].value_counts().rename_axis("reason").reset_index(name="signals")
        (OUT / "flags.json").write_text(json.dumps(_rows(fl)))
    else:
        (OUT / "flags.json").write_text("[]")
    sens = Path("candidates/sensitivity.csv")
    if sens.exists():
        sd = pd.read_csv(sens).rename(columns={"mean": "recovered_frac", "size": "n_injected", "rp_bin": "radius_re"})
        (OUT / "sensitivity.json").write_text(json.dumps(_rows(sd)))
    log = pd.read_csv(LOG) if LOG.exists() else pd.DataFrame(columns=["time", "note"])
    (OUT / "log.json").write_text(json.dumps(_rows(log.iloc[::-1])))
    bundle = {}
    for name in ("run", "funnel", "candidates", "flags", "log", "sensitivity"):
        f = OUT / f"{name}.json"
        bundle[name] = json.loads(f.read_text()) if f.exists() else []
    bundle["generated"] = now
    (OUT / "tracker.json").write_text(json.dumps(bundle))
    print(json.dumps(funnel, indent=0))
    print(run_row)


if __name__ == "__main__":
    sys.exit(main())
