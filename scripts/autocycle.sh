#!/bin/sh
# Re-vet every hour while the search runs; note any newly passing signal in logs/new_passes.txt
touch logs/seen_passes.txt
while true; do
  sh scripts/cycle.sh > logs/cycle_last.log 2>&1
  python -c "
import pandas as pd
c=pd.read_csv('candidates/candidates.csv'); p=c[c.vet_status=='pass']
seen=set(open('logs/seen_passes.txt').read().split())
new=[f'{int(r.tic)}:{r.kind}' for r in p.itertuples() if f'{int(r.tic)}:{r.kind}' not in seen]
open('logs/seen_passes.txt','a').write(''.join(n+'\n' for n in new))
if new: open('logs/new_passes.txt','a').write(' '.join(new)+'\n')
"
  date -u +%H:%M > logs/cycle_time.txt
  pgrep -f planethunt.run >/dev/null || { echo done > logs/run_done.txt; break; }
  sleep 3600
done
