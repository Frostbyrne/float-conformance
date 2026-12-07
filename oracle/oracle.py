#!/usr/bin/env python3
"""Exact reference for decimal <-> IEEE-754 binary64/binary32 conversion.

Everything here uses Python integers (and fractions.Fraction for a few final
comparisons).  Python's float() is NEVER used to compute a reference value.

Public API
----------
parse(s, fmt="f64")        -> int bits, or None if `s` is not numeric syntax.
                               Rounds to nearest, ties to even.  Accepts the
                               lenient "value grammar" (see VALUE_RE): optional
                               sign, digits with optional '.', optional
                               exponent, surrounding whitespace, hex floats
                               (0x1.8p3), inf/infinity/nan (case-insensitive).
parse_dec(neg, digits, exp10, fmt) -> bits for (-1)^neg * int(digits) * 10^exp10
shortest(bits, fmt)        -> dict(n=..., D=..., K=..., tie=...) : the shortest
                               round-tripping decimal D*10^K (closest among
                               shortest; ties broken to an even last digit as in
                               Steele-White / Ryu).
check_print(text, bits, fmt) -> dict with roundtrip / shortest / closest flags.
"""
import re
import sys
from fractions import Fraction
from functools import lru_cache

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


class Fmt:
    def __init__(self, name, P, ebits):
        self.name = name
        self.P = P                          # precision incl. hidden bit
        self.ebits = ebits
        bias = (1 << (ebits - 1)) - 1
        self.bias = bias
        self.qmin = 1 - bias - (P - 1)      # exponent of the ulp of subnormals
        self.qmax = bias - (P - 1)          # exponent of the ulp in top binade
        self.hidden = 1 << (P - 1)
        self.fracmask = self.hidden - 1
        self.width = 1 + ebits + P - 1
        self.signbit = 1 << (self.width - 1)
        self.inf = ((1 << ebits) - 1) << (P - 1)
        self.nan = self.inf | (1 << (P - 2))
        self.hexdigits = self.width // 4
        # max significant decimal digits ever needed for round trip
        self.maxdig = 17 if P == 53 else 9


F64 = Fmt("f64", 53, 11)
F32 = Fmt("f32", 24, 8)
FMTS = {"f64": F64, "f32": F32, 64: F64, 32: F32}


def getfmt(fmt):
    return fmt if isinstance(fmt, Fmt) else FMTS[fmt]


@lru_cache(maxsize=4096)
def p10(k):
    return 10 ** k


def round_ratio(num, den, F):
    """Magnitude bits of the binary value nearest to num/den (>0), RNE."""
    e = num.bit_length() - den.bit_length()     # floor(log2) is e or e-1
    if e >= 0:
        if num < (den << e):
            e -= 1
    else:
        if (num << -e) < den:
            e -= 1
    q = e - (F.P - 1)
    if q < F.qmin:
        q = F.qmin
    if q > F.qmax:
        return F.inf
    if q >= 0:
        n, d = num, den << q
    else:
        n, d = num << -q, den
    m, r = divmod(n, d)
    r2 = r << 1
    if r2 > d or (r2 == d and (m & 1)):
        m += 1
        if m == (1 << F.P):
            m >>= 1
            q += 1
            if q > F.qmax:
                return F.inf
    if m < F.hidden:                      # subnormal or zero (q == qmin)
        return m
    return ((q - F.qmin + 1) << (F.P - 1)) | (m - F.hidden)


def parse_dec(neg, digits, exp10, fmt="f64"):
    """Value (-1)^neg * int(digits) * 10^exp10 rounded to fmt (RNE)."""
    F = getfmt(fmt)
    sign = F.signbit if neg else 0
    digits = digits.lstrip("0")
    if not digits:
        return sign
    nd = len(digits)
    # value in [10^(nd-1+exp10), 10^(nd+exp10)); clamp analytically
    if nd + exp10 <= -400:          # < 1e-400: far below half the min subnormal
        return sign
    if nd - 1 + exp10 >= 310:       # >= 1e310: overflow for both formats
        return sign | F.inf
    M = int(digits)
    if exp10 >= 0:
        return sign | round_ratio(M * p10(exp10), 1, F)
    return sign | round_ratio(M, p10(-exp10), F)


def parse_hex(neg, intpart, fracpart, exp2, fmt="f64"):
    F = getfmt(fmt)
    sign = F.signbit if neg else 0
    h = (intpart + fracpart).lstrip("0")
    if not h:
        return sign
    M = int(h, 16)
    B = exp2 - 4 * len(fracpart)
    top = M.bit_length() + B
    if top < -1200:
        return sign
    if top > 1100:
        return sign | F.inf
    if B >= 0:
        return sign | round_ratio(M << B, 1, F)
    return sign | round_ratio(M, 1 << -B, F)


VALUE_RE = re.compile(
    r"[ \t\n\r]*([+-])?(?:"
    r"(?P<i>[0-9]+)(?:\.(?P<f>[0-9]*))?|\.(?P<f2>[0-9]+)"
    r")(?:[eE](?P<e>[+-]?[0-9]+))?[ \t\n\r]*\Z")
