#!/usr/bin/env python3
"""Smoke test: info, parse64 of a fixed list, print64 of the resulting bits (parse-rejected
entries replaced by CPython's bits), plus parse32/print32 when offered."""
import json, os, struct, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
S = ["0.1","1e23","2.2250738585072011e-308","4.9406564584124654e-324",
     "9007199254740993","1.7976931348623158e308","1e400","-0"]
impls = json.load(open(os.path.join(D, "impls.json")))
ref = ["0x%016x" % struct.unpack(">Q", struct.pack(">d", float(s)))[0] for s in S]
ref32 = ["0x%08x" % struct.unpack(">I", struct.pack(">f", float(s) if abs(float(s)) < 3.5e38 else float(s)))[0]
         if abs(float(s)) < 3.5e38 else ("0x7f800000" if float(s) > 0 else "0xff800000") for s in S]
def talk(argv, reqs):
    p = subprocess.Popen(argv, cwd=D, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    out = []
    for r in reqs:
        p.stdin.write(json.dumps(r) + "\n"); p.stdin.flush()
        out.append(json.loads(p.stdout.readline()))
    p.stdin.close(); p.wait()
    return out
for name, argv in impls.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    info = talk(argv, [{"op":"info"}])[0]
    print("==", name); print(json.dumps(info))
    ops = info["ops"]
    bits = ref
    if "parse64" in ops:
        r = talk(argv, [{"op":"parse64","s":S}])[0]
        print("parse64", json.dumps(r))
        bits = [b if not b.startswith("err:") else ref[i] for i, b in enumerate(r["r"])]
    if "print64" in ops:
        print("print64", json.dumps({"b": bits}), "->", json.dumps(talk(argv, [{"op":"print64","b":bits}])[0]))
    b32 = None
    if "parse32" in ops:
        r = talk(argv, [{"op":"parse32","s":S}])[0]
        print("parse32", json.dumps(r))
        b32 = [b if not b.startswith("err:") else "0x00000000" for b in r["r"]]
    if "print32" in ops:
        b32 = b32 or ["0x3dcccccd", "0x65a96816", "0x00000001", "0x7f7fffff", "0x80000000"]
        print("print32", json.dumps({"b": b32}), "->", json.dumps(talk(argv, [{"op":"print32","b":b32}])[0]))
