// float-conformance harness: Node.js Number(s) / parseFloat(s) / JSON.parse,
// String(x) / JSON.stringify([x]).  argv[2] selects the implementation.
import { createInterface } from "node:readline";

const IMPL = process.argv[2] || "node-Number";
const buf = new ArrayBuffer(8);
const dv = new DataView(buf);

function bits64(x) {
  if (typeof x !== "number") throw new Error("not a number: " + typeof x);
  dv.setFloat64(0, x);
  return "0x" + dv.getBigUint64(0).toString(16).padStart(16, "0");
}
function from64(h) {
  if (!/^0[xX][0-9a-fA-F]{16}$/.test(h)) throw new Error("bad hex");
  dv.setBigUint64(0, BigInt(h));
  return dv.getFloat64(0);
}
function unwrap(v) {
  if (!Array.isArray(v) || v.length !== 1) throw new Error("not a one-element array");
  return v[0];
}
function stripArray(t) {
  if (typeof t !== "string" || t[0] !== "[" || t[t.length - 1] !== "]")
    throw new Error("unexpected serialization");
  return t.slice(1, -1);
}

// Number(s) and parseFloat(s) signal "not a number" by returning NaN (no
// StringNumericLiteral spells NaN), so NaN is reported as a rejection.
function num(x) {
  if (Number.isNaN(x)) throw new Error("NaN (not a numeric literal)");
  return x;
}

const node = `Node.js ${process.version} (V8 ${process.versions.v8})`;
const IMPLS = {
  "node-Number": {
    impl: `${node} Number(s) / String(x)`, grammar: "general",
    ops: { parse64: (s) => bits64(num(Number(s))), print64: (h) => String(from64(h)) },
  },
  "node-parseFloat": {
    impl: `${node} parseFloat(s)`, grammar: "general",
    ops: { parse64: (s) => bits64(num(parseFloat(s))) },  // print64 identical to node-Number
  },
  "node-json": {
    impl: `${node} JSON.parse / JSON.stringify`, grammar: "json",
    ops: {
      parse64: (s) => bits64(unwrap(JSON.parse("[" + s + "]"))),
      print64: (h) => stripArray(JSON.stringify([from64(h)])),
    },
  },
};

const sel = IMPLS[IMPL];
function err(e) {
  const m = String(e && e.message !== undefined ? e.message : e).replace(/[\r\n]/g, " ").slice(0, 120);
  return "err:" + ((e && e.name) || "Error") + ": " + m;
}

const rl = createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on("line", (line) => {
  if (!line.trim()) return;
  let resp;
  try {
    const req = JSON.parse(line);
    if (!sel) resp = { error: "unknown impl " + IMPL };
    else if (req.op === "info") resp = { impl: sel.impl, ops: Object.keys(sel.ops), grammar: sel.grammar };
    else if (sel.ops[req.op]) {
      const fn = sel.ops[req.op];
      const items = req.op.startsWith("parse") ? req.s : req.b;
      resp = {
        r: items.map((it) => {
          try { return fn(it); } catch (e) { return err(e); }
        }),
      };
    } else resp = { error: "unsupported op " + JSON.stringify(req.op) };
  } catch (e) {
    resp = { error: err(e) };
  }
  process.stdout.write(JSON.stringify(resp) + "\n");
});
