#!/bin/sh
# Wait N seconds (or until a new pass appears), then print a one-line status
end=$(( $(date +%s) + ${1:-570} ))
while [ $(date +%s) -lt $end ] && [ ! -s logs/new_passes.txt ]; do sleep 20; done
s=$(python -c "import json;d=json.load(open('data/processed/run_status.json'));print(d['searched'],d['rate_per_hour'])")
echo "$(date -u +%H:%M) searched/rate=$s run=$(pgrep -fc planethunt.run) auto=$(pgrep -fc autocycle.sh) lastcycle=$(cat logs/cycle_time.txt 2>/dev/null) new=[$(cat logs/new_passes.txt 2>/dev/null)] df=$(df -h /home|awk 'NR==2{print $4}')"
