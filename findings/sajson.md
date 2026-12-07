# sajson (master 68fe32ed6b)

**Status: KNOWN** — [chadaustin/sajson#10](https://github.com/chadaustin/sajson/issues/10) (open):
"Fix double precision conformance issues". The project's last commit is 2025-04-06.

sajson's number parser is not correctly rounded; in the full run 2,661,907 of 5,360,848 parse64 inputs are PARSE_MISROUND.
Beyond ordinary 1-ulp errors the failures include:
- subnormals flushed to 0 (`4.9406564584124654e-324` → 0, `2.2250738585072011e-308` → 0);
- `1.7976931348623158e308` → +inf;
- **NaN** for an ordinary long number (`"0.1"` + 800 zeros + `"1"` → 0xfff8000000000000).
  #10 only talks about precision at the extremes; the NaN result is worth adding to it.

Reproducer: `findings/repro/sajson/repro.cpp`

    c++ -std=c++17 -O2 -I harness/c-json/vendor/sajson/include findings/repro/sajson/repro.cpp -o /tmp/sj && /tmp/sj

    len=804  0.10000000000000000000000000000000000000... -> 0xfff8000000000000  (correct 0x3fb999999999999a)
    len=23   4.9406564584124654e-324 -> 0x0000000000000000  (correct 0x0000000000000001)
    len=23   2.2250738585072011e-308 -> 0x0000000000000000  (correct 0x000fffffffffffff)
    len=22   1.7976931348623158e308 -> 0x7ff0000000000000  (correct 0x7fefffffffffffff)

Verified with the oracle and CPython float().