HEX_RE = re.compile(
    r"[ \t\n\r]*([+-])?0[xX](?P<i>[0-9a-fA-F]*)(?:\.(?P<f>[0-9a-fA-F]*))?"
    r"(?:[pP](?P<e>[+-]?[0-9]+))?[ \t\n\r]*\Z")
SPECIAL_RE = re.compile(r"[ \t\n\r]*([+-])?(inf|infinity|nan|∞)[ \t\n\r]*\Z", re.I)


def split_decimal(s):
    """-> (neg, digits, exp10) for decimal value grammar, or None."""
    m = VALUE_RE.match(s)
    if not m:
        return None
    neg = m.group(1) == "-"
    if m.group("i") is not None:
        ip, fp = m.group("i"), m.group("f") or ""
    else:
        ip, fp = "", m.group("f2")
    e = int(m.group("e")) if m.group("e") else 0
    return neg, ip + fp, e - len(fp)


def parse(s, fmt="f64"):
    F = getfmt(fmt)
    d = split_decimal(s)
    if d is not None:
        return parse_dec(d[0], d[1], d[2], F)
    m = HEX_RE.match(s)
    if m and (m.group("i") or m.group("f")):
        e = int(m.group("e")) if m.group("e") else 0
        return parse_hex(m.group(1) == "-", m.group("i"), m.group("f") or "", e, F)
    m = SPECIAL_RE.match(s)
    if m:
        sign = F.signbit if m.group(1) == "-" else 0
        if m.group(2).lower() == "nan":
            return sign | F.nan
        return sign | F.inf
    return None


# --------------------------------------------------------------------------
# bits helpers

def is_nan(b, F):
    return (b & ~F.signbit) > F.inf


def is_inf(b, F):
    return (b & ~F.signbit) == F.inf


def ordered(b, F):
    mag = b & ~F.signbit
    return -mag if b & F.signbit else mag


def ulp_dist(a, b, fmt="f64"):
    F = getfmt(fmt)
    return abs(ordered(a, F) - ordered(b, F))


def decompose(b, F):
    """finite bits -> (neg, m, q) with |x| = m * 2^q"""
    neg = bool(b & F.signbit)
    ef = (b >> (F.P - 1)) & ((1 << F.ebits) - 1)
    fr = b & F.fracmask
    if ef == 0:
        return neg, fr, F.qmin
    return neg, fr | F.hidden, ef - 1 + F.qmin


def to_hex(b, fmt="f64"):
    F = getfmt(fmt)
    return "0x%0*x" % (F.hexdigits, b)


def exact_decimal(b, fmt="f64"):
    """Exact decimal (D, K) with value D*10^K for finite bits (magnitude)."""
    F = getfmt(fmt)
    _, m, q = decompose(b, F)
    if m == 0:
        return 0, 0
    if q >= 0:
        D, K = m << q, 0
    else:
        D, K = m * 5 ** (-q), q        # m*2^q = m*5^-q * 10^q
    while D % 10 == 0:
        D //= 10
        K += 1
    return D, K


# --------------------------------------------------------------------------
# shortest / closest

def _cmp_pow10(m, q, t):
    """sign of m*2^q - 10^t"""
    a_num, a_den = (m << q, 1) if q >= 0 else (m, 1 << -q)
    b_num, b_den = (p10(t), 1) if t >= 0 else (1, p10(-t))
    l, r = a_num * b_den, b_num * a_den
    return (l > r) - (l < r)


def floor_log10(m, q):
    est = int(((m.bit_length() - 1) + q) * 0.30102999566398120)
    while _cmp_pow10(m, q, est + 1) >= 0:
        est += 1
    while _cmp_pow10(m, q, est) < 0:
        est -= 1
    return est


def _interval(b, F):
    """Return (m, q, Lo, X, Hi, incl) where the rounding interval of x is
    [Lo, Hi] * 2^(q-2) (inclusive iff incl) and x = X * 2^(q-2)."""
    _, m, q = decompose(b, F)
    X = m << 2
    Hi = X + 2
    if m == F.hidden and q > F.qmin:
        Lo = X - 1
    else:
        Lo = X - 2
    return m, q, Lo, X, Hi, (m % 2 == 0)


def _ratio(N, s, k):
    """N*2^s / 10^k as (num, den)"""
    num, den = N, 1
    if s >= 0:
        num <<= s
    else:
        den <<= -s
    if k >= 0:
        den *= p10(k)
    else:
        num *= p10(-k)
    return num, den


