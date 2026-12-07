#!/usr/bin/env python3
"""float-conformance driver.

Runs every harness registered in harness/*/impls.json over the corpus, checks
the answers against the exact oracle and writes

  results/<impl>.jsonl         capped example records per (op, category)
  results/<impl>.summary.json  full counts
  results/SUMMARY.md           table over all results/*.summary.json

Harness directories whose name starts with '_' (driver tests) are skipped
unless --include-test is given.  Run under `nice -n 19`; harness processes
inherit the niceness.  Each harness runs in its own session / process group
and only that group is ever killed.

Categories
  PARSE_MISROUND        accepted valid input, wrong bits (record has ulp distance)
  PARSE_REJECT          rejected input that is valid numeric syntax for the impl's
                        grammar ("general": -?D+(.D+)?([eE][+-]?D+)?, "json": RFC 8259)
  PARSE_REJECT_RANGE    (informational) rejected a valid input whose correct result
                        overflows to inf or underflows to 0 (RFC 8259 s6 permits
                        range limits; C++ from_chars reports errc::result_out_of_range)
  PARSE_ACCEPT_INVALID  json-grammar impl accepted a non-RFC 8259 number
  PRINT_NOT_ROUNDTRIP   printed text does not parse back to the same bits (serious)
  PRINT_NOT_SHORTEST    round-trips but a shorter digit string exists
  PRINT_NOT_CLOSEST     shortest, but not the closest shortest (ties: even digit)
  ERROR                 malformed per-entry answer, err: from a print op,
                        unparseable printed text, harness-level error
  CRASH                 harness died / EOF (isolated by bisection)
  TIMEOUT               no answer within the deadline (group killed, restarted)
"""
import argparse
import datetime
import glob
import json
import os
import re
import selectors
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "oracle"))
import oracle as O  # noqa: E402

CORPUS = os.path.join(ROOT, "corpus")
RESULTS = os.path.join(ROOT, "results")
CATS = ["PARSE_MISROUND", "PARSE_REJECT", "PARSE_REJECT_RANGE", "PARSE_ACCEPT_INVALID",
        "PRINT_NOT_ROUNDTRIP", "PRINT_NOT_SHORTEST", "PRINT_NOT_CLOSEST",
        "ERROR", "CRASH", "TIMEOUT"]
SERIOUS = ["PARSE_MISROUND", "PARSE_REJECT", "PARSE_ACCEPT_INVALID", "PRINT_NOT_ROUNDTRIP",
           "ERROR", "CRASH", "TIMEOUT"]
OPS = ["parse64", "parse32", "print64", "print32"]
HEX_RE = {64: re.compile(r"0[xX][0-9a-fA-F]{16}\Z"), 32: re.compile(r"0[xX][0-9a-fA-F]{8}\Z")}
MANT_RE = re.compile(r"[^eEpP]*")


def log(*a):
    print("[%s]" % time.strftime("%H:%M:%S"), *a, file=sys.stderr, flush=True)


