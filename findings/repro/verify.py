#!/usr/bin/env python3
"""Cross-check expected values for a finding.

usage: python3 -I findings/repro/verify.py parse64|parse32 STRING-or-@pyexpr
       python3 -I findings/repro/verify.py print64|print32 0xBITS TEXT

parse: prints the exact oracle result and an independent implementation
       (CPython float() for binary64, glibc strtof via ctypes for binary32).
print: prints the oracle's analysis of TEXT for BITS (roundtrip/shortest/closest)
       and CPython repr() for binary64.
An argument starting with '@' is evaluated as a Python expression (to build long strings).
"""
import ctypes, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "oracle"))
import oracle as O  # noqa

def arg(a):
    return eval(a[1:]) if a.startswith("@") else a

op = sys.argv[1]
if op.startswith("parse"):
    s = arg(sys.argv[2])
    F = O.F64 if op == "parse64" else O.F32
    print("input length:", len(s))
    print("oracle      :", O.to_hex(O.parse(s, F), F))
    if op == "parse64":
        print("CPython     :", "0x%016x" % struct.unpack("<Q", struct.pack("<d", float(s)))[0])
    else:
        libc = ctypes.CDLL("libc.so.6"); libc.strtof.restype = ctypes.c_float
        libc.strtof.argtypes = [ctypes.c_char_p, ctypes.c_void_p]
        v = libc.strtof(s.encode(), None)
        print("glibc strtof:", "0x%08x" % struct.unpack("<I", struct.pack("<f", v))[0])
else:
    F = O.F64 if op == "print64" else O.F32
    b = int(sys.argv[2], 16); t = arg(sys.argv[3])
    print("oracle check:", O.check_print(t, b, F))
    pv = O.parse(t, F)
    print("text parses to:", O.to_hex(pv, F) if pv is not None else None, " want", O.to_hex(b, F))
    if op == "print64":
        print("CPython repr:", repr(struct.unpack("<d", struct.pack("<Q", b))[0]))
