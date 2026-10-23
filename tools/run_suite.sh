#!/bin/bash
# The whole test suite, detached (docs/guides/agent-operations.md, sections 1 and 3).
# Start: nohup caffeinate -i tools/run_suite.sh [N] > /dev/null 2>&1 & disown
# It writes logs/suite_<stamp>.log, then logs/suite_<stamp>.done with the exit code and the failing tests.
# Wait on it with one watcher: while pgrep -f "[r]un_suite.sh" >/dev/null; do sleep 60; done; cat logs/suite_*.done | tail -20
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs
stamp=$(date +%Y%m%d_%H%M%S)
log="logs/suite_${stamp}.log"
tools/test.sh --parallel "${1:-4}" > "$log" 2>&1
rc=$?
{
  echo "exit $rc  $(git rev-parse --short HEAD)  $(date)"
  grep -E '^(FAILED|ERROR) ' "$log" | cut -c1-200
  grep -E '[0-9]+ (passed|failed)' "$log" | tail -5
} > "logs/suite_${stamp}.done"
exit $rc
