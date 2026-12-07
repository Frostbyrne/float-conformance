# yyjson 0.13.0 (and orjson 3.13.0, which bundles yyjson)

## Exact halfway value followed by many trailing zeros rounds up — FIXED ON MASTER (unreleased)
**Status: KNOWN/FIXED upstream, not released.** No issue was filed. The bug is fixed on master by
commit `9ee90f91a8` ("Fix JSON5 number parsing for ext format", 2026-11-18), which changed the
trailing-zero trimming in the number reader (`sig_end = cur` → `sig_end = tmp + 1`). The latest release,
0.13.0, is affected. orjson 3.13.0 (latest release) and orjson master (`bd00937c5c`) still bundle the
old code in `include/yyjson/yyjson.c`, so orjson stays affected until it updates its bundled copy.

When more than 768 significant digits are present, `bigint_set_buf` assumes "the last digit must be
non-zero" and sets it to 1. In 0.13.0 the trailing-zero trim did not move `sig_end` for numbers that
end in the fraction, so an exact tie written with many trailing zeros is treated as above the tie.

Hits (full run, both yyjson and orjson): 6 PARSE_MISROUND (long class), e.g. 1 + 2^-53 followed by
750+ zeros → 0x3ff0000000000001 (correct 0x3ff0000000000000), and 2^-1075 with trailing zeros →
0x0000000000000001 (correct 0).

Reproducer: `findings/repro/yyjson/repro.c`

    cc -O2 -I harness/c-json/vendor/yyjson/src findings/repro/yyjson/repro.c harness/c-json/vendor/yyjson/src/yyjson.c -o /tmp/yy && /tmp/yy

    halfway, no zeros            len=55    -> 0x3ff0000000000000 (1)
    halfway + 10 zeros           len=65    -> 0x3ff0000000000000 (1)
    halfway + 750 zeros          len=805   -> 0x3ff0000000000001 (1.0000000000000002)
    expected (round-half-even)   -> 0x3ff0000000000000 (1)

The same program built against yyjson master `be9bd74bb3` prints 0x3ff0000000000000 for all three.
Verified: oracle and CPython float() give 0x3ff0000000000000.

Action for orjson: update the bundled yyjson to a version containing 9ee90f91a8 (or 0.14 when released).

## Informational
- `-0` → +0 (integer path); `1e400` rejected (range, allowed by RFC 8259).
