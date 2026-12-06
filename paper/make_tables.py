"""Candidate tables for the paper, generated from the pipeline outputs. Run from the repository root."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
fit = pd.read_csv(ROOT / "candidates/closer_look.csv").set_index("tic")
tg = pd.read_csv(ROOT / "data/processed/targets.csv").set_index("tic")
cand = pd.read_csv(ROOT / "candidates/candidates.csv")
per = cand[(cand.vet_status == "pass") & (cand.kind == "periodic")].set_index("tic")
DROP = {349522732, 349406467}
NOTES = {375056681: "g", 229451673: "g,p", 235685318: "g,d", 353872746: "d,r", 142145170: "d", 199632879: "d,v,p",
         140969780: "c", 373596086: "c", 140969122: "c", 30194759: "n", 229688275: "u"}
rows = []
for tic, f in fit.drop(index=[t for t in DROP if t in fit.index]).sort_values("P").iterrows():
    s = tg.loc[tic]
    ntr = int(per.loc[tic, "n_transits_seen"]) if tic in per.index else 0
    rows.append(
        f"{tic} & {s.ra:.4f} & {s.dec:+.4f} & {s.Tmag:.2f} & {s.Teff:.0f} & {s.rad:.2f} & "
        f"{f.P:.5f}({max(int(round(f.P_err * 1e5)), 1)}) & {f.t0:.3f} & {f.depth_ppm:.0f} & {f.T14_h:.1f} & "
        f"{f.rp_re:.1f} & {f.b:.2f} & {ntr} & {f.snr:.0f} & {f.dchi2_tic_density:.1f} & {NOTES.get(tic, '')} \\\\")
(ROOT / "paper/table_periodic.tex").write_text("\n".join(rows) + "\n")

singles = [  # from the hand-vetting log (candidates/manual_vetting.csv) and the search results
    (141423461, "1428.26, 2107.62,\\newline 2277.45", 1.28, "8--9", "$\\approx 19$--20", "3 transits; $P = 169.84$\\,d"),
    (38760164, "1510.43", 1.5, "5", "$\\approx 10$", "flat-bottomed; spotted star"),
    (229760291, "1918.14", 0.67, "4", "$\\approx 7.7$", "V-shaped (EB possible)"),
    (141680417, "1539.20", 0.46, "3", "$\\approx 12$", "weak (S/N 9.7)"),
    (350520028, "1400.16", 0.31, "9", "$\\approx 6.4$", "weak (S/N 9.6)"),
]
rows = []
for tic, t0, d, dur, rp, note in singles:
    s = tg.loc[tic]
    rows.append(f"{tic} & {s.ra:.4f} & {s.dec:+.4f} & {s.Tmag:.2f} & {s.Teff:.0f} & {s.rad:.2f} & {t0} & {d:.2f} & {dur} & {rp} & {note} \\\\")
(ROOT / "paper/table_single.tex").write_text("\n".join(rows) + "\n")
print(open(ROOT / "paper/table_periodic.tex").read())
print(open(ROOT / "paper/table_single.tex").read())

# ---- machine-readable supplementary material (cited in the Data Availability section) ----
SUP = ROOT / "paper" / "supplementary"; SUP.mkdir(exist_ok=True)
prows = []
for tic, f in fit.drop(index=[t for t in DROP if t in fit.index]).sort_values("P").iterrows():
    s = tg.loc[tic]
    prows.append(dict(tic=tic, ra_deg=round(s.ra, 5), dec_deg=round(s.dec, 5), tmag=s.Tmag, teff_k=round(s.Teff), rstar_rsun=s.rad,
                      period_d=f.P, period_err_d=f.P_err, t0_btjd=f.t0, depth_ppm=f.depth_ppm, t14_h=f.T14_h,
                      rp_rearth=f.rp_re, rp_rs=f.rp_rs, b=f.b, a_rs=f.a_rs,
                      n_transits=int(per.loc[tic, "n_transits_seen"]) if tic in per.index else 0,
                      snr=f.snr, dchi2_rho=f.dchi2_tic_density, notes=NOTES.get(tic, "")))
pd.DataFrame(prows).to_csv(SUP / "table3_periodic_candidates.csv", index=False)
pd.DataFrame([dict(tic=tic, ra_deg=round(tg.loc[tic].ra, 5), dec_deg=round(tg.loc[tic].dec, 5), tmag=tg.loc[tic].Tmag,
                   teff_k=round(tg.loc[tic].Teff), rstar_rsun=tg.loc[tic].rad,
                   transit_times_btjd=t0.replace("\\newline", "").replace(",", ";").replace(" ", ""), depth_percent=d,
                   duration_h=dur.replace("--", "-"), rp_rearth=rp.replace("$\\approx ", "~").replace("$", "").replace("--", "-"),
                   notes=note.replace("$P = 169.84$\\,d", "P = 169.84 d"))
              for tic, t0, d, dur, rp, note in singles]).to_csv(SUP / "table4_single_transit_candidates.csv", index=False)
import shutil
shutil.copy(ROOT / "candidates/manual_vetting.csv", SUP / "manual_vetting_outcomes.csv")
shutil.copy(ROOT / "candidates/literature_check.csv", SUP / "literature_check.csv")
print("supplementary files written to", SUP)
