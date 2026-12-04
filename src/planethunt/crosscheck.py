"""Has anyone already studied this star or this signal?

For each vetted candidate:
- TOI / CTOI / confirmed planets / TESS EBs within 2.5' (one TESS pixel is 21",
  so a known object nearby can be the true source of a dip)
- VSX variable stars within 2' (VizieR B/vsx)
- SIMBAD object type and number of papers within 10" (if SIMBAD answers)
- Gaia DR3 neighbours within 63" (3 px): could any of them, fully eclipsed,
  make the observed dip? ("blend_possible")

Run: python -m planethunt.crosscheck
Updates candidates/candidates.csv with the columns above and a `novelty` verdict.
"""
from __future__ import annotations

import io
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import astropy.units as u
from astropy.coordinates import SkyCoord

from . import catalogs
from .vet import CANDS

VIZ = "vizier.cfa.harvard.edu"
SIMBAD_TAP = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
CACHE = catalogs.RAW / "crosscheck_cache.json"


def _coords(df, ra, dec):
    r, d = df[ra], df[dec]
    if r.dtype == object and r.astype(str).str.contains(":").any():
        c = SkyCoord(r.astype(str).values, d.astype(str).values, unit=(u.hourangle, u.deg))
    else:
        c = SkyCoord(pd.to_numeric(r, errors="coerce").values * u.deg, pd.to_numeric(d, errors="coerce").values * u.deg)
    return c


def known_objects():
    toi = catalogs.load("toi")
    ctoi = catalogs.load("ctoi")
    ps = catalogs.load("confirmed")
    eb = catalogs.load("tess_ebs")
    out = []
    for name, df, ra, dec, label in [
        ("TOI", toi.assign(_P=toi["Period (days)"]), "RA", "Dec", lambda r: f"TOI-{r['TOI']} ({r['TFOPWG Disposition'] if pd.notna(r['TFOPWG Disposition']) else r['TESS Disposition']})"),
        ("CTOI", ctoi.assign(_P=ctoi["Period (days)"]), "RA", "Dec", lambda r: f"CTOI {r['CTOI']}"),
        ("planet", ps.assign(_P=ps["pl_orbper"]), "ra", "dec", lambda r: f"{r['pl_name']}"),
        ("EB", eb.assign(_P=eb["Per"]), "RAJ2000", "DEJ2000", lambda r: f"TESS EB TIC {int(r['TIC'])} P={r['Per']:.4g} d"),
    ]:
        c = _coords(df, ra, dec)
        ok = np.isfinite(c.ra.deg)
        out.append((name, c[ok], df[ok].reset_index(drop=True), label))
    return out


def vizier(catalog, coord, radius_arcsec, columns=("**",)):
    from astroquery.vizier import Vizier
    v = Vizier(columns=list(columns), row_limit=200)
    v.VIZIER_SERVER = VIZ
    for attempt in range(3):
        try:
            t = v.query_region(coord, radius=radius_arcsec * u.arcsec, catalog=catalog)
            return t[0].to_pandas() if len(t) else pd.DataFrame()
        except Exception:  # noqa: BLE001
            time.sleep(5)
    return None


def simbad(coord, radius_arcsec=10):
    q = ("SELECT main_id, otype, nbref, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec})) AS d "
         "FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {r}))=1 ORDER BY d"
         ).format(ra=coord.ra.deg, dec=coord.dec.deg, r=radius_arcsec / 3600)
    try:
        r = requests.post(SIMBAD_TAP, data=dict(request="doQuery", lang="adql", format="csv", query=q), timeout=60)
        if r.status_code != 200:
            return None
        return pd.read_csv(io.StringIO(r.text))
    except requests.RequestException:
        return None


