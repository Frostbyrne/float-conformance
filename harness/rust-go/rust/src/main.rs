// float-conformance harness for Rust implementations.
// One binary; implementation selected by argv[1]. JSON lines in, JSON lines out.
// Versions below must match the `=` pins in Cargo.toml (Cargo.lock is committed too).
use serde_json::{json, Value};
use std::io::{BufRead, Write};
use std::panic::{catch_unwind, AssertUnwindSafe};

const SERDE_JSON_VER: &str = "1.0.157";
const SIMD_JSON_VER: &str = "0.19.0";
const LEXICAL_CORE_VER: &str = "1.0.6";
const RYU_VER: &str = "1.0.23";
const RUSTC_VER: &str = env!("FC_RUSTC_VERSION");

#[cfg(feature = "float_roundtrip")]
const ROUNDTRIP: bool = true;
#[cfg(not(feature = "float_roundtrip"))]
const ROUNDTRIP: bool = false;

type R = Result<String, String>;

fn hex64(x: f64) -> String {
    format!("0x{:016x}", x.to_bits())
}
fn hex32(x: f32) -> String {
    format!("0x{:08x}", x.to_bits())
}
fn bits64(s: &str) -> Result<f64, String> {
    let h = s.strip_prefix("0x").ok_or("bad bits")?;
    if h.len() != 16 {
        return Err("bad bits".into());
    }
    u64::from_str_radix(h, 16).map(f64::from_bits).map_err(|_| "bad bits".into())
}
fn bits32(s: &str) -> Result<f32, String> {
    let h = s.strip_prefix("0x").ok_or("bad bits")?;
    if h.len() != 8 {
        return Err("bad bits".into());
    }
    u32::from_str_radix(h, 16).map(f32::from_bits).map_err(|_| "bad bits".into())
}

/// Extract the single number text from a serialized one-element array "[...]".
fn strip_array(t: &str) -> R {
    let t2 = t.trim();
    if t2.len() >= 2 && t2.starts_with('[') && t2.ends_with(']') {
        let inner = t2[1..t2.len() - 1].trim();
        if inner.is_empty() {
            return Err(format!("empty serialization: {}", t));
        }
        Ok(inner.to_string())
    } else {
        Err(format!("unexpected serialization: {}", t))
    }
}

struct Impl {
    name: &'static str,
    version: String,
    grammar: &'static str,
    parse64: Option<fn(&str) -> R>,
    parse32: Option<fn(&str) -> R>,
    print64: Option<fn(f64) -> R>,
    print32: Option<fn(f32) -> R>,
}

// ---- Rust std ----
fn std_p64(s: &str) -> R {
    s.parse::<f64>().map(hex64).map_err(|e| e.to_string())
}
fn std_p32(s: &str) -> R {
    s.parse::<f32>().map(hex32).map_err(|e| e.to_string())
}
fn std_f64(x: f64) -> R {
    Ok(format!("{}", x))
}
fn std_f32(x: f32) -> R {
    Ok(format!("{}", x))
}

// ---- serde_json ----
fn sj_p64(s: &str) -> R {
    let doc = format!("[{}]", s);
    let v: Vec<f64> = serde_json::from_str(&doc).map_err(|e| e.to_string())?;
    if v.len() != 1 {
        return Err("not a one-element array".into());
    }
    Ok(hex64(v[0]))
}
// serde_json has no binary32 number parser: Vec<f32> deserialization goes through f64
// and then `as f32` (double rounding). Exposed as parse32 deliberately (normal API).
fn sj_p32(s: &str) -> R {
    let doc = format!("[{}]", s);
    let v: Vec<f32> = serde_json::from_str(&doc).map_err(|e| e.to_string())?;
    if v.len() != 1 {
        return Err("not a one-element array".into());
    }
    Ok(hex32(v[0]))
}
fn sj_f64(x: f64) -> R {
    strip_array(&serde_json::to_string(&[x]).map_err(|e| e.to_string())?)
}
fn sj_f32(x: f32) -> R {
    strip_array(&serde_json::to_string(&[x]).map_err(|e| e.to_string())?)
}

