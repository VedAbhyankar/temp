#!/bin/sh
# The test suite, with the settings it needs: Qt drawn offscreen, no bytecode or
# pytest cache left behind, Deno on the PATH for the guide's port test.
#   tools/test.sh                      every test (about 20 minutes)
#   tools/test.sh tests/test_x.py -k y any pytest arguments
cd "$(dirname "$0")/.." || exit 1
PYTHON="${PYTHON:-/opt/anaconda3/envs/physics-engine/bin/python}"
QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 PATH="/opt/homebrew/bin:$PATH" \
  exec "$PYTHON" -m pytest -p no:cacheprovider -q "$@"
