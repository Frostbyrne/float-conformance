#!/usr/bin/env python3
"""float-conformance harness for gawk numeric input conversion (parse only).

Per parse64 batch, runs `LC_ALL=C gawk -f parse.awk` once; each string is sent hex-encoded
(so any byte, including newlines, survives); gawk decodes it, uses split() so the value is a
POSIX strnum candidate like an input field, and prints the double with %a.  Python only
converts the exact %a text to bits.  Strings gawk does not consider numeric -> err.
"""
import json, os, struct, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
GAWK = os.environ.get("GAWK", "gawk")
IMPL = sys.argv[1] if len(sys.argv) > 1 else "gawk"
env = dict(os.environ, LC_ALL="C")
VER = subprocess.run([GAWK, "--version"], capture_output=True, text=True, env=env).stdout.splitlines()[0]

def hexbits(t):
    t = t.strip()
    neg = t.startswith("-")
    a = t.lstrip("+-")
    if a == "nan":
        v = 0x7ff8000000000000 | (1 << 63 if neg else 0)
        return "0x%016x" % v
    x = float.fromhex(a) if a != "inf" else float("inf")
    if neg: x = -x
    return "0x%016x" % struct.unpack(">Q", struct.pack(">d", x))[0]

def parse_batch(ss):
    if not all(isinstance(s, str) for s in ss):
        good = [i for i, s in enumerate(ss) if isinstance(s, str)]
        sub = parse_batch([ss[i] for i in good]) if good else []
        out = ["err:harness: not a string"] * len(ss)
        for i, v in zip(good, sub): out[i] = v
        return out
    data = "".join(s.encode("utf-8", "surrogatepass").hex() + "\n" for s in ss)
    p = subprocess.run([GAWK, "-f", os.path.join(D, "parse.awk")], input=data,
                       capture_output=True, text=True, env=env, timeout=600)
    lines = p.stdout.splitlines()
    if p.returncode != 0 or len(lines) != len(ss):
        return ["err:harness: gawk rc=%d lines=%d/%d %s" % (p.returncode, len(lines), len(ss), p.stderr[:200])] * len(ss)
    out = []
    for l in lines:
        if l == "E": out.append("err:not a strnum")
        else:
            try: out.append(hexbits(l))
            except Exception as e: out.append("err:harness: bad %%a output %r" % l)
    return out

for line in sys.stdin:
    if not line.strip(): continue
    try:
        req = json.loads(line)
        op = req.get("op")
        if op == "info": resp = {"impl": "%s (%s, input strnum + %%a)" % (IMPL, VER), "ops": ["parse64"]}
        elif op == "parse64": resp = {"r": parse_batch(req["s"])}
        else: resp = {"error": "unsupported op"}
    except Exception as e:
        resp = {"error": "bad request: %s" % type(e).__name__}
    sys.stdout.write(json.dumps(resp) + "\n"); sys.stdout.flush()
