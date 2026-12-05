#!/bin/sh
# Refresh vetting, catalog cross-check, plots and tracker data from whatever has been searched so far.
set -e
sh scripts/merge_local.sh
python -m planethunt.vet
python -m planethunt.crosscheck > /dev/null
rm -f candidates/plots/*.png
python -m planethunt.plots > /dev/null
python -m planethunt.report > /dev/null
python - <<'PY'
import pandas as pd
c = pd.read_csv("candidates/candidates.csv")
p = c[c.vet_status == "pass"]
print("passed:", len(p), "| novel:", int((p.get("novelty", pd.Series(dtype=str)) == "not found in catalogs").sum()))
cols = [x for x in ["tic","kind","novelty","snr","period","dur_h","depth","rp_re","Tmag","flags"] if x in p]
print(p[cols].to_string())
PY
