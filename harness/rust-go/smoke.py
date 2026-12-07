#!/usr/bin/env python3
"""Smoke test: info, parse64 of a fixed list, print64 of the resulting bits, per impl."""
import json, os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
S = ["0.1","1e23","2.2250738585072011e-308","4.9406564584124654e-324",
     "9007199254740993","1.7976931348623158e308","1e400","-0"]
impls = json.load(open(os.path.join(D, "impls.json")))
def talk(argv, reqs):
    p = subprocess.Popen(argv, cwd=D, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    out = []
    for r in reqs:
        p.stdin.write(json.dumps(r) + "\n"); p.stdin.flush()
        out.append(json.loads(p.stdout.readline()))
    p.stdin.close(); p.wait()
    return out
ref = talk(impls["rust-std"], [{"op":"parse64","s":S}])[0]["r"]
for name, argv in impls.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    info = talk(argv, [{"op":"info"}])[0]
    reqs = []
    if "parse64" in info["ops"]: reqs.append({"op":"parse64","s":S})
    res = talk(argv, reqs) if reqs else []
    bits = [b if not b.startswith("err:") else ref[i] for i, b in enumerate(res[0]["r"])] if res else ref
    pr = talk(argv, [{"op":"print64","b":bits}])[0] if "print64" in info["ops"] else None
    print("==", name); print(json.dumps(info))
    for r in res: print("parse64", json.dumps(r))
    if pr: print("print64", json.dumps({"b": bits}), "->", json.dumps(pr))
