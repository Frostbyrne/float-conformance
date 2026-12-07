#!/bin/sh
# Pinned: CPython 3.14.6 (system interpreter). Writes ./run launcher bound to it.
set -eu
cd "$(dirname "$0")"
PY=${PYTHON:-python3.14}
V=$($PY -c 'import platform;print(platform.python_version())')
[ "$V" = "3.14.6" ] || { echo "need CPython 3.14.6, found $V" >&2; exit 1; }
P=$(command -v "$PY")
printf '#!/bin/sh\nexec %s -I "$(dirname "$0")/harness.py" "$@"\n' "$P" > run
chmod +x run harness.py
echo "built python-selftest with $P ($V)"
