fn main() {
    let rustc = std::env::var("RUSTC").unwrap_or_else(|_| "rustc".into());
    let v = std::process::Command::new(rustc).arg("--version").output()
        .ok().and_then(|o| String::from_utf8(o.stdout).ok())
        .map(|s| s.trim().trim_start_matches("rustc ").to_string()).unwrap_or_else(|| "unknown".into());
    println!("cargo:rustc-env=FC_RUSTC_VERSION={}", v);
    println!("cargo:rerun-if-changed=build.rs");
}
