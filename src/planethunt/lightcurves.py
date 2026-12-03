"""Fetch TESS-SPOC FFI light curves for a star and keep a compact copy.

FITS files are read in memory and never written to disk; per star we keep one
`data/processed/lc/<tic>.npz` with every sector binned to >= 10 min cadence:
time, flux (PDCSAP, normalised), flux_err, bkg, c1, c2 (flux-weighted centroids),
sector, plus a list of quality-flagged (momentum dump) times.
"""
from __future__ import annotations

import io
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import requests
from astropy.io import fits

LC_DIR = Path("data/processed/lc")
URL = ("https://archive.stsci.edu/hlsps/tess-spoc/s{s:04d}/target/{a}/{b}/{c}/{d}/"
       "hlsp_tess-spoc_tess_phot_{t}-s{s:04d}_tess_v1_lc.fits")
BIN_DAYS = 10.0 / 1440.0
DUMP_BITS = 32 | 1024  # reaction-wheel desaturation, impulsive outlier/momentum dump related
BAD_BITS = 1 | 2 | 4 | 8 | 16 | 32 | 128 | 1024 | 2048 | 4096 | 16384 | 65536

_session = None


def _sess():
    global _session
    if _session is None:
        _session = requests.Session()
    return _session


def url_for(tic: int, sector: int) -> str:
    t = f"{tic:016d}"
    return URL.format(s=sector, a=t[0:4], b=t[4:8], c=t[8:12], d=t[12:16], t=t)


def _download(tic: int, sector: int) -> bytes | None:
    for attempt in range(4):
        try:
            r = _sess().get(url_for(tic, sector), timeout=120)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            time.sleep(5 * (attempt + 1))
    return None


def _bin(t, cols, width):
    """Bin to `width` days; returns binned time and each column (mean)."""
    if len(t) == 0:
        return t, cols
    idx = np.floor((t - t[0]) / width).astype(np.int64)
    uniq, inv, cnt = np.unique(idx, return_inverse=True, return_counts=True)
    tb = np.bincount(inv, weights=t) / cnt
    out = [np.bincount(inv, weights=c) / cnt for c in cols]
    return tb, out, cnt


def _read(raw: bytes, sector: int):
    with fits.open(io.BytesIO(raw), memmap=False) as h:
        d = h[1].data
        hdr0 = h[0].header
        t = np.asarray(d["TIME"], float)
        f = np.asarray(d["PDCSAP_FLUX"], float)
        e = np.asarray(d["PDCSAP_FLUX_ERR"], float)
        q = np.asarray(d["QUALITY"], np.int64)
        bkg = np.asarray(d["SAP_BKG"], float)
        c1 = np.asarray(d["MOM_CENTR1"], float)
        c2 = np.asarray(d["MOM_CENTR2"], float)
        cam = int(hdr0.get("CAMERA", 0))
        ccd = int(hdr0.get("CCD", 0))
    dumps = t[(q & 32) > 0]
    ok = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & ((q & BAD_BITS) == 0) & (f > 0)
    t, f, e, bkg, c1, c2 = (x[ok] for x in (t, f, e, bkg, c1, c2))
    if len(t) < 100:
        return None
    med = np.nanmedian(f)
    f, e, bkg = f / med, e / med, bkg / med
    c1 = np.where(np.isfinite(c1), c1, np.nanmedian(c1))
    c2 = np.where(np.isfinite(c2), c2, np.nanmedian(c2))
    cad = np.nanmedian(np.diff(t))
    if cad < BIN_DAYS * 0.9:
        tb, (fb, bb, c1b, c2b), n = _bin(t, [f, bkg, c1, c2], BIN_DAYS)
        e2 = np.bincount(np.unique(np.floor((t - t[0]) / BIN_DAYS).astype(np.int64), return_inverse=True)[1],
                         weights=e ** 2)
        eb = np.sqrt(e2) / n
        t, f, bkg, c1, c2, e = tb, fb, bb, c1b, c2b, eb
    return dict(t=t, f=f, e=e, bkg=bkg, c1=c1, c2=c2, sector=np.full(len(t), sector, np.int16),
                cam=cam, ccd=ccd, dumps=dumps[np.isfinite(dumps)])


def fetch(tic: int, sectors: list[int], threads: int = 6) -> Path | None:
    out = LC_DIR / f"{tic}.npz"
    if out.exists():
        return out
    LC_DIR.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(threads) as ex:
        raws = list(ex.map(lambda s: (s, _download(tic, s)), sectors))
    parts = []
    for s, raw in raws:
        if raw is None:
            continue
        try:
            p = _read(raw, s)
        except Exception:  # noqa: BLE001 - a corrupt file should not stop the run
            p = None
        if p is not None:
            parts.append(p)
    if not parts:
        return None
    cat = {k: np.concatenate([p[k] for p in parts]) for k in ("t", "f", "e", "bkg", "c1", "c2", "sector", "dumps")}
    camccd = np.array([[p["sector"][0], p["cam"], p["ccd"]] for p in parts], np.int16)
    order = np.argsort(cat["t"])
    for k in ("t", "f", "e", "bkg", "c1", "c2", "sector"):
        cat[k] = cat[k][order].astype(np.float64 if k == "t" else np.float32)
    np.savez_compressed(out, camccd=camccd, **cat)
    return out


def load(tic: int) -> dict:
    with np.load(LC_DIR / f"{tic}.npz") as z:
        return {k: z[k] for k in z.files}
