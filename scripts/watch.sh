#!/bin/sh
# Restart the search / hourly vetting if they died, wait N seconds (or until a new pass), print status
heal() {
  if [ ! -f logs/run_done.txt ]; then
    pgrep -f "planethunt.run" >/dev/null || { nohup sh -c "python -m planethunt.run --workers 4 --skip candidates/local_shard.csv && python -m planethunt.run --workers 4 --targets candidates/local_shard.csv --reverse" >> logs/run_heal.log 2>&1 & echo "restarted run"; }
    pgrep -f "autocycle.sh" >/dev/null || { nohup sh scripts/autocycle.sh >> logs/autocycle.log 2>&1 & echo "restarted autocycle"; }
  fi
}
heal
end=$(( $(date +%s) + ${1:-570} ))
while [ $(date +%s) -lt $end ] && [ ! -s logs/new_passes.txt ]; do sleep 20; done
s=$(python -c "import json;d=json.load(open('data/processed/run_status.json'));print(d['searched'],d['rate_per_hour'])")
echo "$(date -u +%H:%M) searched/rate=$s run=$(pgrep -fc planethunt.run) auto=$(pgrep -fc autocycle.sh) lastcycle=$(cat logs/cycle_time.txt 2>/dev/null) new=[$(cat logs/new_passes.txt 2>/dev/null)] done=$(cat logs/run_done.txt 2>/dev/null) df=$(df -h /home|awk 'NR==2{print $4}')"
