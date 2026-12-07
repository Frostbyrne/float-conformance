# Classification of findings

Source: `results` (driver/run.py). Verdicts: **BUG-NEW** confirmed bug, no upstream report found; **BUG-KNOWN** confirmed and already reported/fixed upstream; **DOC** documented or by-design behaviour; **INFO** informational (range limits allowed by RFC 8259 / from_chars, tie direction, `-0` read through an integer type, harness wrapping); **OK** nothing to report.

`-0`: several JSON libraries and Lua/Perl/PHP read the literal `-0` as an integer and return +0. RFC 8259 does not define a value for `-0`, so these are counted as PARSE_MISROUND by the driver (reason `signed zero`, shown separately below as `(-0: n)`) but classified INFO.

| impl | op | tested | misround | reject | range* | acc-inv | NOT_RT | not-short | not-close | error | crash | timeout |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cjson | parse64 | 5360848 | . | . | . | 13 | . | . | . | . | . | . |
| cjson | print64 | 32429 | . | . | . | . | 4798 | 10168 | . | . | . | . |
| dotnet-newtonsoft-json | parse64 | 5360848 | . | . | . | 184 | . | . | . | . | . | . |
| dotnet-newtonsoft-json | parse32 | 5360848 | 4964 | . | . | 184 | . | . | . | . | . | . |
| dotnet-newtonsoft-json | print64 | 32429 | . | . | . | . | 3 | . | . | . | . | . |
| dotnet-newtonsoft-json | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| dotnet-system-text-json | parse64 | 5360848 | 4 | . | . | . | . | . | . | . | . | . |
| dotnet-system-text-json | parse32 | 5360848 | 66 | . | . | . | . | . | . | . | . | . |
| dotnet-system-text-json | print64 | 32429 | . | . | . | . | 3 | . | . | . | . | . |
| dotnet-system-text-json | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| dotnet | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| dotnet | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| dotnet | print64 | 32429 | . | . | . | . | 3 | . | . | . | . | . |
| dotnet | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| double-conversion | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| double-conversion | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| double-conversion | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| double-conversion | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| dragonbox | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| dragonbox | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| fast_float | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| fast_float | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| fmt | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| fmt | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| gawk | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| glibc-strtod | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| glibc-strtod | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| go-encoding-json | parse64 | 5360848 | 382 | . | 30824 | . | . | . | . | . | . | . |
| go-encoding-json | parse32 | 5360848 | 370 | . | 2052296 | . | . | . | . | . | . | . |
| go-encoding-json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| go-encoding-json | print32 | 29389 | . | . | . | . | . | . | 1 | . | . | . |
| go-goccy-json | parse64 | 5360848 | 382 | . | 30824 | . | . | . | . | . | . | . |
| go-goccy-json | parse32 | 5360848 | 5120 | 22 | 2052296 | . | . | . | . | . | . | . |
| go-goccy-json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| go-goccy-json | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| go-jsoniter | parse64 | 5360848 | 382 | . | 30824 | 3 | . | . | . | . | . | . |
| go-jsoniter | parse32 | 5360848 | 399 | . | 2052296 | 3 | . | . | . | . | . | . |
| go-jsoniter | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| go-jsoniter | print32 | 29389 | . | . | . | . | . | . | 1 | . | . | . |
| go-strconv | parse64 | 5360848 | 382 | . | 30824 | . | . | . | . | . | . | . |
| go-strconv | parse32 | 5360848 | 370 | . | 2052296 | . | . | . | . | . | . | . |
| go-strconv | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| go-strconv | print32 | 29389 | . | . | . | . | . | . | 1 | . | . | . |
| jansson | parse64 | 5360848 | 2 (-0: 2) | 70368 | 30824 | 1 | . | . | . | . | . | . |
| jansson | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| java-gson | parse64 | 5360848 | . | . | . | 196 | . | . | . | . | . | . |
| java-gson | parse32 | 5360848 | 4964 | . | . | 196 | . | . | . | . | . | . |
| java-gson | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-gson | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| java-jackson-fast | parse64 | 5360848 | 2 (-0: 2) | 618 | 15 | . | . | . | . | . | . | . |
| java-jackson-fast | parse32 | 5360848 | 2 (-0: 2) | 75 | 558 | . | . | . | . | . | . | . |
| java-jackson-fast | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-jackson-fast | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| java-jackson | parse64 | 5360848 | 2 (-0: 2) | 618 | 15 | . | . | . | . | . | . | . |
| java-jackson | parse32 | 5360848 | 2 (-0: 2) | 75 | 558 | . | . | . | . | . | . | . |
| java-jackson | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-jackson | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| java-openjdk26 | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| java-openjdk26 | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| java-openjdk26 | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-openjdk26 | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| java-openjdk8 | parse64 | 5360848 | 4 | . | . | . | . | . | . | . | . | . |
| java-openjdk8 | parse32 | 5360848 | 4 | . | . | . | . | . | . | . | . | . |
| java-openjdk8 | print64 | 32429 | . | . | . | . | . | 457 | . | . | . | . |
| java-openjdk8 | print32 | 29389 | . | . | . | . | . | 2731 | 8 | . | . | . |
| java-temurin21 | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| java-temurin21 | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| java-temurin21 | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-temurin21 | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| json-c | parse64 | 5360848 | 61697 | . | . | 20 | . | . | . | . | . | . |
| json-c | print64 | 32429 | . | . | . | . | . | 14939 | . | . | . | . |
| libstdcxx-charconv | parse64 | 5360848 | . | . | 53623 | . | . | . | . | . | . | . |
| libstdcxx-charconv | parse32 | 5360848 | . | . | 4027141 | . | . | . | . | . | . | . |
| libstdcxx-charconv | print64 | 32429 | . | . | . | . | . | 212 | . | . | . | . |
| libstdcxx-charconv | print32 | 29389 | . | . | . | . | . | 1481 | . | . | . | . |
| lua-5.4 | parse64 | 5360848 | 2 (-0: 2) | . | . | . | . | . | . | . | . | . |
| lua-5.5 | parse64 | 5360848 | 2 (-0: 2) | . | . | . | . | . | . | . | . | . |
| luajit | parse64 | 5360848 | . | 10 | 108 | . | . | . | . | . | . | . |
| nlohmann-json | parse64 | 5360848 | 2 (-0: 2) | . | 30824 | . | . | . | . | . | . | . |
| nlohmann-json | print64 | 32429 | . | . | . | . | . | 20 | 16 | . | . | . |
| node-Number | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| node-Number | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| node-json | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| node-json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| node-parseFloat | parse64 | 5360848 | 11 | . | . | . | . | . | . | . | . | . |
| numpy | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| numpy | parse32 | 5360848 | 4964 | . | . | . | . | . | . | . | . | . |
| numpy | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| numpy | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| orjson | parse64 | 5360848 | 8 (-0: 2) | . | 30824 | . | . | . | . | . | . | . |
| orjson | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| perl-num | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| php-float | parse64 | 5360848 | 2 | . | . | . | . | . | . | . | . | . |
| php-float | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| php-json | parse64 | 5360848 | 4 (-0: 2) | . | . | . | . | . | . | . | . | . |
| php-json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| py-float | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| py-float | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| py-json | parse64 | 5360848 | 2 (-0: 2) | . | 5 | 3 | . | . | . | . | . | . |
| py-json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| python-rapidjson | parse64 | 5360848 | 2 (-0: 2) | 563 | 30255 | 3 | . | . | . | . | . | . |
| python-rapidjson | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| python-selftest | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| python-selftest | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rapidjson-fullprec | parse64 | 5360848 | 316 | 563 | 30824 | . | . | . | . | . | . | . |
| rapidjson-fullprec | print64 | 32429 | . | . | . | . | . | 20 | 16 | . | . | . |
| rapidjson | parse64 | 5360848 | 2269306 | 1445 | 30810 | . | . | . | . | . | . | . |
| rapidjson | print64 | 32429 | . | . | . | . | . | 20 | 16 | . | . | . |
| ruby-float | parse64 | 5360848 | 2886 | . | . | . | . | . | . | . | . | . |
| ruby-float | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| ruby-json | parse64 | 5360848 | 2888 | . | . | . | . | . | . | . | . | . |
| ruby-json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-lexical-core | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| rust-lexical-core | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| rust-lexical-core | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-lexical-core | print32 | 29389 | . | . | . | . | . | 30 | 61 | . | . | . |
| rust-ryu | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-ryu | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| rust-serde_json-float_roundtrip | parse64 | 5360848 | . | . | 30824 | . | . | . | . | . | . | . |
| rust-serde_json-float_roundtrip | parse32 | 5360848 | . | . | 2052394 | . | . | . | . | . | . | . |
| rust-serde_json-float_roundtrip | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-serde_json-float_roundtrip | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| rust-serde_json | parse64 | 5360848 | 2155223 | 22 | 30823 | . | . | . | . | . | . | . |
| rust-serde_json | parse32 | 5360848 | 5184 | . | 30845 | . | . | . | . | . | . | . |
| rust-serde_json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-serde_json | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| rust-simd-json | parse64 | 5360848 | 2 (-0: 2) | 61699 | 30824 | . | . | . | . | . | . | . |
| rust-simd-json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-std | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| rust-std | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| rust-std | print64 | 32429 | . | . | . | . | . | . | 7 | . | . | . |
| rust-std | print32 | 29389 | . | . | . | . | . | . | 62 | . | . | . |
| ryu-parse | parse64 | 5360848 | . | 1549223 | 35093 | . | . | . | . | . | . | . |
| ryu-parse | parse32 | 5360848 | . | 1119286 | 3679869 | . | . | . | . | . | . | . |
| ryu | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| ryu | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| sajson | parse64 | 5360848 | 2661907 | . | . | . | . | . | . | . | . | . |
| simdjson | parse64 | 5360848 | 2 (-0: 2) | 61699 | 30824 | . | . | . | . | . | . | . |
| simdjson | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| simplejson | parse64 | 5360848 | 2 (-0: 2) | . | 5 | . | . | . | . | . | . | . |
| simplejson | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| sqlite-cast | parse64 | 5360848 | 1023074 | . | . | . | . | . | . | . | . | . |
| sqlite-cast | print64 | 32429 | . | . | . | . | . | 14430 | 454 | . | . | . |
| ujson | parse64 | 5360848 | 2 (-0: 2) | . | 5 | 15 | . | . | . | . | . | . |
| ujson | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| yyjson | parse64 | 5360848 | 8 (-0: 2) | . | 30824 | . | . | . | . | . | . | . |
| yyjson | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| zig-std-sci | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| zig-std-sci | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| zig-std | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| zig-std | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| zig-std | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| zig-std | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |

