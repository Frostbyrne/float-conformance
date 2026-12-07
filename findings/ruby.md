# Ruby 3.4.10: `Float()`, `String#to_f`, `JSON.parse` (json 2.9.1)

## 1. Significant digits after the 60th are dropped → misrounded halfway inputs — NEW
**Status: NEW (not found)**. Searched the web and bugs.ruby-lang.org via search engines (Redmine
search itself returned 403 to the fetch tool). Related but different: Bug #14729 / #14731 (long
strings, invalid characters / exponent ignored, fixed 2018). The code is still on master:
`missing/dtoa.c` `ruby_strtod` skips digits once `nd > DBL_DIG * 4` (60).

Full run: ruby-float parse64 2,886 PARSE_MISROUND, ruby-json 2,888 (2,838 in the halfway64
class, nearly all 1 ulp low).

## 2. Decimal exponent clamped at 19999 — NEW (shared with PHP)
Same David Gay heritage as PHP (see php.md): `"1" + 20000 zeros + "e-20000"` → 10.0 (correct 1.0).
2 PARSE_MISROUND (long class).

Reproducer: `findings/repro/ruby/repro.rb`

    ruby findings/repro/ruby/repro.rb

    Float()      4ccd927690a932bb
    to_f         4ccd927690a932bb
    JSON.parse   4ccd927690a932bb
    integer form 4ccd927690a932bc
    correct      4ccd927690a932bc
    1 + 20000 zeros + e-20000 -> 10.0 (correct 1.0)

Input for (1): `9.5041134688445496657042980373955474930332650594873745564762112e61`, an exact binary64
tie with 62 significant digits; round-half-even gives 0x4ccd927690a932bc.
Verified: oracle and CPython float() → 0x4ccd927690a932bc.

Informational: `JSON.parse("[-0]")` → +0 (Integer path).
