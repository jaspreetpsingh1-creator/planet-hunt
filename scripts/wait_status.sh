#!/bin/sh
# Wait N seconds (default 570), then print a one-line status. Used to keep the session working.
sleep "${1:-570}"
cd "$(dirname "$0")/.." || exit 1
printf '%s searched=%s lc=%s tic=%s procs=%s ' "$(date -u +%H:%M)" "$(ls data/processed/search | wc -l)" "$(ls data/processed/lc | wc -l)" "$(wc -l < data/raw/tic_params.csv)" "$(pgrep -f planethunt | wc -l)"
tail -1 logs/targets.log | cut -c1-60; tail -2 logs/inject_periodic.log | tr '\n' ' ' | cut -c1-120; echo