def clip(s, n=240):
    if isinstance(s, str) and len(s) > n:
        return s[:n // 2] + "...<%d chars>..." % len(s) + s[-n // 4:]
    return s


# ------------------------------------------------------------------ harness IO

class Fail(Exception):
    def __init__(self, kind, msg):
        super().__init__(msg)
        self.kind, self.msg = kind, msg


class Harness:
    def __init__(self, name, argv, cwd, stderr_path):
        self.name, self.argv, self.cwd = name, argv, cwd
        self.stderr_path = stderr_path
        self.p = None
        self.buf = b""
        self.restarts = 0

    def start(self):
        exe = self.argv[0]
        if not os.path.isabs(exe) and os.sep in exe:
            exe = os.path.normpath(os.path.join(self.cwd, exe))
        self.errf = open(self.stderr_path, "ab")
        self.p = subprocess.Popen([exe] + self.argv[1:], cwd=self.cwd, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=self.errf,
                                  start_new_session=True, bufsize=0)
        os.set_blocking(self.p.stdin.fileno(), False)
        self.buf = b""

    def kill(self):
        if self.p is None:
            return
        try:
            os.killpg(self.p.pid, signal.SIGKILL)   # our own session/group only
        except (ProcessLookupError, PermissionError):
            pass
        try:
            self.p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            pass
        for f in (self.p.stdin, self.p.stdout):
            try:
                f.close()
            except OSError:
                pass
        self.errf.close()
        self.p = None

    def restart(self):
        self.kill()
        self.restarts += 1
        self.start()

    def alive(self):
        return self.p is not None and self.p.poll() is None

    def request(self, obj, timeout):
        if not self.alive():
            self.restart()
        data = (json.dumps(obj, ensure_ascii=False) + "\n").encode()
        deadline = time.monotonic() + timeout
        sel = selectors.DefaultSelector()
        win, rout = self.p.stdin, self.p.stdout
        sel.register(win, selectors.EVENT_WRITE)
        sel.register(rout, selectors.EVENT_READ)
        off = 0
        try:
            while True:
                if b"\n" in self.buf:
                    line, self.buf = self.buf.split(b"\n", 1)
                    break
                left = deadline - time.monotonic()
                if left <= 0:
                    raise Fail("TIMEOUT", "no response in %.0fs" % timeout)
                for key, ev in sel.select(min(left, 1.0)):
                    if key.fileobj is win:
                        try:
                            off += os.write(win.fileno(), data[off:off + (1 << 20)])
                        except BlockingIOError:
                            pass
                        except (BrokenPipeError, OSError):
                            raise Fail("CRASH", "broken pipe (exit %s)" % self.p.poll())
                        if off >= len(data):
                            sel.unregister(win)
                    else:
                        chunk = os.read(rout.fileno(), 1 << 20)
                        if not chunk:
                            try:
                                rc = self.p.wait(timeout=2)
                            except subprocess.TimeoutExpired:
                                rc = None
                            raise Fail("CRASH", "EOF from harness (exit %s)" % rc)
                        self.buf += chunk
        finally:
            sel.close()
        try:
            resp = json.loads(line)
        except ValueError:
            raise Fail("ERROR", "non-JSON response: %r" % clip(line.decode("utf-8", "replace"), 200))
        return resp


# ------------------------------------------------------------------ corpus

def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f]


