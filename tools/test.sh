#!/bin/sh
# Test runner with clean profiles and offscreen Qt defaults.
#   tools/test.sh --smoke              fast core, architecture, style, emit, engineering, SDK/MCP gate
#   tools/test.sh --e2e                full end-to-end verification across every product interface
#   tools/test.sh --worlds             parallel judge across all standalone .scene worlds
#   tools/test.sh --fast [N]           parallel suite skipping slow nightly sweeps (default: 8 workers)
#   tools/test.sh --parallel [N]       every test in N processes (tools/bench/test_parallel.py)
#   tools/test.sh tests/test_x.py      explicit pytest arguments
#   tools/test.sh --pypy [pytest args] headless groups under PyPy
cd "$(dirname "$0")/.." || exit 1
PYTHON="${PYTHON:-/opt/anaconda3/envs/physics-engine/bin/python}"
if [ "$1" = "--pypy" ] || [ -n "$PYPY" ]; then
  [ "$1" = "--pypy" ] && shift
  PYPY="${PYPY:-/home/user/pypy/bin/pypy3}"
  [ -x "$PYPY" ] || PYPY="$(command -v pypy3)"
  if [ -z "$PYPY" ] || [ ! -x "$PYPY" ]; then
    echo "tools/test.sh: PyPy is not installed (set PYPY=/path/to/pypy3)." >&2
    exit 2
  fi
  PYTHON="$PYPY"
  [ "$#" -eq 0 ] && set -- tests/test_tier*.py tests/test_simulation_*.py
fi
export QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 PATH="/opt/homebrew/bin:$PATH"

case "$1" in
  --smoke)
    shift
    exec "$PYTHON" -m pytest -p no:cacheprovider -q \
      tests/test_architecture.py \
      tests/test_style.py \
      tests/test_emit.py \
      tests/test_sdk_and_mcp.py \
      tests/test_engineering_and_geometry.py \
      tests/test_ask_model_hybrid.py \
      tests/test_language_ergonomics.py \
      tests/test_fluid_and_quantum.py \
      tests/test_acoustics_and_audio.py \
      tests/test_exec_and_frontier.py \
      "$@"
    ;;
  --e2e)
    shift
    exec "$PYTHON" -m pytest -p no:cacheprovider -q tests/test_e2e_all_interfaces.py "$@"
    ;;
  --worlds)
    shift
    exec "$PYTHON" tools/language/judge_scenes.py --timeout 15 --workers 8 "$@"
    ;;
  --fast)
    shift
    jobs=8
    case "$1" in
      ''|*[!0-9]*) ;;
      *) jobs="$1"; shift ;;
    esac
    exec "$PYTHON" tools/bench/test_parallel.py -j "$jobs" -m "not slow" "$@"
    ;;
  --parallel)
    shift
    case "$1" in
      ''|*[!0-9]*) ;;
      *) jobs="$1"; shift; set -- -j "$jobs" "$@" ;;
    esac
    exec "$PYTHON" tools/bench/test_parallel.py "$@"
    ;;
esac

exec "$PYTHON" -m pytest -p no:cacheprovider -q "$@"
