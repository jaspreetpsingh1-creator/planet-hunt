"""Print key vetting numbers for passing signals of the given TICs. Usage: summarize.py TIC [TIC ...]"""
import sys
import warnings

import pandas as pd

warnings.simplefilter("ignore")
c = pd.read_csv("candidates/candidates.csv", low_memory=False)
s = pd.read_csv("data/processed/signals.csv", low_memory=False)
for t in map(int, sys.argv[1:]):
    for _, r in c[(c.tic == t) & (c.vet_status == "pass")].iterrows():
        extra = ""
        if r.kind == "periodic":
            q = s[(s.tic == t) & (s.kind == "periodic")].iloc[0]
            extra = (f" oe {q.depth_odd*1e6:.0f}/{q.depth_even*1e6:.0f}+-{q.depth_odd_err*1e6:.0f}"
                     f" blocks {r.blocks_3sigma:.0f}/{r.blocks_with_data:.0f} ntr {r.n_transits_seen:.0f}")
        print(f"{t} {r.kind} [{r.novelty}] snr {r.snr:.1f} P {r.period:.5g} t0 {r.t0:.2f} dur {r.dur_h:.2f}h "
              f"dep {r.depth*1e6:.0f}ppm Rp {r.rp_re:.1f} cen {r.cen_shift_sigma:.1f}s/{r.cen_offset_px:.2f}px "
              f"Tmag {r.Tmag:.1f} R {r.rad:.2f} Teff {r.Teff:.0f}{extra}")
        print(f"    vsx: {r.vsx} | known: {r.known_nearby} | blend: {r.blend_possible} | radec {r.ra:.4f} {r.dec:.4f}")
