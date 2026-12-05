"""Search a block of targets on a second computer and send the results back to the cloud run.

The cloud run skips every star in candidates/local_shard.csv; this script searches them here.
Only the small per-star search results (data/processed/search/<tic>.json) are sent back, on the
git branch `local-results`; the cloud re-downloads light curves for the few stars that need vetting.
Stars not finished here are picked up by the cloud at the end, so it is safe to stop at any time.

From the repository root (Windows, macOS or Linux, Python 3.11+):
    python -m pip install -r requirements.txt
    python scripts/local_worker.py run [--workers 8] [--hours H] [--push-every 5]
        searches the shard and pushes results automatically every 5 minutes, plus once more at the end
        (also when stopped with Ctrl+C)
    python scripts/local_worker.py push        # send results by hand (optional)
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
SHARD = ROOT / "candidates" / "local_shard.csv"
SEARCH = ROOT / "data" / "processed" / "search"
OUT = ROOT / "local_results" / "search"
BRANCH = "local-results"


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, check=check, text=True, capture_output=True)


def run(workers: int, hours: float | None, push_every: float) -> None:
    import os
    import threading
    os.chdir(ROOT)  # the pipeline uses paths relative to the repository root
    from planethunt import run as runner
    args = ["--targets", str(SHARD), "--workers", str(workers)]
    if hours:
        args += ["--hours", str(hours)]
    stop = threading.Event()

    def safe_push():
        try:
            push()
        except Exception as e:  # noqa: BLE001  (network hiccup etc.: keep searching, try again next time)
            print(f"push failed, will retry: {e}", flush=True)

    def pusher():
        while not stop.wait(push_every * 60):
            safe_push()

    t = None
    if push_every > 0:
        print(f"results will be pushed automatically every {push_every:g} min", flush=True)
        t = threading.Thread(target=pusher, daemon=True)
        t.start()
    try:
        runner.main(args)
    finally:
        stop.set()
        if t:
            t.join(timeout=120)
        if push_every > 0:
            print("final push...", flush=True)
            safe_push()


def push() -> None:
    import pandas as pd
    tics = set(pd.read_csv(SHARD)["tic"].astype(int))
    files = [p for p in SEARCH.glob("*.json") if p.stem.isdigit() and int(p.stem) in tics]
    print(f"{len(files)} of {len(tics)} shard stars searched so far")
    if not files:
        return
    start = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    git("fetch", "origin", BRANCH, check=False)
    have_remote = git("rev-parse", "--verify", f"origin/{BRANCH}", check=False).returncode == 0
    # build the commit on the results branch without touching the main working tree
    wt = ROOT / ".local_results_wt"
    if wt.exists():
        git("worktree", "remove", "--force", str(wt), check=False)
        shutil.rmtree(wt, ignore_errors=True)
    if have_remote:
        git("worktree", "add", "-B", BRANCH, str(wt), f"origin/{BRANCH}")
    else:
        git("worktree", "add", "--detach", str(wt), "HEAD")
        subprocess.run(["git", "checkout", "--orphan", BRANCH], cwd=wt, check=True, capture_output=True)
        subprocess.run(["git", "rm", "-rf", "--quiet", "."], cwd=wt, check=False, capture_output=True)
    dest = wt / "local_results" / "search"
    dest.mkdir(parents=True, exist_ok=True)
    for p in files:
        shutil.copy2(p, dest / p.name)
    subprocess.run(["git", "add", "local_results"], cwd=wt, check=True)
    msg = f"Local search results: {len(files)} of {len(tics)} shard stars"
    c = subprocess.run(["git", "-c", "user.name=Jas", "-c", "user.email=noreply@anthropic.com",
                        "commit", "-q", "-m", msg], cwd=wt, capture_output=True, text=True)
    if c.returncode != 0 and "nothing to commit" in (c.stdout + c.stderr):
        print("nothing new to send")
    else:
        subprocess.run(["git", "push", "-q", "-u", "origin", BRANCH], cwd=wt, check=True)
        print(f"pushed to branch {BRANCH}: {msg}")
    git("worktree", "remove", "--force", str(wt), check=False)
    print(f"(still on branch {start})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--workers", type=int, default=8)
    r.add_argument("--hours", type=float, default=None)
    r.add_argument("--push-every", type=float, default=5.0,
                   help="minutes between automatic pushes of results (0 = off; default 5)")
    sub.add_parser("push")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.workers, a.hours, a.push_every)
    else:
        push()
