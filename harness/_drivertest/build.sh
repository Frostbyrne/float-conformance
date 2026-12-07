#!/bin/sh
# driver-test harness: uses the pinned CPython 3.14.6 (see ../python-selftest/build.sh)
set -eu
cd "$(dirname "$0")"
P=$(command -v python3.14)
printf '#!/bin/sh\nexec %s "$(dirname "$0")/harness.py" "$@"\n' "$P" > run
chmod +x run
