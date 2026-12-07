#!/bin/sh
# Builds the Rust and Go harnesses from PINNED versions. Single core, nice 19.
# Rust (rust/Cargo.toml '=' pins + committed rust/Cargo.lock, built with --locked):
#   serde_json 1.0.157, simd-json 0.19.0, lexical-core 1.0.6, ryu 1.0.23 (serde 1.0.229)
#   Built twice into separate target dirs: default features -> rust-harness,
#   --features float_roundtrip (serde_json/float_roundtrip) -> rust-harness-rt.
#   Rust std = system toolchain (verified with rustc 1.97.1); reported by `info`.
# Go (go/go.mod + go/go.sum):
#   github.com/goccy/go-json v0.12.0 (c0214cb91f1b089efa0b90ba6fc858dbeae133a2)
#   github.com/json-iterator/go v1.1.12 (+ modern-go/reflect2 v1.0.2, concurrent 2018-02-28)
#   strconv / encoding/json = system Go (verified with go1.26.5); reported by `info`.
set -eu
cd "$(dirname "$0")"
nice -n 19 cargo build --manifest-path rust/Cargo.toml --release --locked -j1 \
  --target-dir rust/target
nice -n 19 cargo build --manifest-path rust/Cargo.toml --release --locked -j1 \
  --features float_roundtrip --target-dir rust/target-rt
cp rust/target/release/rust-harness ./rust-harness
cp rust/target-rt/release/rust-harness ./rust-harness-rt
(cd go && GOTOOLCHAIN=local GOFLAGS=-mod=readonly nice -n 19 go build -p 1 -trimpath -o ../go-harness .)
echo "built: rust-harness rust-harness-rt go-harness"
