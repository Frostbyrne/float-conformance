# Outreach

Ready-to-file upstream reports, one per finding. **Before filing, check each project's CONTRIBUTING file for AI-report policies** (stb, for example, forbids them) and search the tracker for duplicates again; searches were done on 2026-12-07. Evidence and reproducers are in `findings/`.

| # | Target | Title | Evidence |
|---|---|---|---|
| 1 | https://github.com/serde-rs/json/issues/new | Default (non-float_roundtrip) parser rejects finite values that round to f64::MAX | findings/serde_json.md |
| 2 | https://github.com/goccy/go-json/issues/new | float32 decoding rounds twice and rejects values rounding to MaxFloat32 | findings/goccy-go-json.md |
| 3 | https://github.com/json-iterator/go/issues/new | float32 fast path misrounds when the number is followed by more input | findings/json-iterator.md |
| 4 | https://github.com/Tencent/rapidjson/issues/new | kParseFullPrecisionFlag: digits after the 768th are dropped without a sticky bit, so values just above halfway round down | findings/rapidjson.md |
| 5 | https://github.com/Alexhuszagh/rust-lexical/issues/new | f32 write is not always shortest (0x4c44f37c → 51629552.0) | findings/lexical-core.md |
| 6 | https://github.com/numpy/numpy/issues/new | np.float32(str) rounds through float64 (double rounding) | findings/numpy.md |
| 7 | https://github.com/google/gson/issues/new | float deserialization rounds twice via (float) nextDouble() | findings/gson.md |
| 8 | https://github.com/JamesNK/Newtonsoft.Json/issues/new | float deserialization rounds twice | findings/newtonsoft-json.md |
| 9 | https://bugs.ruby-lang.org (Redmine, needs an account) | String#to_f / Float() drop significant digits after the 60th, so exact ties round wrong | findings/ruby.md |
| 10 | https://github.com/php/php-src/issues/new | zend_strtod clamps decimal exponents at 19999 ("1"+20000 zeros+"e-20000" → 10) | findings/php.md |
| 11 (note on existing) | https://github.com/dotnet/runtime/issues/134839 | additional trigger: exactly 112 or 767 significant digits | findings/dotnet.md |
| 12 (note) | https://github.com/ijl/orjson | orjson bundles yyjson 0.13, whose tie-plus-750-zeros bug is fixed on yyjson master; bump the vendored copy | findings/yyjson.md |

## Log
| Date | Item | Status |
|---|---|---|
| 2026-12-07 | all | drafted |
| 2026-12-07 | 1 serde_json | filed https://github.com/serde-rs/json/issues/1385 |
| 2026-12-07 | 2 goccy/go-json | filed https://github.com/goccy/go-json/issues/793 |
| 2026-12-07 | 3 json-iterator | skipped: repository is archived (read-only) |
| 2026-12-07 | 4 rapidjson | filed https://github.com/Tencent/rapidjson/issues/2442 |
| 2026-12-07 | 5 lexical-core | skipped: AGENTS.md rejects LLM-made issues without human review |
| 2026-12-07 | 6 numpy | skipped: numpy AI policy forbids AI-generated issue descriptions |
| 2026-12-07 | 7 gson | filed https://github.com/google/gson/issues/3209 |
| 2026-12-07 | 8 Newtonsoft.Json | filed https://github.com/JamesNK/Newtonsoft.Json/issues/3152 |
| 2026-12-07 | 9 Ruby | needs a human: bugs.ruby-lang.org Redmine account |
| 2026-12-07 | 10 php-src | filed https://github.com/php/php-src/issues/26144 (LLM paragraphs quoted per CONTRIBUTING) |
| 2026-12-07 | 11 dotnet/runtime#134839 | comment https://github.com/dotnet/runtime/issues/134839#issuecomment-7484180406 |
| 2026-12-07 | 12 orjson | skipped: issues disabled on ijl/orjson |

| 2026-12-09 | php/php-src#26144: devnexen: low priority, "fuzzer territory"; prefers the fix upstream (zend_strtod derives from dtoa) to avoid divergence | acknowledged; no reply |
| 2026-12-12 | 10 php-src | #26144 closed by us (not planned): the maintainers (devnexen, adapik) called it low impact, in fuzzer territory, and better fixed in upstream dtoa (David Gay). Closed with thanks; not escalated. |
