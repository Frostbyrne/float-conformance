# float-conformance

Differential conformance lab for floating-point <-> decimal text conversion.

## Layout
- `oracle/oracle.py`   exact reference (Python integers/fractions only; never float()):
  RNE parse to binary64/binary32 (subnormals, overflow, underflow, signed zero, any
  length, huge exponents clamped analytically, hex floats, inf/nan), shortest/closest
  printing analysis via the exact rounding interval, `check_print()`.
- `oracle/validate.py` validation: 1M random strings vs CPython float(); every line of
  Nigel Tao's parse-number-fxx-test-data (f64 + f32); oracle shortest vs repr() (f64)
  and numpy Dragon4 (f32). Results in `oracle/validation.json`.
- `corpus/gen.py`      deterministic corpus (seed 20261207) -> `parse.jsonl`, `syntax.jsonl`,
  `print64.jsonl`, `print32.jsonl`, `tao.json` (pinned SHA manifest; the driver streams
  `third_party/parse-number-fxx-test-data/data/*.txt`), `MANIFEST.json`.
- `driver/run.py`      runs all `harness/*/impls.json` impls, writes `results/`.
- `driver/selftest.sh` python-selftest on full corpus + fault-injection driver test.
- `harness/python-selftest/` CPython float()/repr() harness.
- `harness/_drivertest/` fault-injecting + oracle-backed harnesses (skipped unless
  `--include-test`/`--harness _drivertest`); results go to `results/_drivertest/`.

## Commands
    nice -n 19 python3 oracle/validate.py              # ~5 min, 1 core
    nice -n 19 python3 corpus/gen.py                   # ~1 min; clones+pins Tao corpus if missing
    sh harness/<dir>/build.sh
    nice -n 19 python3 driver/run.py                   # all impls, full corpus
    nice -n 19 python3 driver/run.py --impl NAME --tao sample --tao-every 50 --ops parse64 print64
    nice -n 19 python3 driver/run.py --summary-only    # rebuild results/SUMMARY.md

## Harness protocol additions
`info` may return `"grammar": "json"` (RFC 8259 number grammar; non-RFC numbers must be
rejected) or `"general"` (default; names containing "json" default to json).
Validity for PARSE_REJECT: general = `-?[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?`; syntax.jsonl
cases are only flagged when rejected if valid in both grammars (or, for json impls, RFC-valid).
Rejections of inputs whose correct value is +-inf or underflows to 0 are reported as
PARSE_REJECT_RANGE (informational). Print checks: ROUNDTRIP, SHORTEST (significant digits
after stripping leading/trailing zeros), CLOSEST (ties -> even last digit, Ryu/Steele-White);
exponent style, '+' in exponent, trailing '.0', and the sign of zero are not errors.
NOT_SHORTEST records carry `closest_at_own_length`; nstar=1/nP=2 cases closest at length 2
are counted separately (Java's >=2-digit rule).

## Integration run (2026-12-07)
- All 58 harness impls (plus python-selftest) run under `driver/run.py`. Glue fixes made while
  integrating: the Temurin 21 JRE now lives in `harness/jvm-dotnet/vendor/temurin21` and the js-py
  venv in `harness/js-py/venv` (both had been on tmpfs because /home was full); `run-py` uses the
  local venv; `harness.mjs` reports `NaN` from `Number()`/`parseFloat()` as a rejection (JS has no
  numeric-literal spelling of NaN, so NaN is its rejection signal).
- Findings: `findings/CLASSIFICATION.md` (all impls), `findings/<library>.md` (confirmed issues),
  `findings/repro/` (minimal reproducers, `verify.py`). Regenerate the classification with
  `python3 findings/make_classification.py`.
