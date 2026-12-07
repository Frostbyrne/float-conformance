#!/bin/sh
# Self-test: python-selftest on the full corpus, then the fault-injection harness.
set -eu
cd "$(dirname "$0")/.."
nice -n 19 python3 driver/run.py --harness python-selftest --tao full
nice -n 19 python3 driver/run.py --harness _drivertest --results results/_drivertest --tao sample --tao-every 500 --timeout 5