JSON_RE = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z")
CORE_RE = re.compile(r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z")


def tao_entries(mode, every):
    man = json.load(open(os.path.join(CORPUS, "tao.json")))
    d = os.path.join(ROOT, man["dir"])
    for fn in sorted(man["files"]):
        with open(os.path.join(d, fn)) as f:
            for i, line in enumerate(f, 1):
                if mode == "sample" and i % every:
                    continue
                parts = line.split()
                if len(parts) != 4:
                    continue
                s = parts[3]
                yield {"id": "tao/%s:%d" % (fn[:-4], i), "cls": "tao", "s": s,
                       "b64": "0x" + parts[2].lower(), "b32": "0x" + parts[1].lower(),
                       "json": bool(JSON_RE.match(s)), "core": bool(CORE_RE.match(s))}


def parse_sources(args):
    yield "corpus", iter(load_jsonl(os.path.join(CORPUS, "parse.jsonl")))
    yield "syntax", iter(load_jsonl(os.path.join(CORPUS, "syntax.jsonl")))
    if args.tao != "none":
        yield "tao", tao_entries(args.tao, args.tao_every)


def batches(it, n, maxchars, key):
    cur, chars = [], 0
    for e in it:
        cur.append(e)
        chars += len(e[key]) + 4
        if len(cur) >= n or chars >= maxchars:
            yield cur
            cur, chars = [], 0
    if cur:
        yield cur


# ------------------------------------------------------------------ evaluation

class Acc:
    def __init__(self, cap):
        self.cap = cap
        self.counts = {}
        self.tested = {}
        self.records = []
        self.kept = {}
        self.extra = {}
        self.syntax = {}

    def bump(self, op, key, n=1):
        d = self.extra.setdefault(op, {})
        d[key] = d.get(key, 0) + n

    def add(self, op, cat, rec):
        c = self.counts.setdefault(op, {})
        c[cat] = c.get(cat, 0) + 1
        k = (op, cat)
        if self.kept.get(k, 0) < self.cap:
            self.kept[k] = self.kept.get(k, 0) + 1
            rec = dict(rec)
            rec["op"], rec["cat"] = op, cat
            self.records.append(rec)


def eval_parse(acc, op, w, grammar, src, e, r):
    F = O.F64 if w == 64 else O.F32
    want = e["b64"] if w == 64 else e["b32"]
    is_syntax = src == "syntax" or not e["core"]
    valid = e["json"] if grammar == "json" else e["core"]
    base = {"id": e["id"], "s": clip(e["s"]), "len": len(e["s"]), "want": want}
    if isinstance(r, list) and r and r[0] == "__FAIL__":
        acc.add(op, r[1], dict(base, got=r[2]))
        if src == "syntax":
            acc.syntax.setdefault(op, {})[e["s"]] = r[1].lower()
        return
    if not isinstance(r, str):
        acc.add(op, "ERROR", dict(base, got=repr(r)[:200], why="non-string answer"))
        return
    if r.startswith("err"):
        if src == "syntax":
            acc.syntax.setdefault(op, {})[e["s"]] = "reject"
        if is_syntax:
            # syntax cases: only flag rejection of forms valid in BOTH grammars
            # (json impls: any RFC 8259-valid form incl. surrounding whitespace)
            must = e["json"] if grammar == "json" else (e["core"] and e["json"])
            if must and want is not None:
                acc.add(op, "PARSE_REJECT", dict(base, got=clip(r, 120), why="valid number rejected",
                                                 syntax_case=True))
            return
        if valid and want is not None:
            wb = int(want, 16)
            mant = MANT_RE.match(e["s"]).group(0)
            rng = O.is_inf(wb, F) or ((wb & ~F.signbit) == 0 and any(c in "123456789" for c in mant))
            acc.add(op, "PARSE_REJECT_RANGE" if rng else "PARSE_REJECT", dict(base, got=clip(r, 120)))
        return
    if not HEX_RE[w].match(r):
        acc.add(op, "ERROR", dict(base, got=clip(r, 120), why="malformed bits"))
        return
    got = int(r, 16)
    if src == "syntax":
        acc.syntax.setdefault(op, {})[e["s"]] = "accept:" + O.to_hex(got, F)
    if grammar == "json" and not e["json"]:
        acc.add(op, "PARSE_ACCEPT_INVALID", dict(base, got=r))
        return
    if want is None:
        acc.bump(op, "syntax_accepted_without_reference_value")
        return
    wb = int(want, 16)
    if O.is_nan(wb, F):
        if not O.is_nan(got, F):
            acc.add(op, "PARSE_MISROUND", dict(base, got=r, why="expected NaN"))
        return
    if got != wb:
        rec = dict(base, got=O.to_hex(got, F), ulp=O.ulp_dist(got, wb, F))
        if O.is_nan(got, F):
            rec["ulp"] = None
            rec["why"] = "got NaN"
        elif (got | wb) & ~F.signbit == 0:
            rec["why"] = "signed zero"
        if is_syntax:
            rec["syntax_case"] = True
        acc.add(op, "PARSE_MISROUND", rec)


def eval_print(acc, op, w, e, r):
    F = O.F64 if w == 64 else O.F32
    b = int(e["b"], 16)
    base = {"id": e["id"], "b": e["b"], "ref": e.get("ref")}
    if isinstance(r, list) and r and r[0] == "__FAIL__":
        acc.add(op, r[1], dict(base, got=r[2]))
        return
    if not isinstance(r, str):
        acc.add(op, "ERROR", dict(base, got=repr(r)[:200], why="non-string answer"))
        return
    if e["cls"] == "nonfinite":
        acc.bump(op, "nonfinite:%s=%s" % (e["b"], clip(r, 40)))
        return
    if r.startswith("err:"):
        acc.add(op, "ERROR", dict(base, got=clip(r, 120), why="print error"))
        return
    nt = O.norm_text(r)
    if nt is None:
        acc.add(op, "ERROR", dict(base, got=clip(r, 120), why="unparseable printed text"))
        return
    neg = bool(b & F.signbit)
    ref = O.norm_text(e["ref"])
    if nt[0] == neg and (nt[1], nt[2]) == (ref[1], ref[2]):
        return                                          # fast path: exact reference
    c = O.check_print(r, b, F)
    if "zero-sign" in c["notes"]:
        acc.bump(op, "zero_sign_dropped")
    if not c["roundtrip"]:
        pv = O.parse(r, F)
        acc.add(op, "PRINT_NOT_ROUNDTRIP", dict(base, got=clip(r, 120),
                                                parses_to=O.to_hex(pv, F) if pv is not None else None,
                                                ulp=O.ulp_dist(pv, b, F) if pv is not None else None))
    elif c["shortest"] is False:
        acc.add(op, "PRINT_NOT_SHORTEST", dict(base, got=clip(r, 120), nP=c["nP"], nstar=c["nstar"],
                                               closest_at_own_length=c.get("closest_at_own_length")))
        if c["nstar"] == 1 and c["nP"] == 2 and c.get("closest_at_own_length"):
            acc.bump(op, "not_shortest_explained_by_min_2_digits_rule")
    elif c["closest"] is False:
        acc.add(op, "PRINT_NOT_CLOSEST", dict(base, got=clip(r, 120), nP=c["nP"],
                                              tie="tie-not-even" in c["notes"]))
        if "tie-not-even" in c["notes"]:
            acc.bump(op, "not_closest_tie_rounding_only")


# ------------------------------------------------------------------ running

def call_batch(h, op, key, items, args, fails):
    """-> list of answers (or ["__FAIL__", kind, msg]) aligned with items."""
    chars = sum(len(x) for x in items)
    tmo = args.timeout + args.timeout_per_entry * len(items) + chars * 2e-6
    try:
        resp = h.request({"op": op, key: items}, tmo)
        if not isinstance(resp, dict) or "r" not in resp:
            raise Fail("ERROR", "bad response: %s" % clip(json.dumps(resp), 200))
        if not isinstance(resp["r"], list) or len(resp["r"]) != len(items):
            raise Fail("ERROR", "response length %s != %d" % (
                len(resp["r"]) if isinstance(resp["r"], list) else "?", len(items)))
        return resp["r"]
    except Fail as f:
        if f.kind in ("TIMEOUT", "CRASH") or not h.alive():
            h.restart()
        if len(items) == 1 or fails[0] >= args.max_bisect_failures:
            fails[0] += len(items) if len(items) == 1 else 0
            msg = f.msg if len(items) == 1 else f.msg + " (unbisected batch)"
            return [["__FAIL__", f.kind, msg]] * len(items)
        log("  %s %s on batch of %d: %s -> bisecting" % (h.name, f.kind, len(items), f.msg))
        mid = len(items) // 2
        return call_batch(h, op, key, items[:mid], args, fails) + \
            call_batch(h, op, key, items[mid:], args, fails)


def run_impl(name, argv, cwd, args):
    safe = re.sub(r"[^A-Za-z0-9._+-]", "_", name)
    os.makedirs(os.path.join(RESULTS, "logs"), exist_ok=True)
    h = Harness(name, argv, cwd, os.path.join(RESULTS, "logs", safe + ".stderr"))
    acc = Acc(args.cap)
    summ = {"impl": name, "argv": argv, "dir": os.path.relpath(cwd, ROOT),
            "started": datetime.datetime.now().isoformat(timespec="seconds")}
    t0 = time.time()
    try:
        h.start()
        info = h.request({"op": "info"}, args.timeout)
    except (Fail, OSError) as f:
        summ["fatal"] = "info failed: %s" % f
        log("%s: %s" % (name, summ["fatal"]))
        h.kill()
        return summ, acc
    summ["info"] = info
    grammar = info.get("grammar") or ("json" if "json" in name.lower() else "general")
    summ["grammar"] = grammar
    ops = [o for o in OPS if o in info.get("ops", []) and (not args.ops or o in args.ops)]
    summ["ops"] = ops
    log("%s: %s grammar=%s ops=%s" % (name, info.get("impl"), grammar, ops))
    for op in ops:
        w = 64 if op.endswith("64") else 32
        fails = [0]
        top = time.time()
        if op.startswith("parse"):
            for src, it in parse_sources(args):
                n = 0
                if args.limit:
                    it = (e for i, e in zip(range(args.limit), it))
                for bt in batches(it, args.batch, args.max_chars, "s"):
                    res = call_batch(h, op, "s", [e["s"] for e in bt], args, fails)
                    for e, r in zip(bt, res):
                        eval_parse(acc, op, w, grammar, src, e, r)
                    n += len(bt)
                acc.tested.setdefault(op, {})[src] = n
                log("  %s %s %s: %d entries" % (name, op, src, n))
        else:
            rows = load_jsonl(os.path.join(CORPUS, "print%d.jsonl" % w))
            if args.limit:
                rows = rows[:args.limit]
            for bt in batches(iter(rows), args.batch, args.max_chars, "b"):
                res = call_batch(h, op, "b", [e["b"] for e in bt], args, fails)
                for e, r in zip(bt, res):
                    eval_print(acc, op, w, e, r)
            acc.tested.setdefault(op, {})["corpus"] = len(rows)
            log("  %s %s: %d entries" % (name, op, len(rows)))
        acc.bump(op, "seconds", round(time.time() - top, 1))
    h.kill()
    summ["restarts"] = h.restarts
    summ["seconds"] = round(time.time() - t0, 1)
    return summ, acc


def write_impl(summ, acc):
    safe = re.sub(r"[^A-Za-z0-9._+-]", "_", summ["impl"])
    with open(os.path.join(RESULTS, safe + ".jsonl"), "w") as f:
        for r in acc.records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    summ["tested"] = acc.tested
    summ["counts"] = acc.counts
    summ["notes"] = acc.extra
    summ["syntax"] = acc.syntax
    summ["corpus"] = json.load(open(os.path.join(CORPUS, "MANIFEST.json")))["files"]
    with open(os.path.join(RESULTS, safe + ".summary.json"), "w") as f:
        json.dump(summ, f, indent=1, ensure_ascii=False)


def write_summary_md():
    sums = []
    for p in sorted(glob.glob(os.path.join(RESULTS, "*.summary.json"))):
        try:
            sums.append(json.load(open(p)))
        except ValueError:
            pass
    L = ["# float-conformance results", "",
         "Generated %s. Oracle: exact integer arithmetic (oracle/oracle.py). "
         "Counts are over all entries; example records (capped) are in results/<impl>.jsonl." %
         datetime.datetime.now().isoformat(timespec="seconds"), ""]
    short = {"PARSE_MISROUND": "misround", "PARSE_REJECT": "reject", "PARSE_REJECT_RANGE": "reject-range*",
             "PARSE_ACCEPT_INVALID": "accept-invalid", "PRINT_NOT_ROUNDTRIP": "NOT_ROUNDTRIP",
             "PRINT_NOT_SHORTEST": "not-shortest", "PRINT_NOT_CLOSEST": "not-closest",
             "ERROR": "error", "CRASH": "crash", "TIMEOUT": "timeout"}
    L.append("| impl | version | grammar | op | tested | " + " | ".join(short[c] for c in CATS) + " |")
    L.append("|" + "---|" * (5 + len(CATS)))
    for s in sums:
        if "fatal" in s:
            L.append("| %s | | | | FATAL: %s |" % (s["impl"], s["fatal"]) + " |" * len(CATS))
            continue
        for op in s.get("ops", []):
            t = sum(s.get("tested", {}).get(op, {}).values())
            c = s.get("counts", {}).get(op, {})
            L.append("| %s | %s | %s | %s | %d | " % (s["impl"], s["info"].get("impl", ""), s["grammar"], op, t)
                     + " | ".join(str(c.get(k, 0)) if c.get(k) else "." for k in CATS) + " |")
    L += ["", "\\* reject-range: rejection of valid input whose correct result is +-inf or "
          "underflows to 0 (implementation-defined; informational).", ""]
    notes = [(s["impl"], op, k, v) for s in sums for op, d in s.get("notes", {}).items()
             for k, v in d.items() if k != "seconds" and not k.startswith("nonfinite")]
    if notes:
        L += ["## Notes", ""]
        for impl, op, k, v in notes:
            L.append("- %s %s: %s = %s" % (impl, op, k, v))
        L.append("")
    nf = [(s["impl"], op, k[len("nonfinite:"):]) for s in sums for op, d in s.get("notes", {}).items()
          for k in d if k.startswith("nonfinite:")]
    if nf:
        L += ["## Non-finite printing (informational)", ""]
        for impl, op, k in nf:
            L.append("- %s %s: %s" % (impl, op, k))
        L.append("")
    syn_ops = [(s["impl"], op) for s in sums for op in s.get("syntax", {})]
    if syn_ops:
        L += ["## Syntax cases (implementation-defined unless the impl uses the json grammar)", "",
              "A = accepted with the expected value, A! = accepted with a different value, "
              "A? = accepted (no reference value), R = rejected.", ""]
        L.append("| input | json-valid | " + " | ".join("%s %s" % x for x in syn_ops) + " |")
        L.append("|" + "---|" * (2 + len(syn_ops)))
        syn = load_jsonl(os.path.join(CORPUS, "syntax.jsonl"))
        for e in syn:
            row = []
            for s in sums:
                for op, d in s.get("syntax", {}).items():
                    v = d.get(e["s"], "-")
                    want = e["b64"] if op.endswith("64") else e["b32"]
                    if v.startswith("accept:"):
                        gb = v[7:]
                        if want is None:
                            v = "A?"
                        else:
                            F = O.F64 if op.endswith("64") else O.F32
                            same = gb == want or (O.is_nan(int(gb, 16), F) and O.is_nan(int(want, 16), F))
                            v = "A" if same else "A! " + gb
                    elif v == "reject":
                        v = "R"
                    row.append(v)
            L.append("| `%s` | %s | " % (json.dumps(e["s"], ensure_ascii=False)[1:-1].replace("|", "\\|"),
                                         "yes" if e["json"] else "no") + " | ".join(row) + " |")
    with open(os.path.join(RESULTS, "SUMMARY.md"), "w") as f:
        f.write("\n".join(L) + "\n")


def discover(include_test):
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "harness", "*", "impls.json"))):
        d = os.path.dirname(p)
        if os.path.basename(d).startswith("_") and not include_test:
            continue
        for name, argv in json.load(open(p)).items():
            out.append((name, argv, d))
    return out


