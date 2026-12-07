#!/usr/bin/env python3
"""Validate oracle.py.

  random   : N random decimal strings, oracle f64 vs Python float()
  tao      : every line of nigeltao/parse-number-fxx-test-data (f64 and f32)
  shortest : random doubles, oracle shortest() vs Python repr();
             random floats, oracle shortest() vs numpy float32 repr (if present)
Writes oracle/validation.json.
"""
import argparse
import glob
import json
import os
import random
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oracle as O  # noqa: E402

ROOT = os.path.dirname(HERE)
TAO = os.path.join(ROOT, "third_party", "parse-number-fxx-test-data")


def bits64(x):
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def dbl(b):
    return struct.unpack("<d", struct.pack("<Q", b))[0]


def rand_string(rng):
    mode = rng.random()
    sign = rng.choice(["", "", "-", "+"])
    if mode < 0.45:
        r = rng.random()
        if r < 0.80:
            L = rng.randint(1, 20)
        elif r < 0.97:
            L = rng.randint(21, 60)
        else:
            L = rng.randint(61, 800)
        digs = "".join(rng.choice("0123456789") for _ in range(L))
        if rng.random() < 0.2:
            digs = "0" * rng.randint(1, 5) + digs
        p = rng.randint(0, len(digs))
        body = digs[:p] + "." + digs[p:] if rng.random() < 0.6 else digs
        if body in (".",):
            body = "0"
        e = ""
        if rng.random() < 0.85:
            e = rng.choice("eE") + rng.choice(["", "+", "-"]) + str(rng.randint(0, 360))
        return sign + body + e
    if mode < 0.70:
        b = rng.getrandbits(64) & ~(1 << 63)
        if (b >> 52) == 0x7FF:
            b = rng.getrandbits(52)
        x = dbl(b)
        s = rng.choice(["%.17g", "%.16g", "%.18g", "%.20g", "%.15g", "%r"])
        s = repr(x) if s == "%r" else s % x
        if rng.random() < 0.3 and s[-1].isdigit():
            s = s[:-1] + str(rng.randint(0, 9))
        return sign + s
    if mode < 0.92:
        # near-halfway between adjacent doubles
        e = rng.choice([rng.randint(0, 2046), rng.randint(0, 3), rng.randint(2040, 2046)])
        b = (e << 52) | rng.getrandbits(52)
        if b >= O.F64.inf - 1:
            b = O.F64.inf - 2
        _, m, q = O.decompose(b, O.F64)
        D, K = O.exact_decimal(0, O.F64) if False else (None, None)
        # halfway value (2m+1) * 2^(q-1)
        hm, hq = 2 * m + 1, q - 1
        if hq >= 0:
            D, K = hm << hq, 0
        else:
            D, K = hm * 5 ** (-hq), hq
        ds = str(D)
        r = rng.random()
        if r < 0.3:
            pass
        elif r < 0.5:
            ds = ds + "0" * rng.randint(0, 30) + "1"
            K -= len(ds) - len(str(D))
        elif r < 0.7:
            cut = rng.randint(1, len(ds))
            ds2 = ds[:cut]
            K += len(ds) - cut
            ds = ds2
        else:
            n = rng.randint(1, 30)
            ds = str(D * 10 ** n - 1)
            K -= n
        return sign + ds + "e" + str(K)
    # extreme exponents / zeros
    digs = "".join(rng.choice("0123456789") for _ in range(rng.randint(1, 25)))
    e = rng.choice([rng.randint(-345, -300), rng.randint(290, 330),
                    rng.randint(-10 ** 6, 10 ** 6), rng.choice([-400, 400, 999999999, -999999999])])
    return sign + digs + "e" + str(e)


def v_random(n, seed):
    rng = random.Random(seed)
    bad = []
    t0 = time.time()
    for i in range(n):
        s = rand_string(rng)
        try:
            want = bits64(float(s))
        except (ValueError, OverflowError) as ex:
            bad.append({"s": s, "why": "float() rejected: %s" % ex})
            continue
        got = O.parse(s, "f64")
        if got != want:
            bad.append({"s": s[:300], "oracle": O.to_hex(got), "float": O.to_hex(want)})
    return {"n": n, "seed": seed, "disagreements": len(bad), "examples": bad[:20],
            "seconds": round(time.time() - t0, 1)}


