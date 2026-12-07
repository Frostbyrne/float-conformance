# lexical-core 1.0.6: f32 output not always shortest

**Status: NEW** (searched Alexhuszagh/rust-lexical for "shortest", "f32 write"; #67 is about
comments in the Dragonbox code). No float-writing changes on master since the 1.0.6 tag
(master `afb2efa651`, 2026-03-12, only docs/agent files after `c37664bb94`).

`lexical_core::write` for some `f32` values emits one more significant digit than needed. The
output round-trips and is the closest decimal of its own length, but it is not the shortest
round-tripping representation that lexical's Dragonbox-based writer is meant to produce. The same
values are written shortest by `ryu` and Rust std. Full run: print32 30 PRINT_NOT_SHORTEST
(all integer-valued floats with magnitude between 2^24 and about 6e9, written in positional notation), print64 clean.

Reproducer: `findings/repro/lexical-core/` (pins lexical-core =1.0.6, ryu =1.0.23)

    cd findings/repro/lexical-core && CARGO_TARGET_DIR=/tmp/lex nice -n 19 cargo run -q -j1 --release

    0x4c44f37c  lexical 51629552.0     ryu 51629550.0     std 51629550     lexical round-trips: true
    0x4cce9b16  lexical 108320944.0    ryu 108320940.0    std 108320940    lexical round-trips: true
    0x4c60e05e  lexical 58950010.0     ryu 58950010.0     std 58950010     lexical round-trips: true
    0x4c1f2ac4  lexical 41724690.0     ryu 41724690.0     std 41724690     lexical round-trips: true

Verified: `verify.py print32 0x4c44f37c 51629552.0` → roundtrip True, shortest False (n*=7, got 8).

Informational: print32 61 NOT_CLOSEST are all exact ties resolved upward (no tie rule is
specified); parse64/parse32 clean.