def main():
    global RESULTS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--impl", action="append", help="run only these impl names (repeatable)")
    ap.add_argument("--harness", action="append", help="run only impls from these harness dirs")
    ap.add_argument("--ops", nargs="*", choices=OPS)
    ap.add_argument("--include-test", action="store_true", help="include harness/_* test dirs")
    ap.add_argument("--tao", choices=["full", "sample", "none"], default="full")
    ap.add_argument("--tao-every", type=int, default=50)
    ap.add_argument("--limit", type=int, default=0, help="max entries per source (debug)")
    ap.add_argument("--batch", type=int, default=20000)
    ap.add_argument("--max-chars", type=int, default=4_000_000)
    ap.add_argument("--timeout", type=float, default=30.0, help="base seconds per request")
    ap.add_argument("--timeout-per-entry", type=float, default=0.002)
    ap.add_argument("--max-bisect-failures", type=int, default=200)
    ap.add_argument("--cap", type=int, default=50, help="example records kept per (op, category)")
    ap.add_argument("--summary-only", action="store_true")
    ap.add_argument("--results", default=RESULTS, help="output directory (default results/)")
    args = ap.parse_args()
    RESULTS = os.path.abspath(args.results)
    os.makedirs(RESULTS, exist_ok=True)
    if not args.summary_only:
        impls = discover(args.include_test or bool(args.harness))
        if args.impl:
            impls = [x for x in impls if x[0] in args.impl]
        if args.harness:
            impls = [x for x in impls if os.path.basename(x[2]) in args.harness]
        if not impls:
            log("no impls selected")
        for name, argv, d in impls:
            summ, acc = run_impl(name, argv, d, args)
            write_impl(summ, acc)
            log("%s done: %s" % (name, json.dumps(acc.counts)))
    write_summary_md()


if __name__ == "__main__":
    main()
