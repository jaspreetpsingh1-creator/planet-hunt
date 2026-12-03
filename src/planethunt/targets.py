"""Choose stars to search.

Uses the TESS-SPOC FFI per-sector target lists (MAST HLSP) to count how many
sectors each star has, keeps stars near the ecliptic poles (long baselines,
best for long-period and single-transit searches), drops anything already in
the TOI/CTOI/confirmed/EB catalogs, then pulls TIC stellar parameters and keeps
dwarf stars where a planet transit is detectable.

Run: python -m planethunt.targets [--min-sectors 12] [--max-beta-dist 12]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord, GeocentricTrueEcliptic
import astropy.units as u

from . import catalogs

LISTS = Path("data/raw/target_lists")
LIST_URL = "https://archive.stsci.edu/hlsps/tess-spoc/target_lists/{}"
OUT = Path("data/processed/targets.csv")
TIC_CACHE = Path("data/raw/tic_params.csv")


def sector_counts() -> pd.DataFrame:
    frames = []
    for f in sorted(LISTS.glob("s*.csv")):
        sec = int(f.stem[1:])
        if sec > 200:  # odd extra list (s1751), not a sector
            continue
        d = pd.read_csv(f, comment="#", header=None, names=["tic", "ra", "dec"],
                        dtype={"tic": np.int64, "ra": float, "dec": float})
        d["sector"] = sec
        frames.append(d)
    a = pd.concat(frames, ignore_index=True)
    g = a.groupby("tic").agg(ra=("ra", "first"), dec=("dec", "first"), nsec=("sector", "nunique"),
                             sectors=("sector", lambda s: ",".join(map(str, sorted(set(s))))))
    return g.reset_index()


def tic_params(ids: list[int]) -> pd.DataFrame:
    from astroquery.mast import Catalogs
    have = pd.read_csv(TIC_CACHE) if TIC_CACHE.exists() else pd.DataFrame(columns=["ID"])
    todo = sorted(set(ids) - set(have["ID"].astype(np.int64)))
    cols = ["ID", "Tmag", "Teff", "rad", "mass", "logg", "contratio", "lumclass", "d", "GAIAmag", "Vmag"]
    for i in range(0, len(todo), 1000):
        chunk = todo[i:i + 1000]
        for attempt in range(4):
            try:
                r = Catalogs.query_criteria(catalog="Tic", ID=chunk).to_pandas()[cols]
                break
            except Exception as e:  # noqa: BLE001 - network flakiness
                print("retry", attempt, e)
        else:
            raise RuntimeError("TIC query failed")
        have = pd.concat([have, r], ignore_index=True)
        have.to_csv(TIC_CACHE, index=False)
        print(f"TIC {min(i + 1000, len(todo))}/{len(todo)}", flush=True)
    have["ID"] = have["ID"].astype(np.int64)
    return have[have["ID"].isin(ids)]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-sectors", type=int, default=12)
    ap.add_argument("--max-beta-dist", type=float, default=12.0, help="deg from an ecliptic pole")
    ap.add_argument("--tmag-max", type=float, default=13.5)
    ap.add_argument("--tmag-min", type=float, default=7.0, help="brighter stars saturate in the FFIs")
    a = ap.parse_args(argv)

    g = sector_counts()
    print("stars in TESS-SPOC lists:", len(g))
    ecl = SkyCoord(g["ra"].values * u.deg, g["dec"].values * u.deg).transform_to(GeocentricTrueEcliptic())
    g["elat"] = ecl.lat.deg
    g = g[(90 - g["elat"].abs() <= a.max_beta_dist) & (g["nsec"] >= a.min_sectors)].copy()
    print("near poles with >=", a.min_sectors, "sectors:", len(g))

    known = catalogs.known_tics()
    for k, s in known.items():
        g[f"in_{k}"] = g["tic"].isin(s)
    g["known"] = g[[f"in_{k}" for k in known]].any(axis=1)
    print("already in TOI/CTOI/confirmed/EB:", int(g["known"].sum()))
    g = g[~g["known"]]

    p = tic_params(g["tic"].tolist()).rename(columns={"ID": "tic"})
    g = g.merge(p, on="tic", how="left")
    keep = ((g["Tmag"] <= a.tmag_max) & (g["Tmag"] >= a.tmag_min) & g["Teff"].between(3000, 6800) & g["rad"].between(0.15, 1.8)
            & (g["logg"] >= 4.0) & (g["contratio"].fillna(0) < 0.5) & (g["lumclass"] == "DWARF"))
    g = g[keep].copy()
    # rough detectability: depth of a 2.5 R_earth planet over a crude FFI noise model
    depth = (2.5 * 0.009158 / g["rad"]) ** 2
    noise_1h = 60e-6 * 10 ** (0.2 * (g["Tmag"] - 10)) * np.sqrt(1 + g["contratio"].fillna(0))
    g["snr_2p5re_4h"] = depth / (noise_1h / 2.0)
    g = g.sort_values("snr_2p5re_4h", ascending=False)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    g.to_csv(OUT, index=False)
    print("targets:", len(g), "->", OUT)
    print(g[["tic", "Tmag", "Teff", "rad", "nsec", "snr_2p5re_4h"]].head(10).to_string(index=False))


if __name__ == "__main__":
    sys.exit(main())
