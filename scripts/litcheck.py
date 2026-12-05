"""Has a candidate star been published? Checks, per TIC:
  1. NASA Exoplanet Archive: confirmed planets (pscomppars) and TOIs, by TIC and within 30"
  2. ExoFOP: TOIs, CTOIs, observing notes
  3. VizieR: curated published TESS candidate, TOI, TCE, EB and variable-star catalogues within 10\"
  4. SIMBAD: identifiers and number of references (when reachable)
Usage: litcheck.py TIC [TIC ...]   -> prints a report and writes candidates/literature_check.csv
"""
import json, re, sys, time
from pathlib import Path
import pandas as pd, requests
from astropy.coordinates import SkyCoord
import astropy.units as u

CATS = ["J/MNRAS/498/1726",  # DIAmante candidates (Montalto+ 2020)
        "J/AJ/161/273",      # Planet Hunters / human-vetted candidates (Olmschenk+ 2021)
        "J/ApJS/254/39",     # TOI catalogue (Guerrero+ 2021)
        "J/ApJS/259/33",     # QLP faint-star TOIs (Kunimoto+ 2022)
        "J/AJ/165/95",       # TCE table
        "J/AJ/167/203",      # DTARPS candidates
        "J/MNRAS/513/102",   # TESS Triple-9 catalogue
        "J/AJ/158/25",       # Sector 6 TCE vetting
        "J/AJ/161/24",       # TRICERATOPS on TOIs
        "J/ApJS/258/16",     # TESS eclipsing binaries (Prsa+ 2022)
        "I/358/veb",         # Gaia DR3 eclipsing binaries
        "B/vsx"]             # Variable Star indeX
ARCH = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
KEY = re.compile(r"planet|transit|TESS|TOI|candidate|eclips|binar|exoplanet|occult|light ?curve|variab|period", re.I)
GENERIC = re.compile(r"Gaia|2MASS|WISE|TIC|UCAC|Tycho|GALEX|APASS|SkyMapper|PanSTARRS|Pan-STARRS|URAT|USNO|Hipparcos|catalogue of stellar|astrometr|photometric catalog", re.I)


def tap(q):
    r = requests.get(ARCH, params=dict(query=q, format="json"), timeout=120)
    r.raise_for_status()
    return r.json()


def check(tic, ra, dec):
    out = dict(tic=tic)
    # 1. Exoplanet Archive
    ps = tap(f"select pl_name,disc_facility,disc_year,pl_orbper from pscomppars where tic_id='TIC {tic}'")
    toi = tap(f"select toi,tfopwg_disp,pl_orbper from toi where tid={tic}")
    import math
    dd = 30 / 3600; dr = dd / max(math.cos(math.radians(dec)), 0.01)
    box = f"ra between {ra - dr} and {ra + dr} and dec between {dec - dd} and {dec + dd}"
    near = tap(f"select toi,tid,pl_orbper from toi where {box}")
    nps = tap(f"select pl_name,pl_orbper from pscomppars where {box}")
    out["archive_planet"] = "; ".join(f"{p['pl_name']} (P={p['pl_orbper']})" for p in ps)
    out["archive_toi"] = "; ".join(f"TOI-{t['toi']} {t['tfopwg_disp']} P={t['pl_orbper']}" for t in toi)
    out["archive_within_30as"] = "; ".join([f"TOI-{t['toi']} (TIC {t['tid']}, P={t['pl_orbper']})" for t in near if t['tid'] != tic]
                                           + [f"{p['pl_name']} (P={p['pl_orbper']})" for p in nps])
    # 2. ExoFOP
    try:
        d = requests.get(f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json", timeout=60).json()
        out["exofop_toi"] = json.dumps(d.get("tois")) if d.get("tois") else ""
        out["exofop_ctoi"] = json.dumps(d.get("ctois")) if d.get("ctois") else ""
        notes = d.get("obsnotes") or d.get("notes") or []
        out["exofop_notes"] = len(notes) if isinstance(notes, list) else str(notes)[:80]
    except Exception as e:  # noqa: BLE001
        out["exofop_toi"] = f"error {e}"
    # 3. VizieR: published TESS candidate / TOI / EB / variable-star catalogues within 10"
    from astroquery.vizier import Vizier
    v = Vizier(columns=["*"], row_limit=5); v.VIZIER_SERVER = "vizier.cfa.harvard.edu"
    try:
        tl = v.query_region(SkyCoord(ra * u.deg, dec * u.deg), radius=10 * u.arcsec, catalog=CATS)
        out["vizier_hits"] = " | ".join(f"{k}: {tl[k].meta.get('description', '')[:70]}" for k in tl.keys())
    except Exception as e:  # noqa: BLE001
        out["vizier_hits"] = f"error {type(e).__name__}"
    # 4. SIMBAD
    try:
        from astroquery.simbad import Simbad
        s = Simbad(); s.add_votable_fields("nbref") if hasattr(s, "add_votable_fields") else None
        r = s.query_objects([f"TIC {tic}"])
        out["simbad"] = f"{r[0]['main_id']} refs={r[0]['nbref']}" if r is not None and len(r) and r[0]["main_id"] else "not in SIMBAD"
    except Exception as e:  # noqa: BLE001
        out["simbad"] = f"unavailable ({type(e).__name__})"
    return out


if __name__ == "__main__":
    tg = pd.read_csv("data/processed/targets.csv", usecols=["tic", "ra", "dec"]).set_index("tic")
    rows = []
    for t in map(int, sys.argv[1:]):
        r = check(t, float(tg.loc[t, "ra"]), float(tg.loc[t, "dec"]))
        rows.append(r)
        print(f"\n== TIC {t}")
        for k, val in r.items():
            if k != "tic" and val not in ("", None, 0):
                print(f"   {k}: {val}")
    pd.DataFrame(rows).to_csv("candidates/literature_check.csv", index=False)
