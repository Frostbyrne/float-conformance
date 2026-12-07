#!/usr/bin/env python3
"""float-conformance harness: CPython float()/repr(), json, simplejson, orjson,
ujson, python-rapidjson, numpy.  argv[1] selects the implementation.

JSON libraries: parse64 parses "[" + s + "]" with the library's normal loads();
an int result (integer literal) is converted with float(int) (correctly rounded;
OverflowError -> err).  print64 serializes [x] with the library's dumps() and
strips the brackets.
"""
import json
import platform
import struct
import sys

IMPL = sys.argv[1] if len(sys.argv) > 1 else "py-float"


def bits64(x):
    return "0x%016x" % struct.unpack("<Q", struct.pack("<d", float(x)))[0]


def from64(h):
    return struct.unpack("<d", struct.pack("<Q", int(h, 16)))[0]


def err(e):
    msg = str(e).replace("\n", " ").replace("\r", " ")[:120]
    return "err:%s: %s" % (type(e).__name__, msg)


def unwrap(v):
    if not isinstance(v, list) or len(v) != 1:
        raise ValueError("not a one-element array")
    v = v[0]
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError("not a number: %s" % type(v).__name__)
    return float(v)


def strip_array(t):
    if isinstance(t, bytes):
        t = t.decode()
    t = t.strip()
    if not (t.startswith("[") and t.endswith("]")):
        raise ValueError("unexpected serialization %r" % t[:60])
    return t[1:-1].strip()


def make():
    """Return (impl_string, grammar, {op: fn})."""
    pyv = "CPython %s" % platform.python_version()
    if IMPL == "py-float":
        return ("%s float()/repr()" % pyv, "general",
                {"parse64": lambda s: bits64(float(s)),
                 "print64": lambda h: repr(from64(h))})
    if IMPL == "py-json":
        return ("%s json (stdlib)" % pyv, "json",
                {"parse64": lambda s: bits64(unwrap(json.loads("[" + s + "]"))),
                 "print64": lambda h: strip_array(json.dumps([from64(h)]))})
    if IMPL == "simplejson":
        import simplejson
        return ("simplejson %s (%s, c speedups=%s)" % (
                    simplejson.__version__, pyv,
                    bool(simplejson._import_c_make_encoder())), "json",
                {"parse64": lambda s: bits64(unwrap(simplejson.loads("[" + s + "]"))),
                 "print64": lambda h: strip_array(simplejson.dumps([from64(h)]))})
    if IMPL == "orjson":
        import orjson
        return ("orjson %s (%s)" % (orjson.__version__, pyv), "json",
                {"parse64": lambda s: bits64(unwrap(orjson.loads("[" + s + "]"))),
                 "print64": lambda h: strip_array(orjson.dumps([from64(h)]))})
    if IMPL == "ujson":
        import ujson
        return ("ujson %s (%s)" % (ujson.__version__, pyv), "json",
                {"parse64": lambda s: bits64(unwrap(ujson.loads("[" + s + "]"))),
                 "print64": lambda h: strip_array(ujson.dumps([from64(h)]))})
    if IMPL == "python-rapidjson":
        import rapidjson
        return ("python-rapidjson %s (RapidJSON %s, %s)" % (
                    rapidjson.__version__, rapidjson.__rapidjson_version__, pyv), "json",
                {"parse64": lambda s: bits64(unwrap(rapidjson.loads("[" + s + "]"))),
                 "print64": lambda h: strip_array(rapidjson.dumps([from64(h)]))})
    if IMPL == "numpy":
        import numpy as np
        np.seterr(all="ignore")  # overflow-to-inf casts must not spam stderr

        def p32(s):
            return "0x%08x" % int(np.array(np.float32(s), dtype=np.float32).view(np.uint32))

        def r32(h):
            return str(np.array(int(h, 16), dtype=np.uint32).view(np.float32)[()])

        # str() is numpy's shortest round-trip text (Dragon4 unique); repr() in
        # numpy>=2 wraps it as "np.float64(...)".
        return ("numpy %s np.float64/np.float32(str), str() (%s)" % (np.__version__, pyv),
                "general",
                {"parse64": lambda s: bits64(np.float64(s)),
                 "print64": lambda h: str(np.float64(from64(h))),
                 "parse32": p32,
                 "print32": r32})
    raise SystemExit("unknown impl %r" % IMPL)


def main():
    # sys.int_max_str_digits is left at the interpreter default (normal API).
    try:
        name, grammar, fns = make()
        setup_err = None
    except Exception as e:  # noqa: BLE001
        name, grammar, fns, setup_err = IMPL, "general", {}, err(e)
    out = sys.stdout
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            req = json.loads(line)
            op = req.get("op")
            if setup_err:
                resp = {"error": "setup failed: " + setup_err}
            elif op == "info":
                resp = {"impl": name, "ops": list(fns), "grammar": grammar}
            elif op in fns:
                fn = fns[op]
                items = req["s"] if op.startswith("parse") else req["b"]
                r = []
                for it in items:
                    try:
                        r.append(fn(it))
                    except Exception as e:  # noqa: BLE001
                        r.append(err(e))
                resp = {"r": r}
            else:
                resp = {"error": "unsupported op %r" % op}
        except Exception as e:  # noqa: BLE001
            resp = {"error": err(e)}
        out.write(json.dumps(resp) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
