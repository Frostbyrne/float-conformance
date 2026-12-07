#!/usr/bin/env python3
"""Smoke test: info, parse64/parse32 of a fixed list, print64/print32 of the resulting bits, per impl.
Rejected parses are replaced by java-temurin21's bits for the print step."""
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
ref64, ref32 = [x["r"] for x in talk(impls["java-temurin21"], [{"op":"parse64","s":S},{"op":"parse32","s":S}])]
for name, argv in impls.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    info = talk(argv, [{"op":"info"}])[0]
    print("==", name); print(json.dumps(info))
    for w, ref in (("64", ref64), ("32", ref32)):
        if "parse" + w not in info["ops"]: continue
        res = talk(argv, [{"op":"parse"+w,"s":S}])[0]
        bits = [b if not b.startswith("err:") else ref[i] for i, b in enumerate(res["r"])]
        print("parse" + w, json.dumps(res))
        if "print" + w in info["ops"]:
            pr = talk(argv, [{"op":"print"+w,"b":bits}])[0]
            print("print" + w, json.dumps({"b": bits}), "->", json.dumps(pr))
