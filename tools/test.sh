#!/bin/sh
# The test suite, with the settings it needs: Qt drawn offscreen, no bytecode or
# pytest cache left behind, Deno on the PATH for the guide's port test.
#   tools/test.sh                      every test (about 20 minutes)
#   tools/test.sh tests/test_x.py -k y any pytest arguments
#   tools/test.sh --parallel [N]       every test in N processes (default: the cores), the files
#                                      dealt out by measured duration (tools/test_parallel.py)
cd "$(dirname "$0")/.." || exit 1
PYTHON="${PYTHON:-/opt/anaconda3/envs/physics-engine/bin/python}"
export QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 PATH="/opt/homebrew/bin:$PATH"
if [ "$1" = "--parallel" ]; then
  shift
  case "$1" in
    ''|*[!0-9]*) ;;
    *) jobs=$1; shift; set -- -j "$jobs" "$@" ;;
  esac
  exec "$PYTHON" tools/test_parallel.py "$@"
fi
exec "$PYTHON" -m pytest -p no:cacheprovider -q "$@"
