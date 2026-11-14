#!/bin/bash
# tests/test_lessons.py in parallel: its fast tests dealt by node id into N chunks (pytest's @file
# arguments), its slow previews in N shards (PREVIEW_SHARD). Detached; writes logs/lessons_<stamp>/ and DONE.
#   nohup caffeinate -i tools/lessons_shards.sh [N] [fast|slow|both] [slow shard list] > /dev/null 2>&1 & disown
cd "$(dirname "$0")/.." || exit 1
N=${1:-6}; PART=${2:-both}; SLOW=${3:-$(seq -s ' ' 0 $((N-1)))}
P=/opt/anaconda3/envs/physics-engine/bin/python
D=logs/lessons_$(date +%Y%m%d_%H%M%S); mkdir -p $D
export QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 PATH="/opt/homebrew/bin:$PATH"
if [ "$PART" != slow ]; then
  $P -m pytest -p no:cacheprovider -q --collect-only tests/test_lessons.py -m "not slow" 2>/dev/null | grep '::' > $D/fast_ids.txt
  awk -v n=$N -v d=$D '{ print > (d "/chunk_" (NR % n)) }' $D/fast_ids.txt
  for c in $D/chunk_*; do
    $P -m pytest -p no:cacheprovider -q -rfE @$c > $D/fast_$(basename $c).log 2>&1 &
  done
fi
if [ "$PART" != fast ]; then
  for i in $SLOW; do
    PREVIEW_SHARD=$i/$N $P -m pytest -p no:cacheprovider -q -rfE tests/test_lessons.py -m slow > $D/slow_$i.log 2>&1 &
  done
fi
wait
{ for f in $D/*.log; do echo "$(basename $f): $(grep -E '[0-9]+ (passed|failed)' $f | tail -1)"; done
  grep -h -E '^(FAILED|ERROR) ' $D/*.log | cut -c1-200; } > $D/summary.txt
echo done > $D/DONE
