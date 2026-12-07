# serde_json 1.0.157 (default features): valid finite numbers near f64::MAX rejected

**Status: NEW** (no matching issue in serde-rs/json; searched "out of range", "NumberOutOfRange",
"f64::MAX", "1.7976931348623157e308", "float_roundtrip"). Present on master (`fb0e0849a5`, 2026-12-07):
`src/de.rs` `f64_from_parts` (non-`float_roundtrip` build) multiplies `significand as f64` by a power
of ten and returns `NumberOutOfRange` when the *intermediate* product is infinite.

Classification: rejecting valid input (candidate bug). The default build is documented as not
correctly rounded (enable `float_roundtrip`), so its ~1-ulp misrounds (parse64 and parse32 double
rounding) are classified as documented behaviour; the rejection of a finite value is not covered by
that documentation.

## Reproducer (public API only)
`findings/repro/serde_json/` (Cargo.toml pins `serde_json = "=1.0.157"`)

    cd findings/repro/serde_json && CARGO_TARGET_DIR=/tmp/sj nice -n 19 cargo run -q -j1 --release
    CARGO_TARGET_DIR=/tmp/sj-rt nice -n 19 cargo run -q -j1 --release --features float_roundtrip

Default features:

    1.7976931348623157e308       -> Ok(1.7976931348623157e308) bits 0x7fefffffffffffff
    1.7976931348623158e308       -> Err(number out of range at line 1 column 22)
    179769313486231580000e288    -> Err(number out of range at line 1 column 25)
    core::str::parse::<f64>      -> 1.7976931348623157e308 bits 0x7fefffffffffffff

With `float_roundtrip` all three give `Ok(1.7976931348623157e308)`.

Full run: 22 PARSE_REJECT in parse64, e.g. `1.7976931348623158E+308` (Tao corpus),
`1.797693134862315708145274e308` (boundary64).

## Verification
`python3 -I findings/repro/verify.py parse64 1.7976931348623158e308` → oracle 0x7fefffffffffffff,
CPython 0x7fefffffffffffff. The midpoint to 2^1024 is 1.797693134862315807937...e308, so the input
is below it and must round to f64::MAX.
