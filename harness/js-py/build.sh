#!/bin/sh
# Pinned: CPython 3.14.6 (system), Node.js v22.23.4, Python packages in
# requirements.lock (exact versions + sha256 wheel hashes).  No compilation.
set -eu
cd "$(dirname "$0")"
PY=${PYTHON:-python3.14}
NODE=${NODE:-node}
V=$($PY -c 'import platform;print(platform.python_version())')
[ "$V" = "3.14.6" ] || { echo "need CPython 3.14.6, found $V" >&2; exit 1; }
NV=$($NODE --version)
[ "$NV" = "v22.23.4" ] || { echo "need Node v22.23.4, found $NV" >&2; exit 1; }
NODEP=$(command -v "$NODE")
# VENV may point elsewhere (e.g. when the project disk is full); default ./venv.
VENV=${VENV:-$(pwd)/venv}
if [ ! -x "$VENV/bin/python" ]; then
  $PY -m venv "$VENV"
fi
nice -n 19 "$VENV/bin/pip" install --no-cache-dir --disable-pip-version-check --quiet \
  --only-binary :all: --require-hashes -r requirements.lock
"$VENV/bin/pip" freeze --disable-pip-version-check > venv.freeze
printf '#!/bin/sh\nexec %s/bin/python -I "$(dirname "$0")/harness.py" "$@"\n' "$VENV" > run-py
printf '#!/bin/sh\nexec %s "$(dirname "$0")/harness.mjs" "$@"\n' "$NODEP" > run-node
chmod +x run-py run-node build.sh
echo "built js-py: python $V, node $NV"; cat venv.freeze
