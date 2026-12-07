# Go `strconv.ParseFloat` (and everything built on it): wrong value for > 800 integer digits

**Status: KNOWN** — [golang/go#82118](https://github.com/golang/go/issues/82118), fixed on master by
`732499ffc5` ("internal/strconv: fix esoteric float representations", 2026-11-03). The fix is not in
go1.26.5 (the pinned toolchain). The reporter of #82118 also saw it on go1.27.1.

**Affected impls in this lab:** go-strconv, go-encoding-json, go-goccy-json, go-jsoniter (all call
`strconv.ParseFloat`). Counts are in `results/SUMMARY.md` (halfway64/halfway32/long classes).

## What goes wrong
`decimal.set` (the slow path used when Eisel-Lemire cannot decide) keeps only 800 digits, and sets
the decimal-point position from the *capped* digit count (`b.dp = b.nd`). Any input with more than
800 digits before the decimal point (or no decimal point) and a tie that Eisel-Lemire cannot settle
gets a decimal exponent that is off by (digits - 800). The error is not 1 ulp: the result can be
wrong by hundreds of orders of magnitude.

## Minimal reproducer (public API only)
`findings/repro/go-strconv/main.go`

    cd findings/repro/go-strconv && GOFLAGS=-mod=mod nice -n 19 go run -p 1 .

Output with go1.26.5:

    len=860  ParseFloat -> 1.0000000000000002e-55 (bits 0x34839dae6f76d884) err=<nil>
    expected       -> 1.0000000000000002 (bits 0x3ff0000000000001)
    1.xxx form     -> 1.0000000000000002 (bits 0x3ff0000000000001)

Input: `"100000000000000011102230246251565404236316680908203125" + 800 zeros + "1" + "e-854"`
(= 1 + 2^-53 + tiny, which must round up to 0x3ff0000000000001).

## Verification
- Exact oracle: `python3 -I findings/repro/verify.py parse64 "@'100000000000000011102230246251565404236316680908203125'+'0'*800+'1e-854'"` → 0x3ff0000000000001
- Independent implementation: CPython `float()` → 0x3ff0000000000001; glibc strtod, fast_float, Java, .NET agree.
- Upstream master (`src/internal/strconv/atof.go`) now counts digits separately (`nd`), which fixes the case.
