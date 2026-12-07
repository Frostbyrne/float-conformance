# RapidJSON (master 297637bc0a, also python-rapidjson 1.26)

The default parse mode is documented as approximate (use `kParseFullPrecisionFlag` for exact
results), so default-mode misrounds (2,269,306 in the full run) are classified as documented
behaviour. The findings below concern `kParseFullPrecisionFlag` or affect both modes.

## 1. Full-precision mode truncates digits beyond 768 without a sticky bit — NEW
**Status: NEW** (searched "767", "768 digits", "trim digits", "long number rounding",
"StrtodFullPrecision"; nothing matching). Pinned SHA is current master.

`include/rapidjson/internal/strtod.h`, `StrtodFullPrecision`:

    const int kMaxDecimalDigit = 767 + 1;
    if (dLen > kMaxDecimalDigit) { dExp += dLen - kMaxDecimalDigit; dLen = kMaxDecimalDigit; }

Dropped digits are not remembered, so an input just above a halfway point becomes an exact tie and
rounds to even (down). 316 PARSE_MISROUND in parse64 (full run; all long halfway64 inputs,
1 ulp).

Reproducer: `findings/repro/rapidjson/repro.cpp`

    c++ -O2 -I harness/c-json/vendor/rapidjson/include findings/repro/rapidjson/repro.cpp -o /tmp/rj && /tmp/rj

    len=806  kParseFullPrecisionFlag -> 0x3ff0000000000000 (1)
    correct                       -> 0x3ff0000000000001 (1.0000000000000002)
    short control  -> 0x3ff0000000000001

Input: `"1.00000000000000011102230246251565404236316680908203125" + 750 zeros + "1"`.
Verified: oracle and CPython float() give 0x3ff0000000000001.

## 2. Zero with a large exponent is rejected ("Number too big") — KNOWN
**Status: KNOWN** — [Tencent/rapidjson#2433](https://github.com/Tencent/rapidjson/issues/2433)
("Zero with a large positive exponent (e.g. 0e309) fails with kParseErrorNumberTooBig").
Hits: `0e999999999`, `0.00E549` (Tao corpus) etc.; 563 PARSE_REJECT in fullprec mode (1,445 in default mode) and 563 in
python-rapidjson.

## Documented / informational
- Default mode misrounds; also rejects `1.7976931348623158e308` as "Number too big" (related open
  issue #710, `Parse(STRINGIFY(DBL_MAX)) == inf`).
- `Writer` uses Grisu2: 20 NOT_SHORTEST and 16 NOT_CLOSEST in print64 (e.g. 1e23 → `9.999999999999999e22`);
  all round-trip. Grisu2 is not guaranteed shortest, so this is documented behaviour.
- `-0` parses to +0 (integer path).
