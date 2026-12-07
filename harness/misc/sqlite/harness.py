#!/usr/bin/env python3
"""float-conformance harness for SQLite's own text->REAL (sqlite3AtoF) and REAL->TEXT.

sqlite-cast: parse64 = SELECT CAST(?1 AS REAL) with ?1 bound as TEXT.  CAST never fails
  (garbage -> 0.0, "1abc" -> 1.0), so a string is rejected when SQLite does not consider it a
  well-formed numeric literal, i.e. when storing it into a REAL-affinity column leaves it TEXT
  (the err message carries the CAST value anyway).  print64 = SELECT CAST(?1 AS TEXT) with ?1
  bound as a double (SQLite's own REAL->TEXT rendering).
"""
import json, sqlite3, struct, sys
IMPL = sys.argv[1] if len(sys.argv) > 1 else "sqlite-cast"
con = sqlite3.connect(":memory:")
con.execute("CREATE TEMP TABLE t(x REAL)")

def bits(x): return "0x%016x" % struct.unpack(">Q", struct.pack(">d", x))[0]

def parse_one(s):
    try:
        (v,) = con.execute("SELECT CAST(?1 AS REAL)", (s,)).fetchone()
        con.execute("DELETE FROM t")
        con.execute("INSERT INTO t VALUES (?1)", (s,))
        (ty, av) = con.execute("SELECT typeof(x), x FROM t").fetchone()
        if ty == "text":
            return "err:not well-formed for REAL affinity (CAST gives %s)" % bits(float(v))
        if ty == "null":
            return "err:null"
        # affinity turns "-0" into integer 0 then 0.0; only the sign of zero may differ
        if ty != "real" or (bits(float(av)) != bits(float(v)) and not (av == 0 and v == 0)):
            return "err:harness: CAST %s != affinity %s %s" % (bits(float(v)), ty, repr(av))
        return bits(float(v))
    except Exception as e:
        return "err:%s: %s" % (type(e).__name__, str(e)[:200])

def print_one(b):
    try:
        if not (isinstance(b, str) and b[:2] in ("0x", "0X") and len(b) == 18): return "err:bad bits"
        x = struct.unpack(">d", bytes.fromhex(b[2:]))[0]
        (t,) = con.execute("SELECT CAST(?1 AS TEXT)", (x,)).fetchone()
        return t if t is not None else "err:NULL"
    except Exception as e:
        return "err:%s: %s" % (type(e).__name__, str(e)[:200])

for line in sys.stdin:
    if not line.strip(): continue
    try:
        req = json.loads(line)
        op = req.get("op")
        if op == "info":
            resp = {"impl": "%s (SQLite %s via CPython %s sqlite3)" % (IMPL, sqlite3.sqlite_version, sys.version.split()[0]),
                    "ops": ["parse64", "print64"]}
        elif op == "parse64": resp = {"r": [parse_one(s) for s in req["s"]]}
        elif op == "print64": resp = {"r": [print_one(b) for b in req["b"]]}
        else: resp = {"error": "unsupported op"}
    except Exception as e:
        resp = {"error": "bad request: %s" % type(e).__name__}
    sys.stdout.write(json.dumps(resp) + "\n"); sys.stdout.flush()
