#!/bin/bash
# usage: run_chain.sh SNAPROOT  (builds the 21 August snapshots from data/snapshots/2026-07-31 onwards)
set -e
cd /home/user/Polish_FixedIncome
SP=/tmp/claude-0/-home-user-Polish-FixedIncome/f82df0b1-d4bb-529b-9fb4-ff4ddefccef7/scratchpad/aug
ROOT=$1; PREV=data/snapshots/2026-07-31
for R in 2026-08-03 2026-08-04 2026-08-05 2026-08-06 2026-08-07 2026-08-10 2026-08-11 2026-08-12 2026-08-13 2026-08-14 2026-08-17 2026-08-18 2026-08-19 2026-08-20 2026-08-21 2026-08-24 2026-08-25 2026-08-26 2026-08-27 2026-08-28 2026-08-31; do
  C=$(python3 -c "import json;print(json.load(open('$SP/specs/$R.json'))['market_cutoff'])")
  S=$ROOT/$R; rm -rf $S
  python src/pit_snapshot.py $PREV $S $SP/specs/$R.json $SP/raw > $SP/logs_$R.txt 2>&1
  python src/analytics.py $C --snap $S >> $SP/logs_$R.txt 2>&1
  python src/auction_study.py --snap $S >> $SP/logs_$R.txt 2>&1
  python src/floaters_linkers.py $C --snap $S >> $SP/logs_$R.txt 2>&1
  python src/quasi.py $C --snap $S >> $SP/logs_$R.txt 2>&1
  python src/core_compare.py $C --snap $S >> $SP/logs_$R.txt 2>&1
  python src/build_report.py $S >> $SP/logs_$R.txt 2>&1
  echo "$R ok $(head -1 $SP/logs_$R.txt | cut -c1-160)"
  PREV=$S
done