def check(row, known):
    c = SkyCoord(row["ra"] * u.deg, row["dec"] * u.deg)
    res = {}
    near = []
    for name, cc, df, label in known:
        sep = c.separation(cc).arcsec
        for i in np.where(sep < 150)[0]:
            near.append(f"{label(df.iloc[i])} at {sep[i]:.0f}\"")
    res["known_nearby"] = "; ".join(near)
    # same period (or 2x / 0.5x) as a known object within 3.5' -> almost certainly a blend
    same = []
    P = row.get("period")
    if pd.notna(P) and P > 0:
        for name, cc, df, label in known:
            sep = c.separation(cc).arcsec
            for i in np.where(sep < 210)[0]:
                kp = pd.to_numeric(df.iloc[i].get("_P"), errors="coerce")
                if pd.notna(kp) and kp > 0 and min(abs(P / kp - m) for m in (0.5, 1, 2)) < 0.01:
                    same.append(f"{label(df.iloc[i])} at {sep[i]:.0f}\" has the same period")
    res["same_period_known"] = "; ".join(same)
    vsx = vizier("B/vsx/vsx", c, 120, ("Name", "Type", "Period", "RAJ2000", "DEJ2000"))
    if vsx is None:
        res["vsx"] = "query failed"
    elif vsx.empty:
        res["vsx"] = ""
    else:
        vc = SkyCoord(vsx["RAJ2000"].values * u.deg, vsx["DEJ2000"].values * u.deg)
        sep = c.separation(vc).arcsec
        res["vsx"] = "; ".join(f"{n} ({t}{', P=' + format(p, '.4g') + ' d' if pd.notna(p) else ''}) at {s:.0f}\""
                               for n, t, p, s in zip(vsx["Name"], vsx["Type"], vsx["Period"], sep))
        if pd.notna(P) and P > 0:
            for n, kp, s_ in zip(vsx["Name"], pd.to_numeric(vsx["Period"], errors="coerce"), sep):
                if pd.notna(kp) and kp > 0 and min(abs(P / kp - m) for m in (0.5, 1, 2)) < 0.01:
                    res["same_period_known"] = "; ".join(x for x in (res["same_period_known"], f"VSX {n} at {s_:.0f}\" has the same period") if x)
    sb = simbad(c)
    if sb is None:
        res["simbad"] = "unavailable"
        res["simbad_nbref"] = np.nan
    elif sb.empty:
        res["simbad"] = "no entry"
        res["simbad_nbref"] = 0
    else:
        res["simbad"] = f"{sb.iloc[0]['main_id']} [{sb.iloc[0]['otype']}]"
        res["simbad_nbref"] = int(sb.iloc[0]["nbref"])
    g = vizier("I/355/gaiadr3", c, 63, ("Source", "RA_ICRS", "DE_ICRS", "Gmag"))
    if g is None or g.empty:
        res["gaia_neighbors"] = np.nan
        res["blend_possible"] = "unknown"
    else:
        gc = SkyCoord(g["RA_ICRS"].values * u.deg, g["DE_ICRS"].values * u.deg)
        sep = c.separation(gc).arcsec
        g = g.assign(sep=sep).sort_values("sep")
        target = g.iloc[0]
        others = g.iloc[1:]
        flux = 10 ** (-0.4 * g["Gmag"].astype(float))
        ftot = flux.sum()
        # depth a neighbour would need to have on its own to produce the observed dip
        need = row["depth"] * ftot / flux.iloc[1:]
        can = others[(need.values <= 1.0)]
        res["gaia_neighbors"] = len(others)
        res["brightest_neighbor_dG"] = float(others["Gmag"].min() - target["Gmag"]) if len(others) else np.nan
        res["blend_possible"] = (f"yes: {len(can)} star(s) bright enough, nearest {can['sep'].min():.0f}\""
                                 if len(can) else "no")
    return res


MANUAL = Path("candidates/manual_vetting.csv")


def verdict(r, manual=None):
    if manual is not None and int(r["tic"]) in manual:
        return manual[int(r["tic"])]
    if r.get("same_period_known"):
        return "blend of a known nearby signal"
    if r.get("known_nearby"):
        on_target = [s for s in str(r["known_nearby"]).split("; ") if s and int(s.rsplit(" at ", 1)[1].rstrip('"')) < 21]
        return "known (on target)" if on_target else "known object nearby"
    if r.get("vsx") and r["vsx"] not in ("query failed",):
        return "catalogued variable nearby"
    if isinstance(r.get("simbad_nbref"), (int, float)) and r["simbad_nbref"] >= 20:
        return "well-studied star"
    return "not found in catalogs"


def main(argv=None):
    cand = pd.read_csv(CANDS)
    known = known_objects()
    todo = cand[cand["vet_status"] == "pass"]
    rows = {}
    for i, row in todo.iterrows():
        rows[i] = check(row, known)
    if rows:
        add = pd.DataFrame.from_dict(rows, orient="index")
        cand = cand.drop(columns=[c for c in add.columns if c in cand], errors="ignore").join(add)
        mv = pd.read_csv(MANUAL) if MANUAL.exists() else pd.DataFrame(columns=["tic", "verdict", "note"])
        man = {int(k): v for k, v in zip(mv["tic"], mv["verdict"]) if isinstance(v, str) and v}
        notes = {int(k): v for k, v in zip(mv["tic"], mv["note"]) if isinstance(v, str)}
        cand["hand_check"] = [notes.get(int(t), "") for t in cand["tic"]]
        cand["novelty"] = [verdict(r, man) if r["vet_status"] == "pass" else "" for _, r in cand.iterrows()]
    else:
        cand["novelty"] = ""
    cand.to_csv(CANDS, index=False, float_format="%.6g")
    print(cand.loc[cand["vet_status"] == "pass", ["tic", "kind", "snr", "rp_re", "novelty"]].to_string(index=False))


if __name__ == "__main__":
    sys.exit(main())