// ---- simd-json (native value API for parse, serde-compatible writer for print) ----
fn simd_p64(s: &str) -> R {
    use simd_json::prelude::*;
    let mut doc = format!("[{}]", s).into_bytes();
    let v = simd_json::to_borrowed_value(&mut doc).map_err(|e| e.to_string())?;
    let a = v.as_array().ok_or("not an array")?;
    if a.len() != 1 {
        return Err("not a one-element array".into());
    }
    // cast_f64: integer literals (I64/U64 nodes) are converted with `as f64` (RNE);
    // as_f64 would return None for them.
    let x = a[0].cast_f64().ok_or("element is not a number")?;
    Ok(hex64(x))
}
fn simd_f64(x: f64) -> R {
    strip_array(&simd_json::to_string(&[x]).map_err(|e| e.to_string())?)
}

// ---- lexical-core ----
fn lex_p64(s: &str) -> R {
    lexical_core::parse::<f64>(s.as_bytes()).map(hex64).map_err(|e| format!("{:?}", e))
}
fn lex_p32(s: &str) -> R {
    lexical_core::parse::<f32>(s.as_bytes()).map(hex32).map_err(|e| format!("{:?}", e))
}
fn lex_f64(x: f64) -> R {
    let mut buf = [0u8; lexical_core::BUFFER_SIZE];
    let out = lexical_core::write(x, &mut buf);
    Ok(String::from_utf8_lossy(out).into_owned())
}
fn lex_f32(x: f32) -> R {
    let mut buf = [0u8; lexical_core::BUFFER_SIZE];
    let out = lexical_core::write(x, &mut buf);
    Ok(String::from_utf8_lossy(out).into_owned())
}

// ---- ryu ----
fn ryu_f64(x: f64) -> R {
    Ok(ryu::Buffer::new().format(x).to_string())
}
fn ryu_f32(x: f32) -> R {
    Ok(ryu::Buffer::new().format(x).to_string())
}

fn impls() -> Vec<Impl> {
    let mut v = Vec::new();
    if ROUNDTRIP {
        v.push(Impl {
            name: "rust-serde_json-float_roundtrip",
            version: format!("serde_json {} +float_roundtrip (rustc {})", SERDE_JSON_VER, RUSTC_VER),
            grammar: "json",
            parse64: Some(sj_p64),
            parse32: Some(sj_p32),
            print64: Some(sj_f64),
            print32: Some(sj_f32),
        });
        return v;
    }
    v.push(Impl {
        name: "rust-std",
        version: format!("Rust std {}", RUSTC_VER),
        grammar: "general",
        parse64: Some(std_p64),
        parse32: Some(std_p32),
        print64: Some(std_f64),
        print32: Some(std_f32),
    });
    v.push(Impl {
        name: "rust-serde_json",
        version: format!("serde_json {} default features (rustc {})", SERDE_JSON_VER, RUSTC_VER),
        grammar: "json",
        parse64: Some(sj_p64),
        parse32: Some(sj_p32),
        print64: Some(sj_f64),
        print32: Some(sj_f32),
    });
    v.push(Impl {
        name: "rust-simd-json",
        version: format!("simd-json {} default features (rustc {})", SIMD_JSON_VER, RUSTC_VER),
        grammar: "json",
        parse64: Some(simd_p64),
        parse32: None,
        print64: Some(simd_f64),
        print32: None,
    });
    v.push(Impl {
        name: "rust-lexical-core",
        version: format!("lexical-core {} (rustc {})", LEXICAL_CORE_VER, RUSTC_VER),
        grammar: "general",
        parse64: Some(lex_p64),
        parse32: Some(lex_p32),
        print64: Some(lex_f64),
        print32: Some(lex_f32),
    });
    v.push(Impl {
        name: "rust-ryu",
        version: format!("ryu crate {} Buffer::format (rustc {})", RYU_VER, RUSTC_VER),
        grammar: "general",
        parse64: None,
        parse32: None,
        print64: Some(ryu_f64),
        print32: Some(ryu_f32),
    });
    v
}

