// serde_json (default features): a valid finite JSON number just below the
// overflow threshold is rejected with "number out of range".
// 1.7976931348623158e308 rounds to f64::MAX (0x7fefffffffffffff); it lies below
// the midpoint between f64::MAX and 2^1024 (1.797693134862315807...e308).
fn main() {
    for s in ["1.7976931348623157e308", "1.7976931348623158e308", "179769313486231580000e288"] {
        let r: Result<f64, _> = serde_json::from_str(s);
        match r {
            Ok(v) => println!("{:<28} -> Ok({:e}) bits {:#018x}", s, v, v.to_bits()),
            Err(e) => println!("{:<28} -> Err({})", s, e),
        }
    }
    let std: f64 = "1.7976931348623158e308".parse().unwrap();
    println!("core::str::parse::<f64>      -> {:e} bits {:#018x}", std, std.to_bits());
}
