#!/usr/bin/env python3
"""DRIVER TEST harness (not a real implementation).
  faulty       : float()/repr() with injected faults (misround, reject, crash,
                 hang, malformed, non-shortest, non-closest, non-roundtrip)
  faulty-json  : float() but claims json grammar (-> PARSE_ACCEPT_INVALID)
  oracle-ref   : the oracle itself for parse64/32 and print64/32 (expect 0 findings;
                 exercises the binary32 paths)
"""
import json
import os
import struct
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "oracle"))
import oracle as O  # noqa: E402

IMPL = sys.argv[1]


def fbits(x):
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def dbl(b):
    return struct.unpack("<d", struct.pack("<Q", b))[0]


def faulty_parse(s):
    if s == "1e400":
        time.sleep(3600)
    if s == "123e-999999999":
        os._exit(3)
    if s == "0.2":
        return "err:injected"
    if s == "0.3":
        return "0xZZ"
    try:
        b = fbits(float(s))
    except Exception:
        return "err:ValueError"
    if s == "1e-400":
        return "err:range"
    if s == "0.1":
        b += 1
    return "0x%016x" % b


def faulty_print(h):
    b = int(h, 16)
    x = dbl(b)
    lo = b & 0xFF
    if lo == 0x11:
        return "%.17g" % x
    if lo == 0x22:
        r = repr(x)
        m, _, e = r.partition("e")
        i = max(i for i, c in enumerate(m) if c.isdigit())
        for d in (1, -1):
            nd = int(m[i]) + d
            if 0 <= nd <= 9:
                t = m[:i] + str(nd) + m[i + 1:] + (("e" + e) if e else "")
                if float(t) == x:
                    return t
        return r
    if lo == 0x33:
        return "%.6g" % x
    if lo == 0x44:
        return "err:nope"
    return repr(x)


def oracle_print(h, F):
    b = int(h, 16)
    if O.is_nan(b, F):
        return "nan"
    if O.is_inf(b, F):
        return "-inf" if b & F.signbit else "inf"
    r = O.shortest(b, F)
    return ("-" if b & F.signbit else "") + O.decimal_text(r["D"], r["K"])


def handle(req):
    op = req["op"]
    if op == "info":
        if IMPL == "oracle-ref":
            return {"impl": "oracle-ref (driver test)", "ops": ["parse64", "parse32", "print64", "print32"]}
        if IMPL == "faulty-json":
            return {"impl": "faulty-json (driver test)", "ops": ["parse64"], "grammar": "json"}
        return {"impl": "faulty (driver test)", "ops": ["parse64", "print64"]}
    if IMPL == "oracle-ref":
        F = O.F64 if op.endswith("64") else O.F32
        if op.startswith("parse"):
            out = []
            for s in req["s"]:
                b = O.parse(s, F)
                out.append("err:syntax" if b is None else O.to_hex(b, F))
            return {"r": out}
        return {"r": [oracle_print(h, F) for h in req["b"]]}
    if op == "parse64":
        if IMPL == "faulty-json":
            return {"r": ["0x%016x" % fbits(float(s)) if _ok(s) else "err:x" for s in req["s"]]}
        return {"r": [faulty_parse(s) for s in req["s"]]}
    if op == "print64":
        return {"r": [faulty_print(h) for h in req["b"]]}
    return {"error": "unsupported"}


def _ok(s):
    try:
        float(s)
        return True
    except Exception:
        return False


for line in sys.stdin:
    try:
        resp = handle(json.loads(line))
    except Exception as e:
        resp = {"error": repr(e)}
    sys.stdout.write(json.dumps(resp) + "\n")
    sys.stdout.flush()