\* range: rejection of valid input whose correct value overflows or underflows (INFO).

## Verdict per implementation

- **BUG-KNOWN** `cjson`: %1.15g printing does not round-trip - DaveGamble/cJSON#838
- **DOC** `cjson`: accepts 1., 01, trailing garbage
- **BUG-NEW** `dotnet-newtonsoft-json`: float rounds twice (findings/newtonsoft-json.md)
- **BUG-KNOWN** `dotnet-newtonsoft-json`: inherits #135582 printing
- **DOC** `dotnet-newtonsoft-json`: lenient grammar (.5, octal 010, hex, NaN)
- **BUG-KNOWN** `dotnet-system-text-json`: Utf8Parser exact ties at digit limit round up - dotnet/runtime#134839 / PR #138242
- **BUG-KNOWN** `dotnet-system-text-json`: inherits #135582 printing
- **BUG-KNOWN** `dotnet`: power-of-two ToString() not round-trip - dotnet/runtime#135582 (fixed 10.0.14)
- **OK** `double-conversion`: clean; drops sign of -0 when printing (EcmaScript rules)
- **OK** `dragonbox`: clean
- **OK** `fast_float`: clean
- **OK** `fmt`: clean
- **OK** `gawk`: clean
- **OK** `glibc-strtod`: clean
- **BUG-KNOWN** `go-encoding-json`: golang/go#82118 via strconv
- **BUG-NEW** `go-goccy-json`: float32 double rounding + rejects values rounding to MaxFloat32 (findings/goccy-go-json.md)
- **BUG-KNOWN** `go-goccy-json`: golang/go#82118 via strconv
- **BUG-NEW** `go-jsoniter`: float32 fast path misrounds (findings/json-iterator.md)
- **BUG-KNOWN** `go-jsoniter`: golang/go#82118
- **DOC** `go-jsoniter`: accepts +1
- **BUG-KNOWN** `go-strconv`: >800 integer digits -> wrong exponent - golang/go#82118 (fixed on master)
- **DOC** `jansson`: 'too big integer' for integers beyond json_int_t (documented)
- **DOC** `jansson`: %.17g printing (not shortest)
- **INFO** `jansson`: -0 -> +0; ' 1 ' accepted because the harness wraps input in [ ]
- **BUG-NEW** `java-gson`: float rounds twice (findings/gson.md)
- **DOC** `java-gson`: lenient grammar by default
- **DOC** `java-jackson-fast`: same as java-jackson
- **DOC** `java-jackson`: StreamReadConstraints.maxNumberLength=1000 rejects longer numbers
- **INFO** `java-jackson`: -0 -> +0 (integer token)
- **DOC** `java-jackson`: at-least-2-digits rule
- **DOC** `java-openjdk26`: at-least-2-digits rule only
- **BUG-KNOWN** `java-openjdk8`: Double/Float.toString not shortest - JDK-4511638 (fixed JDK 19)
- **BUG-KNOWN** `java-openjdk8`: 0.000...1eNNN -> Infinity - JDK-8043740 (fixed JDK 9)
- **DOC** `java-openjdk8`: Java's at-least-2-digits rule (4.9E-324)
- **DOC** `java-temurin21`: at-least-2-digits rule only (4.9E-324 for 5e-324)
- **DOC** `json-c`: non-strict tokener saturates out-of-range integers (JSON_TOKENER_STRICT errors instead)
- **DOC** `json-c`: accepts .5, 1., 01, NaN, Infinity, trailing garbage; %.17g printing
- **DOC** `libstdcxx-charconv`: range errors reported as errc::result_out_of_range (C++ [charconv.from.chars])
- **DOC** `libstdcxx-charconv`: plain to_chars picks fewest *characters*; fixed notation prints the exact integer (e.g. 55405766158595488) -> counted not-shortest; mandated by [charconv.to.chars]
- **INFO** `lua-5.4`: -0 -> integer 0
- **INFO** `lua-5.5`: -0 -> integer 0
- **DOC** `luajit`: by-design exponent limit STRSCAN_MAXEXP (2^20): 0e999999999 -> nil
- **DOC** `nlohmann-json`: Grisu2 writer not always shortest/closest; round-trips
- **INFO** `nlohmann-json`: -0 -> +0 (integer path)
- **OK** `node-Number`: clean (harness now maps NaN to rejection)
- **OK** `node-json`: clean
- **DOC** `node-parseFloat`: parses longest valid prefix by spec ('1_000' -> 1)
- **BUG-NEW** `numpy`: np.float32(str) rounds twice (findings/numpy.md)
- **BUG-KNOWN** `orjson`: bundled yyjson 0.13 trailing-zero misround (findings/yyjson.md)
- **INFO** `orjson`: -0 -> +0
- **OK** `perl-num`: clean
- **BUG-NEW** `php-float`: exponent clamped at 19999 (findings/php.md)
- **BUG-NEW** `php-json`: exponent clamp (findings/php.md)
- **INFO** `php-json`: -0 -> +0
- **OK** `py-float`: clean
- **DOC** `py-json`: accepts NaN/Infinity (documented)
- **DOC** `py-json`: int_max_str_digits (4300) limit
- **INFO** `py-json`: -0 -> +0 (Python int)
- **BUG-KNOWN** `python-rapidjson`: bundles RapidJSON: 0eNNN rejected (#2433)
- **DOC** `python-rapidjson`: accepts NaN/Infinity by default
- **INFO** `python-rapidjson`: -0 -> +0
- **OK** `python-selftest`: clean (full Tao run from the oracle step)
- **BUG-NEW** `rapidjson-fullprec`: digits beyond 768 truncated without sticky bit -> 1-ulp misrounds (findings/rapidjson.md)
- **BUG-KNOWN** `rapidjson-fullprec`: 0eNNN rejected - Tencent/rapidjson#2433
- **DOC** `rapidjson-fullprec`: Grisu2 writer not always shortest
- **INFO** `rapidjson-fullprec`: -0 -> +0
- **DOC** `rapidjson`: default mode documented as approximate (use kParseFullPrecisionFlag)
- **BUG-KNOWN** `rapidjson`: 0eNNN / 0.00E549 rejected 'Number too big' - Tencent/rapidjson#2433
- **DOC** `rapidjson`: Grisu2 writer: not always shortest/closest, always round-trips
- **BUG-NEW** `ruby-float`: digits after the 60th dropped -> misrounds; exponent clamp (findings/ruby.md)
- **BUG-NEW** `ruby-json`: same as ruby-float (findings/ruby.md)
- **INFO** `ruby-json`: -0 -> +0
- **BUG-NEW** `rust-lexical-core`: f32 output not always shortest (findings/lexical-core.md)
- **INFO** `rust-lexical-core`: ties resolved upward
- **OK** `rust-ryu`: clean
- **OK** `rust-serde_json-float_roundtrip`: clean (range rejections only)
- **DOC** `rust-serde_json`: default build documented as not correctly rounded (float_roundtrip); parse32 rounds twice
- **BUG-NEW** `rust-serde_json`: rejects finite values that round to f64::MAX (findings/serde_json.md)
- **DOC** `rust-simd-json`: integers outside i64/u64 rejected unless big-int-as-float feature
- **INFO** `rust-simd-json`: -0 -> +0
- **INFO** `rust-std`: print NOT_CLOSEST are exact ties resolved upward only
- **DOC** `ryu-parse`: experimental s2d/s2f: INPUT_TOO_LONG beyond 17/9 digits, accepts '-', '1e', '1.'
- **OK** `ryu`: clean
- **BUG-KNOWN** `sajson`: not correctly rounded, subnormals flushed, NaN for long input - chadaustin/sajson#10 (findings/sajson.md)
- **DOC** `simdjson`: BIGINT_ERROR for integers beyond 64 bits (documented)
- **INFO** `simdjson`: -0 -> +0 (integer path)
- **INFO** `simplejson`: -0 -> +0 (Python int)
- **DOC** `sqlite-cast`: SQLite documents ~15-digit fidelity; text->real up to 1 ulp off; prints up to 17 digits
- **DOC** `ujson`: lenient number grammar
- **INFO** `ujson`: -0 -> +0
- **BUG-KNOWN** `yyjson`: halfway + many trailing zeros rounds up; fixed on master 9ee90f91a8, unreleased (findings/yyjson.md)
- **INFO** `yyjson`: -0 -> +0
- **OK** `zig-std-sci`: clean
- **OK** `zig-std`: clean
