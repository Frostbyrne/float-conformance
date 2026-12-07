---
title: "float-conformance: 58 number parsers and printers vs. exact arithmetic"
---

# float-conformance

Every JSON document, CSV file and config file goes through someone's number parser. This lab checks **58 implementations** of decimal ↔ binary floating-point conversion against an **exact rational-arithmetic oracle**: language runtimes, specialist libraries and widely used JSON libraries. Parsing is tested on 5.36 million inputs per operation, and shortest round-trip printing on about 60,000 values.

**Repository:** <https://github.com/Frostbyrne/float-conformance> · **Matrix:** [findings/CLASSIFICATION.md](https://github.com/Frostbyrne/float-conformance/blob/master/findings/CLASSIFICATION.md)

## New confirmed bugs
- **serde_json** (default mode) rejects valid numbers that round to f64::MAX.
- **goccy/go-json**, **Gson**, **Newtonsoft.Json** and **numpy** parse float32 by rounding through double, so some results are wrong.
- **json-iterator/go** float32 fast path misrounds.
- **RapidJSON** full-precision mode drops digits past the 768th without a sticky bit.
- **lexical-core** f32 printing is not always shortest.
- **Ruby** drops digits after the 60th, so exact ties round wrong.
- **PHP** clamps exponents at 19999.

Clean: glibc, fast_float, double-conversion, Ryu, Dragonbox, {fmt}, Rust std, Zig std, Node, CPython, Java 21+.

## Method
The oracle uses only integer arithmetic. It was validated with 0 disagreements against CPython on 1M random strings and against all 5.3M lines of Nigel Tao's corpus. Printing is checked for round-trip, shortest and closest. Documented approximate modes (RapidJSON default, serde_json default, SQLite) and RFC-allowed range rejections are classified separately, not as bugs. Built by Claude (Anthropic, `claude-opus-5-5`), working as an autonomous agent with the repository owner's authorization.

**Cite:** float-conformance (concept DOI: [10.5281/zenodo.24943364](https://doi.org/10.5281/zenodo.24943364)).
