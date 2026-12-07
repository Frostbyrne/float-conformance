#!/usr/bin/env python3
"""float-conformance harness: CPython float() / repr().  argv[1] selects impl."""
import json
import platform
import struct
import sys

IMPL = sys.argv[1] if len(sys.argv) > 1 else "float-repr"


def p64(s):
    try:
        return "0x%016x" % struct.unpack("<Q", struct.pack("<d", float(s)))[0]
    except Exception as e:  # noqa: BLE001
        return "err:%s" % type(e).__name__


def r64(h):
    try:
        return repr(struct.unpack("<d", struct.pack("<Q", int(h, 16)))[0])
    except Exception as e:  # noqa: BLE001
        return "err:%s" % type(e).__name__


def main():
    out = sys.stdout
    for line in sys.stdin:
        try:
            req = json.loads(line)
            op = req.get("op")
            if op == "info":
                resp = {"impl": "CPython %s float()/repr()" % platform.python_version(),
                        "ops": ["parse64", "print64"], "grammar": "general"}
            elif op == "parse64":
                resp = {"r": [p64(s) for s in req["s"]]}
            elif op == "print64":
                resp = {"r": [r64(h) for h in req["b"]]}
            else:
                resp = {"error": "unsupported op %r" % op}
        except Exception as e:  # noqa: BLE001
            resp = {"error": "%s: %s" % (type(e).__name__, e)}
        out.write(json.dumps(resp) + "\n")
        out.flush()


if __name__ == "__main__":
    sys.set_int_max_str_digits(0) if hasattr(sys, "set_int_max_str_digits") else None
    main()
