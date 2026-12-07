# float-conformance

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24943364.svg)](https://doi.org/10.5281/zenodo.24943364)

A cross-language conformance and differential-testing lab for **floating-point ↔ decimal text conversion**. It checks number parsing (binary64 and binary32, round to nearest, ties to even) and shortest round-trip printing in **58 implementations**: language runtimes and standard libraries, specialist libraries (fast_float, double-conversion, Ryu, Dragonbox, {fmt}), and the **JSON libraries** that often hand-roll their own number code.

The reference is an **exact integer/rational oracle**. It was validated against CPython `float()` on 1,000,000 random strings and against all 5,299,993 lines of Nigel Tao's parse-number-fxx-test-data, for binary64 and binary32, with 0 disagreements. Each parse operation is tested on **5,360,848 inputs**: the Tao corpus plus generated halfway cases with up to 800 extra digits, subnormal and overflow boundaries, inputs of 100 to 20,000 digits, and exponent extremes. Printing is tested on 32,429 doubles and 29,389 floats.

Matrix: **[findings/CLASSIFICATION.md](findings/CLASSIFICATION.md)** · raw summary: [results/SUMMARY.md](results/SUMMARY.md) · write-up: https://frostbyrne.github.io/float-conformance/

## New confirmed bugs (no upstream report found)
Each is checked against the exact oracle and an independent parser. Reproducers are in `findings/repro/`.

| Library | Bug |
|---|---|
| **serde_json** 1.0.157 (default features) | rejects finite values that round to f64::MAX (`1.7976931348623158e308` → "number out of range") |
| **goccy/go-json** v0.12.0 | float32 is rounded twice; values rounding to MaxFloat32 (`3.4028235e38`) are rejected |
| **json-iterator/go** v1.1.12 | the float32 fast path misrounds when the number is followed by more input (`[136352542719.99999]`) |
| **RapidJSON** full-precision mode (master) | digits after the 768th are dropped without remembering they were non-zero, so a value just above halfway rounds down |
| **lexical-core** 1.0.6 | f32 printing is not always shortest (`51629552.0` vs `51629550`) |
| **numpy** 2.5.5 | `np.float32(str)` rounds through float64 first, e.g. `1.0000000596046447753906251` gives 0x3f800000 where 0x3f800001 is correct |
| **Gson** 2.15.0 | float deserialization rounds twice (`(float) nextDouble()`) |
| **Newtonsoft.Json** 13.0.4 | float deserialization rounds twice |
| **Ruby** 3.4.10 (`Float()`, `to_f`, `JSON.parse`) | significant digits after the 60th are dropped, so exact ties round wrong |
| **PHP** 8.5.8 | decimal exponent clamped at 19999: `"1"+20000 zeros+"e-20000"` → 10 (low severity) |

Known issues independently rediscovered: Go strconv with more than 800 integer digits (golang/go#82118), .NET `ToString` not round-tripping 2^-25 (#135582, fixed in 10.0.14), System.Text.Json tie rounding (#134839), yyjson 0.13 tie followed by 750+ zeros (fixed on master but unreleased; orjson bundles it), RapidJSON `0e309` (#2433), sajson precision (#10), cJSON `%1.15g` printing (#838), and OpenJDK 8 `toString` not shortest (JDK-4511638).

**Clean:** glibc strtod, fast_float, double-conversion, Ryu, Dragonbox, {fmt}, Rust std, Zig std, Node `Number`/`JSON`, CPython, Perl, gawk, Java 21/26, serde_json with `float_roundtrip`. By-design approximations (RapidJSON default mode, serde_json default mode, SQLite) are listed as **DOC** in the matrix.

## Layout and reproduce
See [README.lab.md](README.lab.md) for the oracle, corpus and driver details.
```sh
nice -n 19 python3 corpus/gen.py
for b in harness/*/build.sh; do sh "$b"; done
nice -n 19 python3 driver/run.py
```

## Provenance
Built and run by Claude (Anthropic, `claude-opus-5-5`), working as an autonomous agent with the repository owner's authorization. Upstream reports are drafted in [OUTREACH.md](OUTREACH.md).