def v_tao():
    files = sorted(glob.glob(os.path.join(TAO, "data", "*.txt")))
    out = {"files": {}, "total": 0, "f64_mismatch": 0, "f32_mismatch": 0, "examples": []}
    t0 = time.time()
    for fn in files:
        n = m64 = m32 = 0
        with open(fn) as f:
            for line in f:
                parts = line.split()
                if len(parts) != 4:
                    continue
                _, h32, h64, s = parts
                n += 1
                g64 = O.parse(s, "f64")
                g32 = O.parse(s, "f32")
                if g64 != int(h64, 16):
                    m64 += 1
                    if len(out["examples"]) < 20:
                        out["examples"].append({"file": os.path.basename(fn), "s": s[:200], "fmt": "f64",
                                                "want": h64, "got": O.to_hex(g64)})
                if g32 != int(h32, 16):
                    m32 += 1
                    if len(out["examples"]) < 20:
                        out["examples"].append({"file": os.path.basename(fn), "s": s[:200], "fmt": "f32",
                                                "want": h32, "got": O.to_hex(g32, 'f32')})
        out["files"][os.path.basename(fn)] = {"lines": n, "f64_mismatch": m64, "f32_mismatch": m32}
        out["total"] += n
        out["f64_mismatch"] += m64
        out["f32_mismatch"] += m32
        print("tao", os.path.basename(fn), n, m64, m32, flush=True)
    out["seconds"] = round(time.time() - t0, 1)
    return out


def v_shortest(n, seed):
    rng = random.Random(seed)
    res = {"f64": {"n": 0, "mismatch": 0, "ties": 0, "examples": []}}
    for _ in range(n):
        b = rng.getrandbits(63)
        if (b >> 52) == 0x7FF:
            continue
        x = dbl(b)
        r = O.shortest(b, "f64")
        nt = O.norm_text(repr(x))
        res["f64"]["n"] += 1
        res["f64"]["ties"] += r["tie"]
        if (nt[1], nt[2]) != (r["D"], r["K"]):
            res["f64"]["mismatch"] += 1
            if len(res["f64"]["examples"]) < 10:
                res["f64"]["examples"].append({"bits": O.to_hex(b), "repr": repr(x),
                                               "oracle": O.decimal_text(r["D"], r["K"])})
    try:
        import numpy as np
    except ImportError:
        return res
    res["f32"] = {"n": 0, "mismatch": 0, "ties": 0, "examples": [],
                  "reference": "numpy %s float32 repr (Dragon4 unique)" % np.__version__}
    for _ in range(n):
        b = rng.getrandbits(31)
        if (b >> 23) == 0xFF:
            continue
        x = np.frombuffer(struct.pack("<I", b), dtype=np.float32)[0]
        t = np.format_float_scientific(x, unique=True)
        r = O.shortest(b, "f32")
        nt = O.norm_text(t)
        res["f32"]["n"] += 1
        res["f32"]["ties"] += r["tie"]
        if (nt[1], nt[2]) != (r["D"], r["K"]):
            res["f32"]["mismatch"] += 1
            if len(res["f32"]["examples"]) < 10:
                res["f32"]["examples"].append({"bits": O.to_hex(b, "f32"), "numpy": t,
                                               "oracle": O.decimal_text(r["D"], r["K"])})
    # exhaustive-ish: powers of two and all float32 subnormal boundaries
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--random", type=int, default=1_000_000)
    ap.add_argument("--shortest", type=int, default=200_000)
    ap.add_argument("--seed", type=int, default=20261207)
    ap.add_argument("--skip-tao", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "validation.json"))
    a = ap.parse_args()
    out = {}
    out["python"] = sys.version
    out["random_vs_float"] = v_random(a.random, a.seed)
    print("random", json.dumps(out["random_vs_float"])[:500], flush=True)
    out["shortest_vs_repr"] = v_shortest(a.shortest, a.seed + 1)
    print("shortest", json.dumps(out["shortest_vs_repr"])[:800], flush=True)
    if not a.skip_tao:
        sha = os.popen("git -C %s rev-parse HEAD" % TAO).read().strip()
        out["tao"] = v_tao()
        out["tao"]["sha"] = sha
        print("tao total", out["tao"]["total"], out["tao"]["f64_mismatch"], out["tao"]["f32_mismatch"])
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
