#!/usr/bin/env python3
"""Build findings/CLASSIFICATION.md from results/*.summary.json + results/*.jsonl and the
hand-written per-impl classification below.  Usage: python3 findings/make_classification.py [RESULTS]"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results")
CATS = ["PARSE_MISROUND", "PARSE_REJECT", "PARSE_REJECT_RANGE", "PARSE_ACCEPT_INVALID",
        "PRINT_NOT_ROUNDTRIP", "PRINT_NOT_SHORTEST", "PRINT_NOT_CLOSEST", "ERROR", "CRASH", "TIMEOUT"]
SH = dict(zip(CATS, ["misround", "reject", "range*", "acc-inv", "NOT_RT", "not-short", "not-close",
                     "error", "crash", "timeout"]))

# Per impl: list of (verdict, text). Verdicts: BUG-NEW, BUG-KNOWN, DOC (documented/by design),
# INFO (informational: range limits, tie direction, -0 via integer path, harness wrapping).
C = {
 "glibc-strtod": [("OK", "clean")],
 "fast_float": [("OK", "clean")],
 "double-conversion": [("OK", "clean; drops sign of -0 when printing (EcmaScript rules)")],
 "ryu": [("OK", "clean")], "dragonbox": [("OK", "clean")], "fmt": [("OK", "clean")],
 "rust-ryu": [("OK", "clean")], "zig-std": [("OK", "clean")], "zig-std-sci": [("OK", "clean")],
 "perl-num": [("OK", "clean")], "gawk": [("OK", "clean")], "py-float": [("OK", "clean")],
 "python-selftest": [("OK", "clean (full Tao run from the oracle step)")],
 "node-json": [("OK", "clean")],
 "libstdcxx-charconv": [("DOC", "range errors reported as errc::result_out_of_range (C++ [charconv.from.chars])"),
                        ("DOC", "plain to_chars picks fewest *characters*; fixed notation prints the exact integer "
                                "(e.g. 55405766158595488) -> counted not-shortest; mandated by [charconv.to.chars]")],
 "ryu-parse": [("DOC", "experimental s2d/s2f: INPUT_TOO_LONG beyond 17/9 digits, accepts '-', '1e', '1.'")],
 "rapidjson": [("DOC", "default mode documented as approximate (use kParseFullPrecisionFlag)"),
               ("BUG-KNOWN", "0eNNN / 0.00E549 rejected 'Number too big' - Tencent/rapidjson#2433"),
               ("DOC", "Grisu2 writer: not always shortest/closest, always round-trips")],
 "rapidjson-fullprec": [("BUG-NEW", "digits beyond 768 truncated without sticky bit -> 1-ulp misrounds (findings/rapidjson.md)"),
                        ("BUG-KNOWN", "0eNNN rejected - Tencent/rapidjson#2433"),
                        ("DOC", "Grisu2 writer not always shortest"), ("INFO", "-0 -> +0")],
 "python-rapidjson": [("BUG-KNOWN", "bundles RapidJSON: 0eNNN rejected (#2433)"), ("DOC", "accepts NaN/Infinity by default"),
                      ("INFO", "-0 -> +0")],
 "nlohmann-json": [("DOC", "Grisu2 writer not always shortest/closest; round-trips"), ("INFO", "-0 -> +0 (integer path)")],
 "simdjson": [("DOC", "BIGINT_ERROR for integers beyond 64 bits (documented)"), ("INFO", "-0 -> +0 (integer path)")],
 "yyjson": [("BUG-KNOWN", "halfway + many trailing zeros rounds up; fixed on master 9ee90f91a8, unreleased (findings/yyjson.md)"),
            ("INFO", "-0 -> +0")],
 "orjson": [("BUG-KNOWN", "bundled yyjson 0.13 trailing-zero misround (findings/yyjson.md)"), ("INFO", "-0 -> +0")],
 "cjson": [("BUG-KNOWN", "%1.15g printing does not round-trip - DaveGamble/cJSON#838"),
           ("DOC", "accepts 1., 01, trailing garbage")],
 "jansson": [("DOC", "'too big integer' for integers beyond json_int_t (documented)"), ("DOC", "%.17g printing (not shortest)"),
             ("INFO", "-0 -> +0; ' 1 ' accepted because the harness wraps input in [ ]")],
 "json-c": [("DOC", "non-strict tokener saturates out-of-range integers (JSON_TOKENER_STRICT errors instead)"),
            ("DOC", "accepts .5, 1., 01, NaN, Infinity, trailing garbage; %.17g printing")],
 "sajson": [("BUG-KNOWN", "not correctly rounded, subnormals flushed, NaN for long input - chadaustin/sajson#10 (findings/sajson.md)")],
 "node-Number": [("OK", "clean (harness now maps NaN to rejection)")],
 "node-parseFloat": [("DOC", "parses longest valid prefix by spec ('1_000' -> 1)")],
 "py-json": [("DOC", "accepts NaN/Infinity (documented)"), ("DOC", "int_max_str_digits (4300) limit"), ("INFO", "-0 -> +0 (Python int)")],
 "simplejson": [("INFO", "-0 -> +0 (Python int)")],
 "ujson": [("DOC", "lenient number grammar"), ("INFO", "-0 -> +0")],
 "numpy": [("BUG-NEW", "np.float32(str) rounds twice (findings/numpy.md)")],
 "java-openjdk8": [("BUG-KNOWN", "Double/Float.toString not shortest - JDK-4511638 (fixed JDK 19)"),
                   ("BUG-KNOWN", "0.000...1eNNN -> Infinity - JDK-8043740 (fixed JDK 9)"),
                   ("DOC", "Java's at-least-2-digits rule (4.9E-324)")],
 "java-temurin21": [("DOC", "at-least-2-digits rule only (4.9E-324 for 5e-324)")],
 "java-openjdk26": [("DOC", "at-least-2-digits rule only")],
 "java-jackson": [("DOC", "StreamReadConstraints.maxNumberLength=1000 rejects longer numbers"),
                  ("INFO", "-0 -> +0 (integer token)"), ("DOC", "at-least-2-digits rule")],
 "java-jackson-fast": [("DOC", "same as java-jackson")],
 "java-gson": [("BUG-NEW", "float rounds twice (findings/gson.md)"), ("DOC", "lenient grammar by default")],
 "dotnet": [("BUG-KNOWN", "power-of-two ToString() not round-trip - dotnet/runtime#135582 (fixed 10.0.14)")],
 "dotnet-system-text-json": [("BUG-KNOWN", "Utf8Parser exact ties at digit limit round up - dotnet/runtime#134839 / PR #138242"),
                             ("BUG-KNOWN", "inherits #135582 printing")],
 "dotnet-newtonsoft-json": [("BUG-NEW", "float rounds twice (findings/newtonsoft-json.md)"), ("BUG-KNOWN", "inherits #135582 printing"),
                            ("DOC", "lenient grammar (.5, octal 010, hex, NaN)")],
 "zig-std": [("OK", "clean")],
 "lua-5.5": [("INFO", "-0 -> integer 0")], "lua-5.4": [("INFO", "-0 -> integer 0")],
 "luajit": [("DOC", "by-design exponent limit STRSCAN_MAXEXP (2^20): 0e999999999 -> nil")],
 "php-float": [("BUG-NEW", "exponent clamped at 19999 (findings/php.md)")],
 "php-json": [("BUG-NEW", "exponent clamp (findings/php.md)"), ("INFO", "-0 -> +0")],
 "ruby-float": [("BUG-NEW", "digits after the 60th dropped -> misrounds; exponent clamp (findings/ruby.md)")],
 "ruby-json": [("BUG-NEW", "same as ruby-float (findings/ruby.md)"), ("INFO", "-0 -> +0")],
 "sqlite-cast": [("DOC", "SQLite documents ~15-digit fidelity; text->real up to 1 ulp off; prints up to 17 digits")],
 "rust-std": [("INFO", "print NOT_CLOSEST are exact ties resolved upward only")],
 "rust-serde_json": [("DOC", "default build documented as not correctly rounded (float_roundtrip); parse32 rounds twice"),
                     ("BUG-NEW", "rejects finite values that round to f64::MAX (findings/serde_json.md)")],
 "rust-serde_json-float_roundtrip": [("OK", "clean (range rejections only)")],
 "rust-simd-json": [("DOC", "integers outside i64/u64 rejected unless big-int-as-float feature"), ("INFO", "-0 -> +0")],
 "rust-lexical-core": [("BUG-NEW", "f32 output not always shortest (findings/lexical-core.md)"), ("INFO", "ties resolved upward")],
 "go-strconv": [("BUG-KNOWN", ">800 integer digits -> wrong exponent - golang/go#82118 (fixed on master)")],
 "go-encoding-json": [("BUG-KNOWN", "golang/go#82118 via strconv")],
 "go-goccy-json": [("BUG-NEW", "float32 double rounding + rejects values rounding to MaxFloat32 (findings/goccy-go-json.md)"),
                   ("BUG-KNOWN", "golang/go#82118 via strconv")],
 "go-jsoniter": [("BUG-NEW", "float32 fast path misrounds (findings/json-iterator.md)"), ("BUG-KNOWN", "golang/go#82118"),
                 ("DOC", "accepts +1")],
}

sums = []
for p in sorted(glob.glob(os.path.join(RES, "*.summary.json"))):
    s = json.load(open(p))
    if "fatal" in s:
        sums.append(s); continue
    sz = {}
    jl = p[:-len(".summary.json")] + ".jsonl"
    if os.path.exists(jl):
        for l in open(jl):
            r = json.loads(l)
            if r.get("why") == "signed zero":
                sz[r["op"]] = sz.get(r["op"], 0) + 1
    s["_sz"] = sz
    sums.append(s)

L = ["# Classification of findings", "",
     "Source: `%s` (driver/run.py). Verdicts: **BUG-NEW** confirmed bug, no upstream report found; "
     "**BUG-KNOWN** confirmed and already reported/fixed upstream; **DOC** documented or by-design "
     "behaviour; **INFO** informational (range limits allowed by RFC 8259 / from_chars, tie direction, "
     "`-0` read through an integer type, harness wrapping); **OK** nothing to report." % os.path.relpath(RES, ROOT), "",
     "`-0`: several JSON libraries and Lua/Perl/PHP read the literal `-0` as an integer and return +0. RFC 8259 "
     "does not define a value for `-0`, so these are counted as PARSE_MISROUND by the driver (reason "
     "`signed zero`, shown separately below as `(-0: n)`) but classified INFO.", "",
     "| impl | op | tested | " + " | ".join(SH[c] for c in CATS) + " |", "|" + "---|" * (3 + len(CATS))]
for s in sums:
    if "fatal" in s:
        L.append("| %s | FATAL %s |" % (s["impl"], s["fatal"])); continue
    for op in s.get("ops", []):
        c = s.get("counts", {}).get(op, {})
        t = sum(s.get("tested", {}).get(op, {}).values())
        cells = []
        for k in CATS:
            v = c.get(k, 0)
            cell = str(v) if v else "."
            if k == "PARSE_MISROUND" and s["_sz"].get(op):
                cell += " (-0: %d)" % s["_sz"][op]
            cells.append(cell)
        L.append("| %s | %s | %d | %s |" % (s["impl"], op, t, " | ".join(cells)))
L += ["", "\\* range: rejection of valid input whose correct value overflows or underflows (INFO).", "",
      "## Verdict per implementation", ""]
for s in sums:
    for v, txt in C.get(s["impl"], [("?", "not classified")]):
        L.append("- **%s** `%s`: %s" % (v, s["impl"], txt))
open(os.path.join(ROOT, "findings", "CLASSIFICATION.md"), "w").write("\n".join(L) + "\n")
print("wrote findings/CLASSIFICATION.md (%d impls)" % len(sums))
