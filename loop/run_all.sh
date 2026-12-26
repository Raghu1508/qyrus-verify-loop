#!/bin/sh
# Run scenarios in order through loop/run.py (default: 02 to 06). Each Qyrus cloud run still asks y/N.
# Usage, from ~/qyrus-challenge: loop/run_all.sh [scenario ...]
cd "$(dirname "$0")/.." || exit 1
[ $# -eq 0 ] && set -- 02-price-sort 03-stale-badge 04-postal-code 05-mobile-checkout 06-remove-all
for s in "$@"; do
  printf '\n===== %s =====\n' "$s"
  python3 -I loop/run.py "$s" || echo "$s: loop stopped with an error"
done
printf '\n===== Outcomes =====\n'
for s in "$@"; do
  log=$(ls -d runs/loop/"$s"/*/log.json 2>/dev/null | tail -1)
  [ -n "$log" ] && python3 -I -c 'import json,sys; print(sys.argv[1], "->", json.load(open(sys.argv[2]))["outcome"])' "$s" "$log"
done
