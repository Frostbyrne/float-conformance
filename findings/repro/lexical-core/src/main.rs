// lexical-core 1.0.6: f32 formatting is not always the shortest round-tripping
// representation (one extra significant digit). ryu and Rust std give the shortest.
fn main() {
    for bits in [0x4c44f37cu32, 0x4cce9b16, 0x4c60e05e, 0x4c1f2ac4] {
        let x = f32::from_bits(bits);
        let mut buf = [0u8; lexical_core::BUFFER_SIZE];
        let lex = std::str::from_utf8(lexical_core::write(x, &mut buf)).unwrap().to_string();
        let mut rb = ryu::Buffer::new();
        let back: f32 = lex.parse().unwrap();
        println!("{:#010x}  lexical {:<14} ryu {:<14} std {:<12} lexical round-trips: {}",
                 bits, lex, rb.format(x), x, back.to_bits() == bits);
    }
}