def _cands(b, F, n, info=None):
    """All (c, k) with c < 10^n, c >= 1, c*10^k inside rounding interval,
    restricted to the c nearest to x for each k (at most 2 per k)."""
    if info is None:
        m, q, Lo, X, Hi, incl = _interval(b, F)
        Fx = floor_log10(m, q)
        info = (q, Lo, X, Hi, incl, Fx)
    q, Lo, X, Hi, incl, Fx = info
    s = q - 2
    out = []
    lim = p10(n) - 1
    for k in (Fx - n, Fx - n + 1, Fx - n + 2):
        ln, ld = _ratio(Lo, s, k)
        hn, hd = _ratio(Hi, s, k)
        clo, rl = divmod(ln, ld)
        if rl or not incl:
            clo += 1
        chi, rh = divmod(hn, hd)
        if rh == 0 and not incl:
            chi -= 1
        clo = max(clo, 1)
        chi = min(chi, lim)
        if clo > chi:
            continue
        xn, xd = _ratio(X, s, k)
        c0 = xn // xd
        for c in {min(max(c0, clo), chi), min(max(c0 + 1, clo), chi)}:
            out.append((c, k))
    return out, info


def _norm(c, k):
    while c % 10 == 0 and c:
        c //= 10
        k += 1
    return c, k


def closest_at(b, fmt, n, info=None):
    """Closest decimal(s) with at most n significant digits in the rounding
    interval: -> (best_list[(D,K)], dist Fraction) or (None, None)."""
    F = getfmt(fmt)
    cands, info = _cands(b, F, n, info)
    if not cands:
        return None, None, info
    _, m, q = decompose(b, F)
    x = Fraction(m) * (Fraction(2) ** q)
    best, bd = {}, None
    for c, k in cands:
        v = Fraction(c) * (Fraction(10) ** k)
        d = abs(v - x)
        if bd is None or d < bd:
            best, bd = {v: (c, k)}, d
        elif d == bd:
            best[v] = (c, k)
    return list(best.values()), bd, info


def shortest(b, fmt="f64"):
    """Shortest round-tripping decimal for finite nonzero |bits|.
    -> {"n": n*, "D": D, "K": K, "tie": bool, "dist": Fraction}"""
    F = getfmt(fmt)
    b &= ~F.signbit
    if b == 0:
        return {"n": 1, "D": 0, "K": 0, "tie": False, "dist": Fraction(0)}
    info = None
    for n in range(1, F.maxdig + 2):
        best, bd, info = closest_at(b, F, n, info)
        if best:
            tie = len(best) > 1
            if tie:
                # Steele-White/Ryu: prefer even last digit (at n digits)
                ev = [ck for ck in best if ck[0] % 2 == 0]
                ck = ev[0] if ev else best[0]
            else:
                ck = best[0]
            D, K = _norm(*ck)
            return {"n": n, "D": D, "K": K, "tie": tie, "dist": bd,
                    "alts": [_norm(*c) for c in best]}
    raise AssertionError("no shortest found")


def ndigits(D):
    return len(str(D)) if D else 1


def decimal_text(D, K):
    """canonical text 'd.ddde±K' for (D,K)"""
    if D == 0:
        return "0"
    s = str(D)
    e = K + len(s) - 1
    return (s[0] + ("." + s[1:] if len(s) > 1 else "")) + "e%d" % e


def norm_text(t):
    """printed text -> (neg, D, K) with D stripped of trailing zeros, or None
    for non-decimal text."""
    d = split_decimal(t)
    if d is None:
        return None
    neg, digits, e = d
    digits = digits.lstrip("0")
    if not digits:
        return neg, 0, 0
    st = digits.rstrip("0")
    e += len(digits) - len(st)
    return neg, int(st), e


def check_print(text, b, fmt="f64", ref=None):
    """Check printed text for finite bits b.
    Returns dict: ok_parse, roundtrip, shortest, closest, nP, nstar, notes.
    ref: optional precomputed shortest() result."""
    F = getfmt(fmt)
    res = {"nP": None, "nstar": None, "roundtrip": False, "shortest": None,
           "closest": None, "notes": []}
    nt = norm_text(text)
    if nt is None:
        res["parse_error"] = True
        return res
    neg, D, K = nt
    pv = parse_dec(neg, str(D), K, F)
    mag = b & ~F.signbit
    if mag == 0:
        res["roundtrip"] = (pv & ~F.signbit) == 0
        if res["roundtrip"] and pv != b:
            res["notes"].append("zero-sign")
        res["shortest"] = res["closest"] = res["roundtrip"]
        res["nP"] = res["nstar"] = 1
        return res
    res["roundtrip"] = (pv == b)
    if not res["roundtrip"]:
        return res
    if ref is None:
        ref = shortest(mag, F)
    nP = ndigits(D)
    res["nP"], res["nstar"] = nP, ref["n"]
    if nP < ref["n"]:
        raise AssertionError("shorter than shortest?! %r %x" % (text, b))
    if nP > ref["n"]:
        res["shortest"] = False
        # is it at least the closest among candidates of its own length?
        best, bd, _ = closest_at(mag, F, nP)
        _, m, q = decompose(mag, F)
        x = Fraction(m) * Fraction(2) ** q
        res["closest_at_own_length"] = abs(Fraction(D) * Fraction(10) ** K - x) == bd
        return res
    res["shortest"] = True
    if (D, K) == (ref["D"], ref["K"]):
        res["closest"] = True
        return res
    if ref["tie"] and (D, K) in ref["alts"]:
        res["closest"] = False
        res["notes"].append("tie-not-even")
        return res
    res["closest"] = False
    return res
