#!/usr/bin/env python3
"""Smoke test every impl in impls.json: info, parse64 of fixed inputs, print64 of the bits."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = ["0.1", "1e23", "2.2250738585072011e-308", "4.9406564584124654e-324",
     "9007199254740993", "1.7976931348623158e308", "1e400", "-0"]
impls = json.load(open(os.path.join(HERE, "impls.json")))
for name, argv in impls.items():
    p = subprocess.Popen([os.path.join(HERE, argv[0])] + argv[1:], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, text=True, cwd=HERE)
    def ask(req):
        p.stdin.write(json.dumps(req) + "\n"); p.stdin.flush()
        return json.loads(p.stdout.readline())
    info = ask({"op": "info"})
    print("==", name, json.dumps(info))
    r = ask({"op": "parse64", "s": S}); print("parse64", json.dumps(r))
    b = [x for x in r["r"] if not x.startswith("err")]
    if "print64" in info["ops"]:
        print("print64", json.dumps(ask({"op": "print64", "b": b})))
    if "parse32" in info["ops"]:
        r = ask({"op": "parse32", "s": S}); print("parse32", json.dumps(r))
        print("print32", json.dumps(ask({"op": "print32", "b": [x for x in r["r"] if not x.startswith("err")]})))
    print("bad", json.dumps(ask({"op": "parse64", "s": ["abc", "", "1e", "0x10", "1_0", " 1", "Infinity", "NaN"]})))
    p.stdin.write("garbage\n"); p.stdin.flush(); print("garbage", p.stdout.readline().strip())
    p.stdin.close(); p.wait()
