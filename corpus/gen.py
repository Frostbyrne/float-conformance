#!/usr/bin/env python3
"""Deterministic corpus generator for float-conformance.

Outputs (in corpus/):
  parse.jsonl    {"id","cls","s","b64","b32","json","core"}   valid numeric strings
  syntax.jsonl   {"id","s","b64","b32","json","core","note"}  implementation-defined
                 syntax (b64/b32 = value if accepted, null = no sensible value)
  print64.jsonl  {"id","cls","b","n","ref","tie"}   ref = shortest+closest (oracle)
  print32.jsonl  same for binary32
  tao.json       pinned Nigel Tao corpus manifest (driver streams third_party data)
  MANIFEST.json  counts + sha256

Expected values come only from oracle/oracle.py (exact integer arithmetic).
"""
import hashlib
import json
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "oracle"))
import oracle as O  # noqa: E402

SEED = 20261207
TAO_URL = "https://github.com/nigeltao/parse-number-fxx-test-data"
TAO_SHA = "55d79b184b7d8fac2e143e89dc19b766ec4e54b8"
TAO_DIR = os.path.join(ROOT, "third_party", "parse-number-fxx-test-data")

JSON_RE = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z")
CORE_RE = re.compile(r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z")


def json_ok(s):
    return bool(JSON_RE.match(s.strip(" \t\n\r")))


def core_ok(s):
    return bool(CORE_RE.match(s))


class Out:
    def __init__(self):
        self.parse, self.syntax, self.p64, self.p32 = [], [], [], []
        self.seen = set()
        self.seen_p = {64: set(), 32: set()}
        self.cnt = {}

    def add(self, cls, s):
        if s in self.seen:
            return
        self.seen.add(s)
        assert core_ok(s), s
        n = self.cnt[cls] = self.cnt.get(cls, 0) + 1
        self.parse.append({"id": "%s/%d" % (cls, n), "cls": cls, "s": s,
                           "b64": O.to_hex(O.parse(s, "f64"), "f64"),
                           "b32": O.to_hex(O.parse(s, "f32"), "f32"),
                           "json": json_ok(s), "core": True})

    def add_print(self, w, cls, b):
        F = O.F64 if w == 64 else O.F32
        if b in self.seen_p[w]:
            return
        self.seen_p[w].add(b)
        lst = self.p64 if w == 64 else self.p32
        rec = {"id": "%s/%d" % (cls, len(lst)), "cls": cls, "b": O.to_hex(b, F)}
        if O.is_nan(b, F) or O.is_inf(b, F):
            rec["cls"] = "nonfinite"
        else:
            r = O.shortest(b, F)
            rec.update({"n": r["n"], "ref": O.decimal_text(r["D"], r["K"]), "tie": r["tie"]})
        lst.append(rec)


# ---------------------------------------------------------------- text helpers

def dtext(D, K, style, neg=False):
    """JSON-valid text for D*10^K. style: sci | int | fixed"""
    sg = "-" if neg else ""
    if D == 0:
        return sg + "0"
    ds = str(D)
    if style == "int":
        return sg + ds + ("e%d" % K if K else "")
    if style == "fixed" and -400 <= K <= 30 and len(ds) + abs(K) < 1200:
        if K >= 0:
            return sg + ds + "0" * K
        p = len(ds) + K
        if p > 0:
            return sg + ds[:p] + "." + ds[p:]
        return sg + "0." + "0" * (-p) + ds
    e = K + len(ds) - 1
    return sg + ds[0] + ("." + ds[1:] if len(ds) > 1 else "") + "e%d" % e


def halfway_DK(b, F):
    """exact decimal of the midpoint between finite b and its successor"""
    _, m, q = O.decompose(b, F)
    hm, hq = 2 * m + 1, q - 1
    if hq >= 0:
        return hm << hq, 0
    return hm * 5 ** (-hq), hq


def strip(D, K):
    while D % 10 == 0 and D:
        D //= 10
        K += 1
    return D, K


def round_sig(D, K, n):
    """round D*10^K to n significant digits (half-even) -> (D', K')"""
    L = len(str(D))
    if L <= n:
        return D, K
    cut = L - n
    q, r = divmod(D, 10 ** cut)
    h = 5 * 10 ** (cut - 1)
    if r > h or (r == h and q % 2):
        q += 1
    return q, K + cut


EXTRA_K = [0, 1, 2, 4, 9, 16, 24, 49, 99, 199, 399, 799]   # extra digits = k+1


def halfway_variants(D, K, ks):
    """exact tie, '...5000..01' above, '...4999..9' below for each k"""
    out = [(D, K)]
    for k in ks:
        out.append((D * 10 ** (k + 1) + 1, K - k - 1))
        out.append((D * 10 ** (k + 1) - 1, K - k - 1))
    return out


# ------------------------------------------------------------------- sections

def gen_halfway(o, rng):
    styles = ["sci", "int", "fixed"]
    for w, F in ((64, O.F64), (32, O.F32)):
        emax = (1 << F.ebits) - 2
        per = 1 if w == 64 else 8
        for e in range(0, emax + 1):
            ms = [rng.getrandbits(F.P - 1) for _ in range(per)]
            if e % 64 == 0 or e in (0, 1, emax) or w == 32:
                ms += [0, F.fracmask]
            for m in ms:
                b = (e << (F.P - 1)) | m
                D, K = halfway_DK(b, F)
                ks = rng.sample(EXTRA_K, 2)
                for (d, k) in halfway_variants(D, K, ks):
                    d, k = strip(d, k)
                    o.add("halfway%d" % w, dtext(d, k, rng.choice(styles)))
                o.add_print(w, "halfway-neighbour", b)
                if b + 1 < F.inf:
                    o.add_print(w, "halfway-neighbour", b + 1)


def gen_boundaries(o, rng):
    for w, F in ((64, O.F64), (32, O.F32)):
        minsub, maxsub = 1, F.fracmask
        minnorm, maxfin = F.hidden, F.inf - 1
        one = (F.bias) << (F.P - 1)
        for b in (minsub, maxsub, minnorm, maxfin, one, minsub + 1, minnorm + 1, maxfin - 1):
            D, K = O.exact_decimal(b, F)
            r = O.shortest(b, F)
            for n in (r["n"], F.maxdig, F.maxdig + 1, 25, 40):
                d, k = strip(*round_sig(D, K, n))
                o.add("boundary%d" % w, dtext(d, k, "sci"))
            o.add("boundary%d" % w, dtext(D, K, "sci"))
            o.add("boundary%d" % w, dtext(D, K, "sci", neg=True))
        # halfway points: 0|minsub, maxsub|minnorm, maxfin|overflow threshold
        for b in (0, maxsub, maxfin, minnorm - 1 + 1, one - 1):
            D, K = halfway_DK(b, F)
            for (d, k) in halfway_variants(D, K, [0, 9, 99, 799]):
                d, k = strip(d, k)
                o.add("boundary%d" % w, dtext(d, k, "sci"))
                for n in (F.maxdig, F.maxdig + 1, 20, 30):
                    d2, k2 = strip(*round_sig(d, k, n))
                    o.add("boundary%d" % w, dtext(d2, k2, "sci"))
    famous = [
        "2.2250738585072011e-308", "2.2250738585072012e-308", "2.2250738585072014e-308",
        "2.225073858507201136057409796709131975934819546351645648e-308",
        "4.9406564584124654e-324", "2.4703282292062327e-324", "2.4703282292062328e-324",
        "1.7976931348623157e308", "1.7976931348623158e308", "1.7976931348623159e308",
        "9007199254740993", "9007199254740992.5", "9007199254740993.0000000001",
        "0.1", "0.2", "0.3", "1e23", "8.98846567431158e307", "5e-324", "3e-324",
        "3.4028235677973366e38", "3.4028235677973362e38", "3.4028234664e38", "3.4028235e38",
        "3.40282356779733661637539395458142568448e38",
        "7.006492321624085e-46", "7.006492321624086e-46", "1.17549435e-38",
        "1.1754942807573643e-38", "1.401298464324817e-45", "1.4e-45", "7e-46",
        "0.500000000000000166533453693773481063544750213623046875",
        "3.518437208883201171875e13", "62.5364939768271845828", "8.10109172351e-10",
        "1.00000005960464477550", "7.7071415537864938e-45",
        "1448997445238699", "2.4703282292062327208828439643411068618252990130716238221279284125033775364e-324",
    ]
    for s in famous:
        o.add("famous", s)


def gen_long(o, rng):
    F = O.F64
    pts = []
    for w, FF in ((64, O.F64), (32, O.F32)):
        one = FF.bias << (FF.P - 1)
        pts += [(FF, one), (FF, one + 12345), (FF, 0), (FF, FF.fracmask), (FF, FF.inf - 1),
                (FF, FF.hidden + 7), (FF, (FF.bias + 40) << (FF.P - 1) | 0x5a5a5),
                (FF, (FF.bias - 40) << (FF.P - 1) | 0x3c3c3)]
    for FF, b in pts:
        D, K = halfway_DK(b, FF)
        ds = str(D)
        for N in (100, 800, 2000, 20000):
            vs = []
            if len(ds) <= N:
                vs.append((D * 10 ** (N - len(ds)), K - (N - len(ds))))          # exact tie, N digits
            if len(ds) <= N - 1:
                pad = N - 1 - len(ds)
                vs.append((D * 10 ** (pad + 1) + 1, K - pad - 1))                 # ..5000..01
                vs.append((D * 10 ** (pad + 1) - 1, K - pad - 1))                 # ..4999..9
            for d, k in vs:
                # keep trailing zeros: the length is the point
                s = str(d)
                e = k + len(s) - 1
                o.add("long", s[0] + "." + s[1:] + "e%d" % e)
    for N in (100, 800, 2000, 20000):
        o.add("long", "0." + "0" * N + "1")
        o.add("long", "1" + "0" * N)
        o.add("long", "1." + "0" * N + "1")
        o.add("long", "0." + "9" * N)
        o.add("long", "1" + "0" * N + "e-%d" % N)
        o.add("long", "0." + "0" * N + "1e%d" % (N + 1))


def gen_random(o, rng):
    for _ in range(10000):
        b = rng.getrandbits(64)
        F = O.F64
        if O.is_nan(b, F) or O.is_inf(b, F):
            continue
        neg = bool(b & F.signbit)
        D, K = O.exact_decimal(b, F)
        if D:
            d, k = strip(*round_sig(D, K, 17))
            o.add("random64-17", dtext(d, k, "sci", neg))
        r = O.shortest(b & ~F.signbit, F)
        o.add("random64-short", dtext(r["D"], r["K"], rng.choice(["sci", "fixed", "int"]), neg))
    for _ in range(5000):
        b = rng.getrandbits(32)
        F = O.F32
        if O.is_nan(b, F) or O.is_inf(b, F):
            continue
        neg = bool(b & F.signbit)
        D, K = O.exact_decimal(b, F)
        if D:
            d, k = strip(*round_sig(D, K, 9))
            o.add("random32-9", dtext(d, k, "sci", neg))
        r = O.shortest(b & ~F.signbit, F)
        o.add("random32-short", dtext(r["D"], r["K"], rng.choice(["sci", "fixed"]), neg))
    for _ in range(10000):
        L = rng.choice([rng.randint(1, 19), rng.randint(1, 19), rng.randint(20, 40)])
        D = rng.randint(10 ** (L - 1), 10 ** L - 1)
        K = rng.choice([rng.randint(-345, 310), rng.randint(-60, 40), rng.randint(-50, 45)])
        o.add("random-decimal", dtext(D, K, rng.choice(["sci", "fixed", "int"]), rng.random() < 0.3))


def gen_extremes(o):
    for s in ["1e-400", "1e400", "-1e400", "-1e-400", "0e999999999", "0e-999999999",
              "123e-999999999", "123e999999999", "1e99999999999999999999",
              "1e-99999999999999999999", "0.0e99999999999999999999", "-0e999999999",
              "1e-2147483649", "1e2147483648", "1e-2147483648", "1e2147483647",
              "1e4294967296", "1e-4294967296", "1e9223372036854775808", "1e-9223372036854775809",
              "1e18446744073709551616", "0", "-0", "0.0", "-0.0", "0e0", "-0E-0",
              "1e308", "1e309", "1e-324", "1e-323", "1e38", "1e39", "1e-45", "1e-46",
              "3e-324", "2e-324", "1E+308", "1E-308", "1e000000000000000000001",
              "1" + "0" * 400 + "e-400", "0." + "0" * 400 + "1e401",
              "1" + "0" * 5000 + "e-5000", "1e" + "0" * 5000 + "1",
              "1e-" + "9" * 30, "1e" + "9" * 30]:
        o.add("extreme", s)


SYNTAX = [
    ("+1", "leading plus"), ("+0.5e1", "leading plus"), ("-+1", "double sign"),
    (".5", "no int part"), ("-.5", "no int part"), ("5.", "no frac digits"), ("5.e3", "no frac digits"),
    (".e1", "no digits"), (".", "dot only"), ("", "empty"), ("-", "sign only"), ("+", "sign only"),
    ("01", "leading zero"), ("00.5", "leading zero"), ("-01.5", "leading zero"), ("0001e2", "leading zero"),
    ("1e", "empty exponent"), ("1e+", "empty exponent"), ("1E-", "empty exponent"), ("e5", "no mantissa"),
    ("1.5e+5.5", "fractional exponent"), ("1..2", "two dots"), ("1.2.3", "two dots"), ("1e5e5", "two exponents"),
    ("0x1p-1074", "hex float"), ("0x1.fffffffffffffp1023", "hex float"), ("0x1.8p1", "hex float"),
    ("0X1P0", "hex float"), ("0x10", "hex integer"), ("-0x1p-1", "hex float"), ("0x.8p1", "hex float"),
    ("inf", "infinity"), ("-inf", "infinity"), ("+inf", "infinity"), ("Infinity", "infinity"),
    ("-Infinity", "infinity"), ("INF", "infinity"), ("infinity", "infinity"), ("∞", "infinity"),
    ("nan", "nan"), ("NaN", "nan"), ("-nan", "nan"), ("NAN", "nan"), ("nan(123)", "nan payload"),
    ("1_000", "underscore"), ("1_0.5", "underscore"), ("1.0_5", "underscore"), ("1e1_0", "underscore"),
    ("_1", "underscore"), ("1_", "underscore"), ("1__0", "underscore"),
    (" 1", "leading space"), ("1 ", "trailing space"), ("\t1\n", "tab/newline"), (" 1", "nbsp"),
    ("1.5f", "type suffix"), ("1.5d", "type suffix"), ("1.5F", "type suffix"), ("1.5D", "type suffix"),
    ("1.5L", "type suffix"), ("1.5m", "type suffix"),
    ("1,5", "comma decimal"), ("1,000.5", "thousands sep"), ("1'000", "thousands sep"),
    ("٣", "arabic-indic digit"), ("１", "fullwidth digit"), ("1e５", "fullwidth digit"),
    ("−1", "unicode minus"), ("1·5", "middle dot"),
    ("0.", "no frac digits"), ("-0.", "no frac digits"), ("1E5", "upper E (valid json)"),
    ("1e05", "leading zero exponent (valid json)"), ("1.0e+0005", "leading zero exponent (valid json)"),
    ("-0", "negative zero (valid json)"), ("1e-0", "valid json"), ("1E+2", "valid json"),
    ("0e0", "valid json"), ("-1.5E-3", "valid json"),
    ("\x001", "NUL"), ("1\x00", "NUL"), ("0b101", "binary literal"), ("0o17", "octal literal"),
    ("1/2", "fraction"), ("1e+-5", "double exponent sign"), ("- 1", "space after sign"),
]

WS = " \t\n\r"


def lenient_value(s, w):
    F = O.F64 if w == 64 else O.F32
    t = s.strip(WS)
    if t != t.strip():
        return None
    if re.fullmatch(r"[+-]?[0-9]+(_[0-9]+)*(\.[0-9]+(_[0-9]+)*)?([eE][+-]?[0-9]+(_[0-9]+)*)?", t):
        t = t.replace("_", "")
    if re.fullmatch(r"[+-]?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][+-]?[0-9]+)?[fFdD]", t):
        t = t[:-1]
    if re.fullmatch(r"[+-]?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][+-]?[0-9]+)?", t) or \
            re.fullmatch(r"[+-]?0[xX][0-9a-fA-F]*\.?[0-9a-fA-F]*([pP][+-]?[0-9]+)?", t) or \
            re.fullmatch(r"[+-]?(inf|infinity|nan)", t, re.I):
        b = O.parse(t, F)
        return None if b is None else O.to_hex(b, F)
    if re.fullmatch(r"[+-]?∞", t):
        return O.to_hex((F.signbit if t[0] == "-" else 0) | F.inf, F)
    return None


def gen_syntax(o):
    tao_nonjson = []
    for i, (s, note) in enumerate(SYNTAX):
        o.syntax.append({"id": "syntax/%d" % i, "s": s, "note": note,
                         "b64": lenient_value(s, 64), "b32": lenient_value(s, 32),
                         "json": json_ok(s), "core": core_ok(s)})


def gen_print(o, rng):
    for w, F in ((64, O.F64), (32, O.F32)):
        n = 0
        while n < 20000:
            b = rng.getrandbits(F.width)
            if O.is_nan(b, F) or O.is_inf(b, F):
                continue
            o.add_print(w, "random", b)
            n += 1
        for e in range(F.qmin, F.qmax + F.P):
            # 2^e
            if e < F.qmin + F.P - 1:
                b = 1 << (e - F.qmin)
            else:
                b = (e - (F.qmin + F.P - 1) + 1) << (F.P - 1)
            o.add_print(w, "pow2", b)
        for k in range(-330, 310):
            b = O.parse("1e%d" % k, F)
            if 0 < b < F.inf:
                o.add_print(w, "pow10", b)
                if b + 1 < F.inf:
                    o.add_print(w, "pow10", b + 1)
                o.add_print(w, "pow10", b - 1)
        for b in list(range(1, 65)) + list(range(F.fracmask - 63, F.hidden + 65)):
            o.add_print(w, "subnormal", b)
        for _ in range(2000):
            o.add_print(w, "subnormal", rng.randint(1, F.fracmask))
        for i in range(1, 101):
            o.add_print(w, "integer", O.parse(str(i), F))
        for s in ["0.1", "0.2", "0.3", "1e23", "1e21", "1e22", "123456789", "5e-324", "1e-7",
                  "1e-6", "1e-5", "1e15", "1e16", "1e17", "9007199254740993"]:
            o.add_print(w, "misc", O.parse(s, F))
        o.add_print(w, "misc", F.inf - 1)
        o.add_print(w, "zero", 0)
        o.add_print(w, "zero", F.signbit)
        for b in (F.inf, F.signbit | F.inf, F.nan):
            o.add_print(w, "nonfinite", b)
        lst = o.p64 if w == 64 else o.p32
        for rec in list(lst[:2000]):        # negative copies of some
            if rec["cls"] != "nonfinite":
                o.add_print(w, "negative", int(rec["b"], 16) | F.signbit)


def ensure_tao():
    if not os.path.isdir(TAO_DIR):
        os.makedirs(os.path.dirname(TAO_DIR), exist_ok=True)
        subprocess.check_call(["git", "clone", "-q", TAO_URL, TAO_DIR])
    head = subprocess.check_output(["git", "-C", TAO_DIR, "rev-parse", "HEAD"]).decode().strip()
    if head != TAO_SHA:
        subprocess.check_call(["git", "-C", TAO_DIR, "checkout", "-q", TAO_SHA])
    files = sorted(f for f in os.listdir(os.path.join(TAO_DIR, "data")) if f.endswith(".txt"))
    man = {"url": TAO_URL, "sha": TAO_SHA, "dir": "third_party/parse-number-fxx-test-data/data",
           "format": "f16hex f32hex f64hex string", "files": {}}
    for fn in files:
        with open(os.path.join(TAO_DIR, "data", fn), "rb") as f:
            data = f.read()
        man["files"][fn] = {"lines": data.count(b"\n"), "sha256": hashlib.sha256(data).hexdigest()}
    return man


def dump(path, rows):
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    rng = random.Random(SEED)
    o = Out()
    gen_halfway(o, rng)
    gen_boundaries(o, rng)
    gen_long(o, rng)
    gen_random(o, rng)
    gen_extremes(o)
    gen_syntax(o)
    gen_print(o, rng)
    tao = ensure_tao()
    with open(os.path.join(HERE, "tao.json"), "w") as f:
        json.dump(tao, f, indent=1)
    man = {"seed": SEED, "files": {}, "parse_classes": {}, "print64_classes": {}, "print32_classes": {},
           "tao_lines": sum(v["lines"] for v in tao["files"].values()), "tao_sha": TAO_SHA}
    for name, rows in (("parse.jsonl", o.parse), ("syntax.jsonl", o.syntax),
                       ("print64.jsonl", o.p64), ("print32.jsonl", o.p32)):
        man["files"][name] = {"rows": len(rows), "sha256": dump(os.path.join(HERE, name), rows)}
    for r in o.parse:
        man["parse_classes"][r["cls"]] = man["parse_classes"].get(r["cls"], 0) + 1
    for key, rows in (("print64_classes", o.p64), ("print32_classes", o.p32)):
        for r in rows:
            man[key][r["cls"]] = man[key].get(r["cls"], 0) + 1
    man["parse_nonjson"] = sum(1 for r in o.parse if not r["json"])
    with open(os.path.join(HERE, "MANIFEST.json"), "w") as f:
        json.dump(man, f, indent=1)
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