fn guard<T>(f: impl FnOnce() -> Result<T, String>) -> Result<T, String> {
    match catch_unwind(AssertUnwindSafe(f)) {
        Ok(r) => r,
        Err(p) => {
            let m = p
                .downcast_ref::<&str>()
                .map(|s| s.to_string())
                .or_else(|| p.downcast_ref::<String>().cloned())
                .unwrap_or_default();
            Err(format!("panic {}", m))
        }
    }
}

fn wrap(r: R) -> String {
    match r {
        Ok(s) => s,
        Err(e) => format!("err:{}", e),
    }
}

fn handle(im: &Impl, line: &str) -> Value {
    let req: Value = match serde_json::from_str(line) {
        Ok(v) => v,
        Err(e) => return json!({"error": format!("bad request: {}", e)}),
    };
    let op = req.get("op").and_then(|o| o.as_str()).unwrap_or("");
    if op == "info" {
        let mut ops = vec![];
        if im.parse64.is_some() { ops.push("parse64"); }
        if im.parse32.is_some() { ops.push("parse32"); }
        if im.print64.is_some() { ops.push("print64"); }
        if im.print32.is_some() { ops.push("print32"); }
        return json!({"impl": format!("{} [{}]", im.name, im.version), "ops": ops, "grammar": im.grammar});
    }
    let key = if op.starts_with("parse") { "s" } else { "b" };
    let items: Vec<&str> = match req.get(key).and_then(|a| a.as_array()) {
        Some(a) => a.iter().map(|x| x.as_str().unwrap_or("\u{0}<non-string>")).collect(),
        None => return json!({"error": format!("missing array '{}'", key)}),
    };
    let out: Vec<String> = match op {
        "parse64" => match im.parse64 {
            Some(f) => items.iter().map(|s| wrap(guard(|| f(s)))).collect(),
            None => return json!({"error": "unsupported op"}),
        },
        "parse32" => match im.parse32 {
            Some(f) => items.iter().map(|s| wrap(guard(|| f(s)))).collect(),
            None => return json!({"error": "unsupported op"}),
        },
        "print64" => match im.print64 {
            Some(f) => items.iter().map(|b| wrap(guard(|| f(bits64(b)?)))).collect(),
            None => return json!({"error": "unsupported op"}),
        },
        "print32" => match im.print32 {
            Some(f) => items.iter().map(|b| wrap(guard(|| f(bits32(b)?)))).collect(),
            None => return json!({"error": "unsupported op"}),
        },
        _ => return json!({"error": format!("unknown op {}", op)}),
    };
    json!({ "r": out })
}

fn main() {
    std::panic::set_hook(Box::new(|_| {})); // panics are reported per entry as err:panic
    let args: Vec<String> = std::env::args().collect();
    let all = impls();
    let name = args.get(1).map(|s| s.as_str()).unwrap_or("");
    let im = match all.iter().find(|i| i.name == name) {
        Some(i) => i,
        None => {
            eprintln!("usage: {} <impl>; available: {}", args[0],
                all.iter().map(|i| i.name).collect::<Vec<_>>().join(" "));
            std::process::exit(2);
        }
    };
    let stdin = std::io::stdin();
    let stdout = std::io::stdout();
    let mut out = stdout.lock();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.trim().is_empty() {
            continue;
        }
        let resp = match catch_unwind(AssertUnwindSafe(|| handle(im, &line))) {
            Ok(v) => v,
            Err(_) => json!({"error": "panic in request handler"}),
        };
        let _ = writeln!(out, "{}", resp);
        let _ = out.flush();
    }
}
