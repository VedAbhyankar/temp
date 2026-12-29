#!/bin/sh
# The test suite, with the settings it needs: Qt drawn offscreen, no bytecode or
# pytest cache left behind, Deno on the PATH for the guide's port test.
#   tools/test.sh                      every test (about 20 minutes)
#   tools/test.sh tests/test_x.py -k y any pytest arguments
#   tools/test.sh --parallel [N]       every test in N processes (default: the cores), the files
#                                      dealt out by measured duration (tools/bench/test_parallel.py)
#   tools/test.sh --pypy [pytest args] the headless groups under PyPy (engine/ and simulation/ are
#                                      standard-library Python; no Qt there). PYPY=path names the
#                                      interpreter (default: /home/user/pypy/bin/pypy3, else pypy3 on
#                                      the PATH); setting PYPY alone also selects it. With no pytest
#                                      arguments it runs tests/test_tier*.py tests/test_simulation_*.py;
#                                      the viz tests skip themselves (importorskip PySide6).
cd "$(dirname "$0")/.." || exit 1
PYTHON="${PYTHON:-/opt/anaconda3/envs/physics-engine/bin/python}"
if [ "$1" = "--pypy" ] || [ -n "$PYPY" ]; then
  [ "$1" = "--pypy" ] && shift
  PYPY="${PYPY:-/home/user/pypy/bin/pypy3}"
  [ -x "$PYPY" ] || PYPY="$(command -v pypy3)"
  if [ -z "$PYPY" ] || [ ! -x "$PYPY" ]; then
    echo "tools/test.sh: PyPy is not installed (set PYPY=/path/to/pypy3, or install pypy3.11 and" >&2
    echo "  pytest==9.1.1 into it; see tools/README.md); the headless groups run on CPython without --pypy." >&2
    exit 2
  fi
  PYTHON="$PYPY"
  [ "$#" -eq 0 ] && set -- tests/test_tier*.py tests/test_simulation_*.py
fi
export QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 PATH="/opt/homebrew/bin:$PATH"
if [ "$1" = "--parallel" ]; then
  shift
  case "$1" in
    ''|*[!0-9]*) ;;
    *) jobs=$1; shift; set -- -j "$jobs" "$@" ;;
  esac
  exec "$PYTHON" tools/bench/test_parallel.py "$@"
fi
exec "$PYTHON" -m pytest -p no:cacheprovider -q "$@"
