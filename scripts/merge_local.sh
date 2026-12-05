#!/bin/sh
# Pull search results pushed by scripts/local_worker.py (branch local-results) into data/processed/search.
git fetch -q origin local-results 2>/dev/null || { echo "no local-results branch yet"; exit 0; }
tmp=$(mktemp -d)
git archive origin/local-results local_results/search | tar -x -C "$tmp"
n=0; for f in "$tmp"/local_results/search/*.json; do
  b=$(basename "$f"); [ -f "data/processed/search/$b" ] || { cp "$f" data/processed/search/; n=$((n+1)); }
done
rm -rf "$tmp"; echo "merged $n new results from the local computer"
