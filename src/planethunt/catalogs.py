"""Download the reference catalogs used to decide whether a signal is already known.

- ExoFOP TOI list (all TESS Objects of Interest, incl. false positives)
- ExoFOP CTOI list (community candidates)
- NASA Exoplanet Archive confirmed planets (pscomppars)
- TESS eclipsing-binary catalog (Prsa et al. 2022, VizieR J/ApJS/258/16)

Run: python -m planethunt.catalogs [--force]
"""
from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

import pandas as pd
import requests

RAW = Path("data/raw/catalogs")
TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"
CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv"
PS_URL = ("https://exoplanetarchive.ipac.caltech.edu/TAP/sync?format=csv&query="
          "select+pl_name,hostname,tic_id,ra,dec,pl_orbper,pl_tranmid,pl_trandep,pl_rade,disc_facility"
          "+from+pscomppars")
EB_VIZIER = "J/ApJS/258/16/tess-ebs"
VIZIER_SERVER = "vizier.cfa.harvard.edu"  # the unistra mirror 404s through our proxy


def _get(url: str, dest: Path, force: bool) -> pd.DataFrame:
    if dest.exists() and not force:
        return pd.read_csv(dest, low_memory=False)
    r = requests.get(url, timeout=300)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text), low_memory=False)
    df.to_csv(dest, index=False)
    return df


def tess_ebs(force: bool = False) -> pd.DataFrame:
    dest = RAW / "tess_ebs.csv"
    if dest.exists() and not force:
        return pd.read_csv(dest)
    from astroquery.vizier import Vizier
    v = Vizier(row_limit=-1, columns=["**"])
    v.VIZIER_SERVER = VIZIER_SERVER
    t = v.get_catalogs(EB_VIZIER)[0]
    df = t.to_pandas()
    df.to_csv(dest, index=False)
    return df


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(RAW / f"{name}.csv", low_memory=False)


def tic_of(series: pd.Series) -> pd.Series:
    """Extract integer TIC id from strings like 'TIC 12345' or numbers."""
    s = series.astype(str).str.extract(r"(\d+)")[0]
    return pd.to_numeric(s, errors="coerce").astype("Int64")


def known_tics() -> dict[str, set[int]]:
    """TIC ids already covered by each catalog."""
    out = {}
    toi = load("toi")
    out["toi"] = set(tic_of(toi["TIC ID"]).dropna().astype(int))
    ctoi = load("ctoi")
    col = "TIC ID" if "TIC ID" in ctoi else ctoi.columns[0]
    out["ctoi"] = set(tic_of(ctoi[col]).dropna().astype(int))
    ps = load("confirmed")
    out["confirmed"] = set(tic_of(ps["tic_id"]).dropna().astype(int))
    eb = load("tess_ebs")
    out["tess_eb"] = set(tic_of(eb["TIC"]).dropna().astype(int))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in [("toi", TOI_URL), ("ctoi", CTOI_URL), ("confirmed", PS_URL)]:
        df = _get(url, RAW / f"{name}.csv", a.force)
        print(f"{name}: {len(df)} rows")
    eb = tess_ebs(a.force)
    print(f"tess_ebs: {len(eb)} rows")
    k = known_tics()
    print({key: len(v) for key, v in k.items()})


if __name__ == "__main__":
    sys.exit(main())
