"""Fetch + search targets in priority order, in parallel, resumable.

Run: python -m planethunt.run [--max N] [--workers 4] [--hours H]
Progress: data/processed/run_status.json; per-star results in data/processed/search/.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

from . import lightcurves, search

TARGETS = Path("data/processed/targets.csv")
STATUS = Path("data/processed/run_status.json")
FAILED = Path("data/processed/failed.csv")


KEEP_LC_PER_BAND = 300  # keep this many light curves unconditionally, for injection tests


def interesting(res: dict) -> bool:
    """Could vetting need this star's light curve? (looser than the vetting thresholds)"""
    if any(e.get("snr", 0) >= 8.0 for e in res.get("singles", [])):
        return True
    b = res.get("bls") or {}
    return b.get("sde", 0) >= 7.5 and b.get("snr", 0) >= 8.0


def prune(tic: int, res: dict) -> None:
    """Disk is limited: drop the compact light curve unless vetting or injections may need it."""
    if interesting(res) or tic % 100 < 2:  # ~2% kept at random for injection tests
        return
    p = lightcurves.LC_DIR / f"{tic}.npz"
    if p.exists():
        p.unlink()


def work(tic: int, sectors: str, rad: float = float("nan"), mass: float = float("nan")) -> tuple[int, str]:
    try:
        secs = [int(s) for s in str(sectors).split(",")]
        if lightcurves.fetch(tic, secs) is None:
            return tic, "no data"
        res = search.search(tic, rad=rad, mass=mass)
        prune(tic, res)
        return tic, "ok"
    except Exception as e:  # noqa: BLE001
        return tic, f"error: {e!r} {traceback.format_exc(limit=2)[-300:]}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=None)
    ap.add_argument("--targets", default=str(TARGETS),
                    help="target table (default: the full list); e.g. candidates/local_shard.csv on a second computer")
    ap.add_argument("--skip", default=None,
                    help="CSV with a tic column: targets being searched elsewhere (on another computer)")
    ap.add_argument("--reverse", action="store_true",
                    help="work from the end of the list (to share a list with a computer working from the start)")
    a = ap.parse_args(argv)
    tg = pd.read_csv(a.targets)
    if a.max:
        tg = tg.head(a.max)
    if a.skip and Path(a.skip).exists():
        tg = tg[~tg["tic"].isin(set(pd.read_csv(a.skip)["tic"]))]
    done = set()
    if search.OUT_DIR.exists():
        for p in search.OUT_DIR.glob("*.json"):
            if json.loads(p.read_text()).get("version", 1) >= search.VERSION:
                done.add(int(p.stem))
    failed = set(pd.read_csv(FAILED)["tic"]) if FAILED.exists() else set()
    todo = tg[~tg["tic"].isin(done | failed)]
    if a.reverse:
        todo = todo.iloc[::-1]
    print(f"targets {len(tg)}, done {len(done)}, failed {len(failed)}, todo {len(todo)}", flush=True)
    t0 = time.time()
    n_ok = n_fail = 0
    fails = []
    stop = t0 + a.hours * 3600 if a.hours else None
    with ProcessPoolExecutor(a.workers) as ex:
        it = iter(todo[["tic", "sectors", "rad", "mass"]].itertuples(index=False))
        running = set()
        for _ in range(a.workers * 2):
            r = next(it, None)
            if r is not None:
                running.add(ex.submit(work, int(r.tic), r.sectors, float(r.rad), float(r.mass)))
        while running:
            fut = next(as_completed(running))
            running.remove(fut)
            tic, st = fut.result()
            if st == "ok":
                n_ok += 1
            else:
                n_fail += 1
                fails.append({"tic": tic, "reason": st[:300]})
                pd.DataFrame(fails).to_csv(FAILED, mode="a", header=not FAILED.exists(), index=False)
                fails = []
            if not stop or time.time() < stop:
                r = next(it, None)
                if r is not None:
                    running.add(ex.submit(work, int(r.tic), r.sectors, float(r.rad), float(r.mass)))
            el = time.time() - t0
            STATUS.write_text(json.dumps(dict(
                targets=len(tg), searched=len(done) + n_ok, failed=len(failed) + n_fail,
                rate_per_hour=round(3600 * (n_ok + n_fail) / max(el, 1), 1),
                updated=time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))))
            if (n_ok + n_fail) % 25 == 0:
                print(STATUS.read_text(), flush=True)
    print("finished", STATUS.read_text(), flush=True)


if __name__ == "__main__":
    sys.exit(main())
