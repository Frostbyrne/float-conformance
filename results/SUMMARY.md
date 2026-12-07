# float-conformance results

Generated 2026-12-07T07:38:18. Oracle: exact integer arithmetic (oracle/oracle.py). Counts are over all entries; example records (capped) are in results/<impl>.jsonl.


## Run parameters (integration run, 2026-12-07)
- Full corpus, no subsampling: parse.jsonl (60,769) + syntax.jsonl (86) + all 5,299,993 Tao lines
  (pinned 55d79b18) per parse op; print64.jsonl (32,429) and print32.jsonl (29,389) per print op.
- 58 impls in 2 driver processes (`nice -n 19`, each driver + one harness process), 06:27:29-07:38:07
  (70.6 min). python-selftest results are from the earlier oracle-step run on the same corpus.
- A sampled pre-run (Tao every 5th line) was used for triage; its output is not kept here.
- No CRASH, TIMEOUT or ERROR in any impl.
- Classification (documented vs candidate bugs) and per-library write-ups: `findings/CLASSIFICATION.md`,
  `findings/<library>.md`, reproducers in `findings/repro/`.

| impl | version | grammar | op | tested | misround | reject | reject-range* | accept-invalid | NOT_ROUNDTRIP | not-shortest | not-closest | error | crash | timeout |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cjson | cJSON 1.7.19 (c859b25da02955fef659d658b8f324b5cde87be3) | json | parse64 | 5360848 | . | . | . | 13 | . | . | . | . | . | . |
| cjson | cJSON 1.7.19 (c859b25da02955fef659d658b8f324b5cde87be3) | json | print64 | 32429 | . | . | . | . | 4798 | 10168 | . | . | . | . |
| dotnet-newtonsoft-json | Newtonsoft.Json 13.0.4+4e13299d4b0ec96bd4df9954ef646bd2d1b5bf2a (JsonConvert defaults) on .NET 10.0.9 | json | parse64 | 5360848 | . | . | . | 184 | . | . | . | . | . | . |
| dotnet-newtonsoft-json | Newtonsoft.Json 13.0.4+4e13299d4b0ec96bd4df9954ef646bd2d1b5bf2a (JsonConvert defaults) on .NET 10.0.9 | json | parse32 | 5360848 | 4964 | . | . | 184 | . | . | . | . | . | . |
| dotnet-newtonsoft-json | Newtonsoft.Json 13.0.4+4e13299d4b0ec96bd4df9954ef646bd2d1b5bf2a (JsonConvert defaults) on .NET 10.0.9 | json | print64 | 32429 | . | . | . | . | 3 | . | . | . | . | . |
| dotnet-newtonsoft-json | Newtonsoft.Json 13.0.4+4e13299d4b0ec96bd4df9954ef646bd2d1b5bf2a (JsonConvert defaults) on .NET 10.0.9 | json | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| dotnet-system-text-json | System.Text.Json 10.0.9+901ca941248413c79832d2fdbd709da0c4386353 (default JsonSerializerOptions) on .NET 10.0.9 | json | parse64 | 5360848 | 4 | . | . | . | . | . | . | . | . | . |
| dotnet-system-text-json | System.Text.Json 10.0.9+901ca941248413c79832d2fdbd709da0c4386353 (default JsonSerializerOptions) on .NET 10.0.9 | json | parse32 | 5360848 | 66 | . | . | . | . | . | . | . | . | . |
| dotnet-system-text-json | System.Text.Json 10.0.9+901ca941248413c79832d2fdbd709da0c4386353 (default JsonSerializerOptions) on .NET 10.0.9 | json | print64 | 32429 | . | . | . | . | 3 | . | . | . | . | . |
| dotnet-system-text-json | System.Text.Json 10.0.9+901ca941248413c79832d2fdbd709da0c4386353 (default JsonSerializerOptions) on .NET 10.0.9 | json | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| dotnet | System.Double/Single Parse+ToString (.NET 10.0.9, System.Private.CoreLib 10.0.9-servicing.26270.113+901ca941248413c79832d2fdbd709da0c4386353) | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| dotnet | System.Double/Single Parse+ToString (.NET 10.0.9, System.Private.CoreLib 10.0.9-servicing.26270.113+901ca941248413c79832d2fdbd709da0c4386353) | general | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| dotnet | System.Double/Single Parse+ToString (.NET 10.0.9, System.Private.CoreLib 10.0.9-servicing.26270.113+901ca941248413c79832d2fdbd709da0c4386353) | general | print64 | 32429 | . | . | . | . | 3 | . | . | . | . | . |
| dotnet | System.Double/Single Parse+ToString (.NET 10.0.9, System.Private.CoreLib 10.0.9-servicing.26270.113+901ca941248413c79832d2fdbd709da0c4386353) | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| double-conversion | double-conversion v3.4.0 9dd6227ee3e29807183e56877f0282aeb40b8b1e StringToDoubleConverter(NO_FLAGS)/EcmaScriptConverter().ToShortest | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| double-conversion | double-conversion v3.4.0 9dd6227ee3e29807183e56877f0282aeb40b8b1e StringToDoubleConverter(NO_FLAGS)/EcmaScriptConverter().ToShortest | general | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| double-conversion | double-conversion v3.4.0 9dd6227ee3e29807183e56877f0282aeb40b8b1e StringToDoubleConverter(NO_FLAGS)/EcmaScriptConverter().ToShortest | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| double-conversion | double-conversion v3.4.0 9dd6227ee3e29807183e56877f0282aeb40b8b1e StringToDoubleConverter(NO_FLAGS)/EcmaScriptConverter().ToShortest | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| dragonbox | dragonbox 1.1.3 3053a74ac81099591a12a55341a203d9688fbb92 jkj::dragonbox::to_chars | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| dragonbox | dragonbox 1.1.3 3053a74ac81099591a12a55341a203d9688fbb92 jkj::dragonbox::to_chars | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| fast_float | fast_float v9.0.0 7b546290044a3ad1f44ca7a36f42356048cc4f57 fast_float::from_chars | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| fast_float | fast_float v9.0.0 7b546290044a3ad1f44ca7a36f42356048cc4f57 fast_float::from_chars | general | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| fmt | {fmt} 12.2.1 208219daff58f2a7438f6931cc2ddc358acf33ef (FMT_VERSION=120201) fmt::format("{}") | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| fmt | {fmt} 12.2.1 208219daff58f2a7438f6931cc2ddc358acf33ef (FMT_VERSION=120201) fmt::format("{}") | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| gawk | gawk (GNU Awk 5.4.1, API 4.1, PMA Avon 8-g1, (GNU MPFR 4.2.2, GNU MP 6.3.0), input strnum + %a) | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| glibc-strtod | glibc 2.44 strtod/strtof (C locale) | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| glibc-strtod | glibc 2.44 strtod/strtof (C locale) | general | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| go-encoding-json | go-encoding-json [go1.26.5-X:nodwarf5; std] | json | parse64 | 5360848 | 382 | . | 30824 | . | . | . | . | . | . | . |
| go-encoding-json | go-encoding-json [go1.26.5-X:nodwarf5; std] | json | parse32 | 5360848 | 370 | . | 2052296 | . | . | . | . | . | . | . |
| go-encoding-json | go-encoding-json [go1.26.5-X:nodwarf5; std] | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| go-encoding-json | go-encoding-json [go1.26.5-X:nodwarf5; std] | json | print32 | 29389 | . | . | . | . | . | . | 1 | . | . | . |
| go-goccy-json | go-goccy-json [go1.26.5-X:nodwarf5; github.com/goccy/go-json v0.12.0 h1:pD+oWouAiz4yruwXIt/iT+lOMeyhr1aTtxzaMP/RgVI=] | json | parse64 | 5360848 | 382 | . | 30824 | . | . | . | . | . | . | . |
| go-goccy-json | go-goccy-json [go1.26.5-X:nodwarf5; github.com/goccy/go-json v0.12.0 h1:pD+oWouAiz4yruwXIt/iT+lOMeyhr1aTtxzaMP/RgVI=] | json | parse32 | 5360848 | 5120 | 22 | 2052296 | . | . | . | . | . | . | . |
| go-goccy-json | go-goccy-json [go1.26.5-X:nodwarf5; github.com/goccy/go-json v0.12.0 h1:pD+oWouAiz4yruwXIt/iT+lOMeyhr1aTtxzaMP/RgVI=] | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| go-goccy-json | go-goccy-json [go1.26.5-X:nodwarf5; github.com/goccy/go-json v0.12.0 h1:pD+oWouAiz4yruwXIt/iT+lOMeyhr1aTtxzaMP/RgVI=] | json | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| go-jsoniter | go-jsoniter [go1.26.5-X:nodwarf5; github.com/json-iterator/go v1.1.12 h1:PV8peI4a0ysnczrg+LtxykD8LfKY9ML6u2jnxaEnrnM=] | json | parse64 | 5360848 | 382 | . | 30824 | 3 | . | . | . | . | . | . |
| go-jsoniter | go-jsoniter [go1.26.5-X:nodwarf5; github.com/json-iterator/go v1.1.12 h1:PV8peI4a0ysnczrg+LtxykD8LfKY9ML6u2jnxaEnrnM=] | json | parse32 | 5360848 | 399 | . | 2052296 | 3 | . | . | . | . | . | . |
| go-jsoniter | go-jsoniter [go1.26.5-X:nodwarf5; github.com/json-iterator/go v1.1.12 h1:PV8peI4a0ysnczrg+LtxykD8LfKY9ML6u2jnxaEnrnM=] | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| go-jsoniter | go-jsoniter [go1.26.5-X:nodwarf5; github.com/json-iterator/go v1.1.12 h1:PV8peI4a0ysnczrg+LtxykD8LfKY9ML6u2jnxaEnrnM=] | json | print32 | 29389 | . | . | . | . | . | . | 1 | . | . | . |
| go-strconv | go-strconv [go1.26.5-X:nodwarf5; std] | general | parse64 | 5360848 | 382 | . | 30824 | . | . | . | . | . | . | . |
| go-strconv | go-strconv [go1.26.5-X:nodwarf5; std] | general | parse32 | 5360848 | 370 | . | 2052296 | . | . | . | . | . | . | . |
| go-strconv | go-strconv [go1.26.5-X:nodwarf5; std] | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| go-strconv | go-strconv [go1.26.5-X:nodwarf5; std] | general | print32 | 29389 | . | . | . | . | . | . | 1 | . | . | . |
| jansson | jansson 2.15.1 (dbb5fb3636e155fccfce4cd215de752779bd6971) | json | parse64 | 5360848 | 2 | 70368 | 30824 | 1 | . | . | . | . | . | . |
| jansson | jansson 2.15.1 (dbb5fb3636e155fccfce4cd215de752779bd6971) | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| java-gson | gson 2.15.0 (new Gson() defaults) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | parse64 | 5360848 | . | . | . | 196 | . | . | . | . | . | . |
| java-gson | gson 2.15.0 (new Gson() defaults) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | parse32 | 5360848 | 4964 | . | . | 196 | . | . | . | . | . | . |
| java-gson | gson 2.15.0 (new Gson() defaults) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-gson | gson 2.15.0 (new Gson() defaults) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| java-jackson-fast | jackson-databind 2.23.0 / jackson-core 2.23.0 (USE_FAST_DOUBLE_PARSER+USE_FAST_DOUBLE_WRITER) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | parse64 | 5360848 | 2 | 618 | 15 | . | . | . | . | . | . | . |
| java-jackson-fast | jackson-databind 2.23.0 / jackson-core 2.23.0 (USE_FAST_DOUBLE_PARSER+USE_FAST_DOUBLE_WRITER) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | parse32 | 5360848 | 2 | 75 | 558 | . | . | . | . | . | . | . |
| java-jackson-fast | jackson-databind 2.23.0 / jackson-core 2.23.0 (USE_FAST_DOUBLE_PARSER+USE_FAST_DOUBLE_WRITER) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-jackson-fast | jackson-databind 2.23.0 / jackson-core 2.23.0 (USE_FAST_DOUBLE_PARSER+USE_FAST_DOUBLE_WRITER) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| java-jackson | jackson-databind 2.23.0 / jackson-core 2.23.0 (defaults) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | parse64 | 5360848 | 2 | 618 | 15 | . | . | . | . | . | . | . |
| java-jackson | jackson-databind 2.23.0 / jackson-core 2.23.0 (defaults) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | parse32 | 5360848 | 2 | 75 | 558 | . | . | . | . | . | . | . |
| java-jackson | jackson-databind 2.23.0 / jackson-core 2.23.0 (defaults) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-jackson | jackson-databind 2.23.0 / jackson-core 2.23.0 (defaults) on Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS | json | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| java-openjdk26 | java.lang.Double/Float (Arch Linux OpenJDK Runtime Environment 26.0.2) | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| java-openjdk26 | java.lang.Double/Float (Arch Linux OpenJDK Runtime Environment 26.0.2) | general | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| java-openjdk26 | java.lang.Double/Float (Arch Linux OpenJDK Runtime Environment 26.0.2) | general | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-openjdk26 | java.lang.Double/Float (Arch Linux OpenJDK Runtime Environment 26.0.2) | general | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| java-openjdk8 | java.lang.Double/Float (Arch Linux OpenJDK Runtime Environment 1.8.0_502-b07) | general | parse64 | 5360848 | 4 | . | . | . | . | . | . | . | . | . |
| java-openjdk8 | java.lang.Double/Float (Arch Linux OpenJDK Runtime Environment 1.8.0_502-b07) | general | parse32 | 5360848 | 4 | . | . | . | . | . | . | . | . | . |
| java-openjdk8 | java.lang.Double/Float (Arch Linux OpenJDK Runtime Environment 1.8.0_502-b07) | general | print64 | 32429 | . | . | . | . | . | 457 | . | . | . | . |
| java-openjdk8 | java.lang.Double/Float (Arch Linux OpenJDK Runtime Environment 1.8.0_502-b07) | general | print32 | 29389 | . | . | . | . | . | 2731 | 8 | . | . | . |
| java-temurin21 | java.lang.Double/Float (Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS) | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| java-temurin21 | java.lang.Double/Float (Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS) | general | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| java-temurin21 | java.lang.Double/Float (Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS) | general | print64 | 32429 | . | . | . | . | . | 9 | . | . | . | . |
| java-temurin21 | java.lang.Double/Float (Eclipse Adoptium OpenJDK Runtime Environment 21.0.13.1+2-LTS) | general | print32 | 29389 | . | . | . | . | . | 10 | . | . | . | . |
| json-c | json-c 0.19 (aa716cd8d663c976b99b0f30f102ee1d8ef63146) | json | parse64 | 5360848 | 61697 | . | . | 20 | . | . | . | . | . | . |
| json-c | json-c 0.19 (aa716cd8d663c976b99b0f30f102ee1d8ef63146) | json | print64 | 32429 | . | . | . | . | . | 14939 | . | . | . | . |
| libstdcxx-charconv | libstdc++ 16 (16.2.1 20260810, __GLIBCXX__=20260810) std::from_chars/std::to_chars | general | parse64 | 5360848 | . | . | 53623 | . | . | . | . | . | . | . |
| libstdcxx-charconv | libstdc++ 16 (16.2.1 20260810, __GLIBCXX__=20260810) std::from_chars/std::to_chars | general | parse32 | 5360848 | . | . | 4027141 | . | . | . | . | . | . | . |
| libstdcxx-charconv | libstdc++ 16 (16.2.1 20260810, __GLIBCXX__=20260810) std::from_chars/std::to_chars | general | print64 | 32429 | . | . | . | . | . | 212 | . | . | . | . |
| libstdcxx-charconv | libstdc++ 16 (16.2.1 20260810, __GLIBCXX__=20260810) std::from_chars/std::to_chars | general | print32 | 29389 | . | . | . | . | . | 1481 | . | . | . | . |
| lua-5.4 | lua-5.4 (Lua 5.4 tonumber) | general | parse64 | 5360848 | 2 | . | . | . | . | . | . | . | . | . |
| lua-5.5 | lua-5.5 (Lua 5.5 tonumber) | general | parse64 | 5360848 | 2 | . | . | . | . | . | . | . | . | . |
| luajit | luajit (LuaJIT 2.1.1785192264 tonumber) | general | parse64 | 5360848 | . | 10 | 108 | . | . | . | . | . | . | . |
| nlohmann-json | nlohmann/json 3.12.0 (55f93686c01528224f448c19128836e7df245f72) | json | parse64 | 5360848 | 2 | . | 30824 | . | . | . | . | . | . | . |
| nlohmann-json | nlohmann/json 3.12.0 (55f93686c01528224f448c19128836e7df245f72) | json | print64 | 32429 | . | . | . | . | . | 20 | 16 | . | . | . |
| node-Number | Node.js v22.23.4 (V8 12.4.254.21-node.57) Number(s) / String(x) | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| node-Number | Node.js v22.23.4 (V8 12.4.254.21-node.57) Number(s) / String(x) | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| node-json | Node.js v22.23.4 (V8 12.4.254.21-node.57) JSON.parse / JSON.stringify | json | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| node-json | Node.js v22.23.4 (V8 12.4.254.21-node.57) JSON.parse / JSON.stringify | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| node-parseFloat | Node.js v22.23.4 (V8 12.4.254.21-node.57) parseFloat(s) | general | parse64 | 5360848 | 11 | . | . | . | . | . | . | . | . | . |
| numpy | numpy 2.5.5 np.float64/np.float32(str), str() (CPython 3.14.6) | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| numpy | numpy 2.5.5 np.float64/np.float32(str), str() (CPython 3.14.6) | general | parse32 | 5360848 | 4964 | . | . | . | . | . | . | . | . | . |
| numpy | numpy 2.5.5 np.float64/np.float32(str), str() (CPython 3.14.6) | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| numpy | numpy 2.5.5 np.float64/np.float32(str), str() (CPython 3.14.6) | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| orjson | orjson 3.13.0 (CPython 3.14.6) | json | parse64 | 5360848 | 8 | . | 30824 | . | . | . | . | . | . | . |
| orjson | orjson 3.13.0 (CPython 3.14.6) | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| perl-num | perl-num (perl 5.42.2, d_strtod=define) | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| php-float | php-float (PHP 8.5.8) | general | parse64 | 5360848 | 2 | . | . | . | . | . | . | . | . | . |
| php-float | php-float (PHP 8.5.8) | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| php-json | php-json (PHP 8.5.8 ext/json 8.5.8) | json | parse64 | 5360848 | 4 | . | . | . | . | . | . | . | . | . |
| php-json | php-json (PHP 8.5.8 ext/json 8.5.8) | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| py-float | CPython 3.14.6 float()/repr() | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| py-float | CPython 3.14.6 float()/repr() | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| py-json | CPython 3.14.6 json (stdlib) | json | parse64 | 5360848 | 2 | . | 5 | 3 | . | . | . | . | . | . |
| py-json | CPython 3.14.6 json (stdlib) | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| python-rapidjson | python-rapidjson 1.26 (RapidJSON 1.1.0, CPython 3.14.6) | json | parse64 | 5360848 | 2 | 563 | 30255 | 3 | . | . | . | . | . | . |
| python-rapidjson | python-rapidjson 1.26 (RapidJSON 1.1.0, CPython 3.14.6) | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| python-selftest | CPython 3.14.6 float()/repr() | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| python-selftest | CPython 3.14.6 float()/repr() | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rapidjson-fullprec | RapidJSON 1.1.0+master@297637bc0a0f00dc504dbc1a47ebdaa577f8ae19 kParseFullPrecisionFlag | json | parse64 | 5360848 | 316 | 563 | 30824 | . | . | . | . | . | . | . |
| rapidjson-fullprec | RapidJSON 1.1.0+master@297637bc0a0f00dc504dbc1a47ebdaa577f8ae19 kParseFullPrecisionFlag | json | print64 | 32429 | . | . | . | . | . | 20 | 16 | . | . | . |
| rapidjson | RapidJSON 1.1.0+master@297637bc0a0f00dc504dbc1a47ebdaa577f8ae19 kParseDefaultFlags | json | parse64 | 5360848 | 2269306 | 1445 | 30810 | . | . | . | . | . | . | . |
| rapidjson | RapidJSON 1.1.0+master@297637bc0a0f00dc504dbc1a47ebdaa577f8ae19 kParseDefaultFlags | json | print64 | 32429 | . | . | . | . | . | 20 | 16 | . | . | . |
| ruby-float | ruby-float (ruby 3.4.10p104) | general | parse64 | 5360848 | 2886 | . | . | . | . | . | . | . | . | . |
| ruby-float | ruby-float (ruby 3.4.10p104) | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| ruby-json | ruby-json (ruby 3.4.10p104 json 2.9.1) | json | parse64 | 5360848 | 2888 | . | . | . | . | . | . | . | . | . |
| ruby-json | ruby-json (ruby 3.4.10p104 json 2.9.1) | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-lexical-core | rust-lexical-core [lexical-core 1.0.6 (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| rust-lexical-core | rust-lexical-core [lexical-core 1.0.6 (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | general | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| rust-lexical-core | rust-lexical-core [lexical-core 1.0.6 (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-lexical-core | rust-lexical-core [lexical-core 1.0.6 (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | general | print32 | 29389 | . | . | . | . | . | 30 | 61 | . | . | . |
| rust-ryu | rust-ryu [ryu crate 1.0.23 Buffer::format (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-ryu | rust-ryu [ryu crate 1.0.23 Buffer::format (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| rust-serde_json-float_roundtrip | rust-serde_json-float_roundtrip [serde_json 1.0.157 +float_roundtrip (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | parse64 | 5360848 | . | . | 30824 | . | . | . | . | . | . | . |
| rust-serde_json-float_roundtrip | rust-serde_json-float_roundtrip [serde_json 1.0.157 +float_roundtrip (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | parse32 | 5360848 | . | . | 2052394 | . | . | . | . | . | . | . |
| rust-serde_json-float_roundtrip | rust-serde_json-float_roundtrip [serde_json 1.0.157 +float_roundtrip (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-serde_json-float_roundtrip | rust-serde_json-float_roundtrip [serde_json 1.0.157 +float_roundtrip (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| rust-serde_json | rust-serde_json [serde_json 1.0.157 default features (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | parse64 | 5360848 | 2155223 | 22 | 30823 | . | . | . | . | . | . | . |
| rust-serde_json | rust-serde_json [serde_json 1.0.157 default features (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | parse32 | 5360848 | 5184 | . | 30845 | . | . | . | . | . | . | . |
| rust-serde_json | rust-serde_json [serde_json 1.0.157 default features (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-serde_json | rust-serde_json [serde_json 1.0.157 default features (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| rust-simd-json | rust-simd-json [simd-json 0.19.0 default features (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | parse64 | 5360848 | 2 | 61699 | 30824 | . | . | . | . | . | . | . |
| rust-simd-json | rust-simd-json [simd-json 0.19.0 default features (rustc 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1))] | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| rust-std | rust-std [Rust std 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1)] | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| rust-std | rust-std [Rust std 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1)] | general | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| rust-std | rust-std [Rust std 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1)] | general | print64 | 32429 | . | . | . | . | . | . | 7 | . | . | . |
| rust-std | rust-std [Rust std 1.97.1 (8bab26f4f 2026-07-14) (Arch Linux rust 1:1.97.1-1.1)] | general | print32 | 29389 | . | . | . | . | . | . | 62 | . | . | . |
| ryu-parse | ryu master 4c0618b0e44f7ef027ebae05d2cc7812048f7c8f s2d_n/s2f_n (experimental parser) | general | parse64 | 5360848 | . | 1549223 | 35093 | . | . | . | . | . | . | . |
| ryu-parse | ryu master 4c0618b0e44f7ef027ebae05d2cc7812048f7c8f s2d_n/s2f_n (experimental parser) | general | parse32 | 5360848 | . | 1119286 | 3679869 | . | . | . | . | . | . | . |
| ryu | ryu master 4c0618b0e44f7ef027ebae05d2cc7812048f7c8f d2s/f2s | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| ryu | ryu master 4c0618b0e44f7ef027ebae05d2cc7812048f7c8f d2s/f2s | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| sajson | sajson master@68fe32ed6bcb5ac026671d6eadac9024a21c8b05 | json | parse64 | 5360848 | 2661907 | . | . | . | . | . | . | . | . | . |
| simdjson | simdjson 5.4.1 (e1aec421bdbb6c0c177ba2c7c8ebb353faa11f5b) DOM, kernel icelake | json | parse64 | 5360848 | 2 | 61699 | 30824 | . | . | . | . | . | . | . |
| simdjson | simdjson 5.4.1 (e1aec421bdbb6c0c177ba2c7c8ebb353faa11f5b) DOM, kernel icelake | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| simplejson | simplejson 4.3.0 (CPython 3.14.6, c speedups=True) | json | parse64 | 5360848 | 2 | . | 5 | . | . | . | . | . | . | . |
| simplejson | simplejson 4.3.0 (CPython 3.14.6, c speedups=True) | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| sqlite-cast | sqlite-cast (SQLite 3.53.4 via CPython 3.14.6 sqlite3) | general | parse64 | 5360848 | 1023074 | . | . | . | . | . | . | . | . | . |
| sqlite-cast | sqlite-cast (SQLite 3.53.4 via CPython 3.14.6 sqlite3) | general | print64 | 32429 | . | . | . | . | . | 14430 | 454 | . | . | . |
| ujson | ujson 6.1.0 (CPython 3.14.6) | json | parse64 | 5360848 | 2 | . | 5 | 15 | . | . | . | . | . | . |
| ujson | ujson 6.1.0 (CPython 3.14.6) | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| yyjson | yyjson 0.13.0 (6447536015f3d600f3d65323b10976103b337ca7) | json | parse64 | 5360848 | 8 | . | 30824 | . | . | . | . | . | . | . |
| yyjson | yyjson 0.13.0 (6447536015f3d600f3d65323b10976103b337ca7) | json | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| zig-std-sci | zig-std-sci (Zig 0.15.1 std.fmt {e}) | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| zig-std-sci | zig-std-sci (Zig 0.15.1 std.fmt {e}) | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |
| zig-std | zig-std (Zig 0.15.1 std.fmt.parseFloat / {}) | general | parse64 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| zig-std | zig-std (Zig 0.15.1 std.fmt.parseFloat / {}) | general | parse32 | 5360848 | . | . | . | . | . | . | . | . | . | . |
| zig-std | zig-std (Zig 0.15.1 std.fmt.parseFloat / {}) | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| zig-std | zig-std (Zig 0.15.1 std.fmt.parseFloat / {}) | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |

\* reject-range: rejection of valid input whose correct result is +-inf or underflows to 0 (implementation-defined; informational).

## Notes

- cjson print64: zero_sign_dropped = 1
- dotnet parse64: syntax_accepted_without_reference_value = 3
- dotnet parse32: syntax_accepted_without_reference_value = 3
- double-conversion print64: zero_sign_dropped = 1
- double-conversion print32: zero_sign_dropped = 1
- fast_float parse64: syntax_accepted_without_reference_value = 1
- fast_float parse32: syntax_accepted_without_reference_value = 1
- glibc-strtod parse64: syntax_accepted_without_reference_value = 1
- glibc-strtod parse32: syntax_accepted_without_reference_value = 1
- go-encoding-json print32: not_closest_tie_rounding_only = 1
- go-jsoniter print32: not_closest_tie_rounding_only = 1
- go-strconv print32: not_closest_tie_rounding_only = 1
- java-gson print64: not_shortest_explained_by_min_2_digits_rule = 9
- java-gson print32: not_shortest_explained_by_min_2_digits_rule = 10
- java-jackson-fast print64: not_shortest_explained_by_min_2_digits_rule = 9
- java-jackson-fast print32: not_shortest_explained_by_min_2_digits_rule = 10
- java-jackson print64: not_shortest_explained_by_min_2_digits_rule = 9
- java-jackson print32: not_shortest_explained_by_min_2_digits_rule = 10
- java-openjdk26 parse64: syntax_accepted_without_reference_value = 2
- java-openjdk26 parse32: syntax_accepted_without_reference_value = 2
- java-openjdk26 print64: not_shortest_explained_by_min_2_digits_rule = 9
- java-openjdk26 print32: not_shortest_explained_by_min_2_digits_rule = 10
- java-openjdk8 parse64: syntax_accepted_without_reference_value = 2
- java-openjdk8 parse32: syntax_accepted_without_reference_value = 2
- java-openjdk8 print64: not_shortest_explained_by_min_2_digits_rule = 7
- java-openjdk8 print32: not_shortest_explained_by_min_2_digits_rule = 9
- java-temurin21 parse64: syntax_accepted_without_reference_value = 2
- java-temurin21 parse32: syntax_accepted_without_reference_value = 2
- java-temurin21 print64: not_shortest_explained_by_min_2_digits_rule = 9
- java-temurin21 print32: not_shortest_explained_by_min_2_digits_rule = 10
- libstdcxx-charconv parse64: syntax_accepted_without_reference_value = 1
- libstdcxx-charconv parse32: syntax_accepted_without_reference_value = 1
- luajit parse64: syntax_accepted_without_reference_value = 1
- nlohmann-json print64: not_closest_tie_rounding_only = 6
- node-Number parse64: syntax_accepted_without_reference_value = 4
- node-Number print64: zero_sign_dropped = 1
- node-json print64: zero_sign_dropped = 1
- node-parseFloat parse64: syntax_accepted_without_reference_value = 22
- numpy parse64: syntax_accepted_without_reference_value = 4
- numpy parse32: syntax_accepted_without_reference_value = 4
- perl-num parse64: syntax_accepted_without_reference_value = 1
- py-float parse64: syntax_accepted_without_reference_value = 4
- python-selftest parse64: syntax_accepted_without_reference_value = 4
- rapidjson-fullprec print64: not_closest_tie_rounding_only = 6
- rapidjson print64: not_closest_tie_rounding_only = 6
- rust-lexical-core print32: not_closest_tie_rounding_only = 61
- rust-std print64: not_closest_tie_rounding_only = 7
- rust-std print32: not_closest_tie_rounding_only = 62
- ryu-parse parse64: syntax_accepted_without_reference_value = 7
- ryu-parse parse32: syntax_accepted_without_reference_value = 7
- sqlite-cast parse64: syntax_accepted_without_reference_value = 1
- sqlite-cast print64: not_closest_tie_rounding_only = 6
- sqlite-cast print64: zero_sign_dropped = 1

## Non-finite printing (informational)

- cjson print64: 0x7ff0000000000000=null
- cjson print64: 0xfff0000000000000=null
- cjson print64: 0x7ff8000000000000=null
- dotnet-newtonsoft-json print64: 0x7ff0000000000000="Infinity"
- dotnet-newtonsoft-json print64: 0xfff0000000000000="-Infinity"
- dotnet-newtonsoft-json print64: 0x7ff8000000000000="NaN"
- dotnet-newtonsoft-json print32: 0x7f800000="Infinity"
- dotnet-newtonsoft-json print32: 0xff800000="-Infinity"
- dotnet-newtonsoft-json print32: 0x7fc00000="NaN"
- dotnet-system-text-json print64: 0x7ff0000000000000=err:ArgumentExceptio...<204 chars>...ling.Allow
- dotnet-system-text-json print64: 0xfff0000000000000=err:ArgumentExceptio...<204 chars>...ling.Allow
- dotnet-system-text-json print64: 0x7ff8000000000000=err:ArgumentExceptio...<204 chars>...ling.Allow
- dotnet-system-text-json print32: 0x7f800000=err:ArgumentExceptio...<204 chars>...ling.Allow
- dotnet-system-text-json print32: 0xff800000=err:ArgumentExceptio...<204 chars>...ling.Allow
- dotnet-system-text-json print32: 0x7fc00000=err:ArgumentExceptio...<204 chars>...ling.Allow
- dotnet print64: 0x7ff0000000000000=Infinity
- dotnet print64: 0xfff0000000000000=-Infinity
- dotnet print64: 0x7ff8000000000000=NaN
- dotnet print32: 0x7f800000=Infinity
- dotnet print32: 0xff800000=-Infinity
- dotnet print32: 0x7fc00000=NaN
- double-conversion print64: 0x7ff0000000000000=Infinity
- double-conversion print64: 0xfff0000000000000=-Infinity
- double-conversion print64: 0x7ff8000000000000=NaN
- double-conversion print32: 0x7f800000=Infinity
- double-conversion print32: 0xff800000=-Infinity
- double-conversion print32: 0x7fc00000=NaN
- dragonbox print64: 0x7ff0000000000000=Infinity
- dragonbox print64: 0xfff0000000000000=-Infinity
- dragonbox print64: 0x7ff8000000000000=NaN
- dragonbox print32: 0x7f800000=Infinity
- dragonbox print32: 0xff800000=-Infinity
- dragonbox print32: 0x7fc00000=NaN
- fmt print64: 0x7ff0000000000000=inf
- fmt print64: 0xfff0000000000000=-inf
- fmt print64: 0x7ff8000000000000=nan
- fmt print32: 0x7f800000=inf
- fmt print32: 0xff800000=-inf
- fmt print32: 0x7fc00000=nan
- go-encoding-json print64: 0x7ff0000000000000=err:json: unsupported value: +Inf
- go-encoding-json print64: 0xfff0000000000000=err:json: unsupported value: -Inf
- go-encoding-json print64: 0x7ff8000000000000=err:json: unsupported value: NaN
- go-encoding-json print32: 0x7f800000=err:json: unsupported value: +Inf
- go-encoding-json print32: 0xff800000=err:json: unsupported value: -Inf
- go-encoding-json print32: 0x7fc00000=err:json: unsupported value: NaN
- go-goccy-json print64: 0x7ff0000000000000=err:json: unsupported value: +Inf
- go-goccy-json print64: 0xfff0000000000000=err:json: unsupported value: -Inf
- go-goccy-json print64: 0x7ff8000000000000=err:json: unsupported value: NaN
- go-goccy-json print32: 0x7f800000=err:json: unsupported value: +Inf
- go-goccy-json print32: 0xff800000=err:json: unsupported value: -Inf
- go-goccy-json print32: 0x7fc00000=err:json: unsupported value: NaN
- go-jsoniter print64: 0x7ff0000000000000=err:[]float64: unsupported value: +Inf
- go-jsoniter print64: 0xfff0000000000000=err:[]float64: unsupported value: -Inf
- go-jsoniter print64: 0x7ff8000000000000=err:[]float64: unsupported value: NaN
- go-jsoniter print32: 0x7f800000=err:[]float32: unsupported value: +Inf
- go-jsoniter print32: 0xff800000=err:[]float32: unsupported value: -Inf
- go-jsoniter print32: 0x7fc00000=err:[]float32: unsupported value: NaN
- go-strconv print64: 0x7ff0000000000000=+Inf
- go-strconv print64: 0xfff0000000000000=-Inf
- go-strconv print64: 0x7ff8000000000000=NaN
- go-strconv print32: 0x7f800000=+Inf
- go-strconv print32: 0xff800000=-Inf
- go-strconv print32: 0x7fc00000=NaN
- jansson print64: 0x7ff0000000000000=err:json_real refused value
- jansson print64: 0xfff0000000000000=err:json_real refused value
- jansson print64: 0x7ff8000000000000=err:json_real refused value
- java-gson print64: 0x7ff0000000000000=err:IllegalArgumentE...<182 chars>...() method.
- java-gson print64: 0xfff0000000000000=err:IllegalArgumentE...<183 chars>...() method.
- java-gson print64: 0x7ff8000000000000=err:IllegalArgumentE...<177 chars>...() method.
- java-gson print32: 0x7f800000=err:IllegalArgumentE...<182 chars>...() method.
- java-gson print32: 0xff800000=err:IllegalArgumentE...<183 chars>...() method.
- java-gson print32: 0x7fc00000=err:IllegalArgumentE...<177 chars>...() method.
- java-jackson-fast print64: 0x7ff0000000000000="Infinity"
- java-jackson-fast print64: 0xfff0000000000000="-Infinity"
- java-jackson-fast print64: 0x7ff8000000000000="NaN"
- java-jackson-fast print32: 0x7f800000="Infinity"
- java-jackson-fast print32: 0xff800000="-Infinity"
- java-jackson-fast print32: 0x7fc00000="NaN"
- java-jackson print64: 0x7ff0000000000000="Infinity"
- java-jackson print64: 0xfff0000000000000="-Infinity"
- java-jackson print64: 0x7ff8000000000000="NaN"
- java-jackson print32: 0x7f800000="Infinity"
- java-jackson print32: 0xff800000="-Infinity"
- java-jackson print32: 0x7fc00000="NaN"
- java-openjdk26 print64: 0x7ff0000000000000=Infinity
- java-openjdk26 print64: 0xfff0000000000000=-Infinity
- java-openjdk26 print64: 0x7ff8000000000000=NaN
- java-openjdk26 print32: 0x7f800000=Infinity
- java-openjdk26 print32: 0xff800000=-Infinity
- java-openjdk26 print32: 0x7fc00000=NaN
- java-openjdk8 print64: 0x7ff0000000000000=Infinity
- java-openjdk8 print64: 0xfff0000000000000=-Infinity
- java-openjdk8 print64: 0x7ff8000000000000=NaN
- java-openjdk8 print32: 0x7f800000=Infinity
- java-openjdk8 print32: 0xff800000=-Infinity
- java-openjdk8 print32: 0x7fc00000=NaN
- java-temurin21 print64: 0x7ff0000000000000=Infinity
- java-temurin21 print64: 0xfff0000000000000=-Infinity
- java-temurin21 print64: 0x7ff8000000000000=NaN
- java-temurin21 print32: 0x7f800000=Infinity
- java-temurin21 print32: 0xff800000=-Infinity
- java-temurin21 print32: 0x7fc00000=NaN
- json-c print64: 0x7ff0000000000000=Infinity
- json-c print64: 0xfff0000000000000=-Infinity
- json-c print64: 0x7ff8000000000000=NaN
- libstdcxx-charconv print64: 0x7ff0000000000000=inf
- libstdcxx-charconv print64: 0xfff0000000000000=-inf
- libstdcxx-charconv print64: 0x7ff8000000000000=nan
- libstdcxx-charconv print32: 0x7f800000=inf
- libstdcxx-charconv print32: 0xff800000=-inf
- libstdcxx-charconv print32: 0x7fc00000=nan
- nlohmann-json print64: 0x7ff0000000000000=null
- nlohmann-json print64: 0xfff0000000000000=null
- nlohmann-json print64: 0x7ff8000000000000=null
- node-Number print64: 0x7ff0000000000000=Infinity
- node-Number print64: 0xfff0000000000000=-Infinity
- node-Number print64: 0x7ff8000000000000=NaN
- node-json print64: 0x7ff0000000000000=null
- node-json print64: 0xfff0000000000000=null
- node-json print64: 0x7ff8000000000000=null
- numpy print64: 0x7ff0000000000000=inf
- numpy print64: 0xfff0000000000000=-inf
- numpy print64: 0x7ff8000000000000=nan
- numpy print32: 0x7f800000=inf
- numpy print32: 0xff800000=-inf
- numpy print32: 0x7fc00000=nan
- orjson print64: 0x7ff0000000000000=null
- orjson print64: 0xfff0000000000000=null
- orjson print64: 0x7ff8000000000000=null
- php-float print64: 0x7ff0000000000000=INF
- php-float print64: 0xfff0000000000000=-INF
- php-float print64: 0x7ff8000000000000=NAN
- php-json print64: 0x7ff0000000000000=err:JsonException: I...<53 chars>...ON encoded
- php-json print64: 0xfff0000000000000=err:JsonException: I...<53 chars>...ON encoded
- php-json print64: 0x7ff8000000000000=err:JsonException: I...<53 chars>...ON encoded
- py-float print64: 0x7ff0000000000000=inf
- py-float print64: 0xfff0000000000000=-inf
- py-float print64: 0x7ff8000000000000=nan
- py-json print64: 0x7ff0000000000000=Infinity
- py-json print64: 0xfff0000000000000=-Infinity
- py-json print64: 0x7ff8000000000000=NaN
- python-rapidjson print64: 0x7ff0000000000000=Infinity
- python-rapidjson print64: 0xfff0000000000000=-Infinity
- python-rapidjson print64: 0x7ff8000000000000=NaN
- python-selftest print64: 0x7ff0000000000000=inf
- python-selftest print64: 0xfff0000000000000=-inf
- python-selftest print64: 0x7ff8000000000000=nan
- rapidjson-fullprec print64: 0x7ff0000000000000=err:Writer refused value
- rapidjson-fullprec print64: 0xfff0000000000000=err:Writer refused value
- rapidjson-fullprec print64: 0x7ff8000000000000=err:Writer refused value
- rapidjson print64: 0x7ff0000000000000=err:Writer refused value
- rapidjson print64: 0xfff0000000000000=err:Writer refused value
- rapidjson print64: 0x7ff8000000000000=err:Writer refused value
- ruby-float print64: 0x7ff0000000000000=Infinity
- ruby-float print64: 0xfff0000000000000=-Infinity
- ruby-float print64: 0x7ff8000000000000=NaN
- ruby-json print64: 0x7ff0000000000000=err:JSON::GeneratorE...<54 chars>...ed in JSON
- ruby-json print64: 0xfff0000000000000=err:JSON::GeneratorE...<55 chars>...ed in JSON
- ruby-json print64: 0x7ff8000000000000=err:JSON::GeneratorE...<49 chars>...ed in JSON
- rust-lexical-core print64: 0x7ff0000000000000=inf
- rust-lexical-core print64: 0xfff0000000000000=-inf
- rust-lexical-core print64: 0x7ff8000000000000=NaN
- rust-lexical-core print32: 0x7f800000=inf
- rust-lexical-core print32: 0xff800000=-inf
- rust-lexical-core print32: 0x7fc00000=NaN
- rust-ryu print64: 0x7ff0000000000000=inf
- rust-ryu print64: 0xfff0000000000000=-inf
- rust-ryu print64: 0x7ff8000000000000=NaN
- rust-ryu print32: 0x7f800000=inf
- rust-ryu print32: 0xff800000=-inf
- rust-ryu print32: 0x7fc00000=NaN
- rust-serde_json-float_roundtrip print64: 0x7ff0000000000000=null
- rust-serde_json-float_roundtrip print64: 0xfff0000000000000=null
- rust-serde_json-float_roundtrip print64: 0x7ff8000000000000=null
- rust-serde_json-float_roundtrip print32: 0x7f800000=null
- rust-serde_json-float_roundtrip print32: 0xff800000=null
- rust-serde_json-float_roundtrip print32: 0x7fc00000=null
- rust-serde_json print64: 0x7ff0000000000000=null
- rust-serde_json print64: 0xfff0000000000000=null
- rust-serde_json print64: 0x7ff8000000000000=null
- rust-serde_json print32: 0x7f800000=null
- rust-serde_json print32: 0xff800000=null
- rust-serde_json print32: 0x7fc00000=null
- rust-simd-json print64: 0x7ff0000000000000=null
- rust-simd-json print64: 0xfff0000000000000=null
- rust-simd-json print64: 0x7ff8000000000000=null
- rust-std print64: 0x7ff0000000000000=inf
- rust-std print64: 0xfff0000000000000=-inf
- rust-std print64: 0x7ff8000000000000=NaN
- rust-std print32: 0x7f800000=inf
- rust-std print32: 0xff800000=-inf
- rust-std print32: 0x7fc00000=NaN
- ryu print64: 0x7ff0000000000000=Infinity
- ryu print64: 0xfff0000000000000=-Infinity
- ryu print64: 0x7ff8000000000000=NaN
- ryu print32: 0x7f800000=Infinity
- ryu print32: 0xff800000=-Infinity
- ryu print32: 0x7fc00000=NaN
- simdjson print64: 0x7ff0000000000000=null
- simdjson print64: 0xfff0000000000000=null
- simdjson print64: 0x7ff8000000000000=null
- simplejson print64: 0x7ff0000000000000=err:ValueError: Out ...<69 chars>...liant: inf
- simplejson print64: 0xfff0000000000000=err:ValueError: Out ...<70 chars>...iant: -inf
- simplejson print64: 0x7ff8000000000000=err:ValueError: Out ...<69 chars>...liant: nan
- sqlite-cast print64: 0x7ff0000000000000=Inf
- sqlite-cast print64: 0xfff0000000000000=-Inf
- sqlite-cast print64: 0x7ff8000000000000=err:NULL
- ujson print64: 0x7ff0000000000000=Infinity
- ujson print64: 0xfff0000000000000=-Infinity
- ujson print64: 0x7ff8000000000000=NaN
- yyjson print64: 0x7ff0000000000000=err:nan or inf number is not allowed
- yyjson print64: 0xfff0000000000000=err:nan or inf number is not allowed
- yyjson print64: 0x7ff8000000000000=err:nan or inf number is not allowed
- zig-std-sci print64: 0x7ff0000000000000=inf
- zig-std-sci print64: 0xfff0000000000000=-inf
- zig-std-sci print64: 0x7ff8000000000000=nan
- zig-std-sci print32: 0x7f800000=inf
- zig-std-sci print32: 0xff800000=-inf
- zig-std-sci print32: 0x7fc00000=nan
- zig-std print64: 0x7ff0000000000000=inf
- zig-std print64: 0xfff0000000000000=-inf
- zig-std print64: 0x7ff8000000000000=nan
- zig-std print32: 0x7f800000=inf
- zig-std print32: 0xff800000=-inf
- zig-std print32: 0x7fc00000=nan

## Syntax cases (implementation-defined unless the impl uses the json grammar)

A = accepted with the expected value, A! = accepted with a different value, A? = accepted (no reference value), R = rejected.

| input | json-valid | cjson parse64 | dotnet-newtonsoft-json parse64 | dotnet-newtonsoft-json parse32 | dotnet-system-text-json parse64 | dotnet-system-text-json parse32 | dotnet parse64 | dotnet parse32 | double-conversion parse64 | double-conversion parse32 | fast_float parse64 | fast_float parse32 | gawk parse64 | glibc-strtod parse64 | glibc-strtod parse32 | go-encoding-json parse64 | go-encoding-json parse32 | go-goccy-json parse64 | go-goccy-json parse32 | go-jsoniter parse64 | go-jsoniter parse32 | go-strconv parse64 | go-strconv parse32 | jansson parse64 | java-gson parse64 | java-gson parse32 | java-jackson-fast parse64 | java-jackson-fast parse32 | java-jackson parse64 | java-jackson parse32 | java-openjdk26 parse64 | java-openjdk26 parse32 | java-openjdk8 parse64 | java-openjdk8 parse32 | java-temurin21 parse64 | java-temurin21 parse32 | json-c parse64 | libstdcxx-charconv parse64 | libstdcxx-charconv parse32 | lua-5.4 parse64 | lua-5.5 parse64 | luajit parse64 | nlohmann-json parse64 | node-Number parse64 | node-json parse64 | node-parseFloat parse64 | numpy parse64 | numpy parse32 | orjson parse64 | perl-num parse64 | php-float parse64 | php-json parse64 | py-float parse64 | py-json parse64 | python-rapidjson parse64 | python-selftest parse64 | rapidjson-fullprec parse64 | rapidjson parse64 | ruby-float parse64 | ruby-json parse64 | rust-lexical-core parse64 | rust-lexical-core parse32 | rust-serde_json-float_roundtrip parse64 | rust-serde_json-float_roundtrip parse32 | rust-serde_json parse64 | rust-serde_json parse32 | rust-simd-json parse64 | rust-std parse64 | rust-std parse32 | ryu-parse parse64 | ryu-parse parse32 | sajson parse64 | simdjson parse64 | simplejson parse64 | sqlite-cast parse64 | ujson parse64 | yyjson parse64 | zig-std parse64 | zig-std parse32 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `+1` | no | R | R | R | R | R | A | A | A | A | R | R | A | A | A | R | R | R | R | A | A | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | A | R | R | A | A |
| `+0.5e1` | no | R | R | R | R | R | A | A | A | A | R | R | A | A | A | R | R | R | R | A | A | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | A | R | R | A | A |
| `-+1` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `.5` | no | R | A | A | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | R | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | R | R | A | A |
| `-.5` | no | A | A | A | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | A | R | A | A |
| `5.` | no | A | A | A | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | A | R | A | A |
| `5.e3` | no | A | A | A | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | A | R | A | A |
| `.e1` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R |
| `.` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R |
| `` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `-` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | A? | R | R | R |
| `+` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `01` | no | A | A | A | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | A | R | A | A |
| `00.5` | no | A | R | R | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | A | R | A | A |
| `-01.5` | no | A | A | A | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | A | R | A | A |
| `0001e2` | no | A | R | R | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | A | R | A | A |
| `1e` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R |
| `1e+` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R |
| `1E-` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R |
| `e5` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R |
| `1.5e+5.5` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1..2` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1.2.3` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1e5e5` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `0x1p-1074` | no | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | A | A | A | R | R | R | A! 0x0000000000000000 | R | R | R | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `0x1.fffffffffffffp1023` | no | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | A | R | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | A | A | A | R | R | R | A! 0x0000000000000000 | R | R | R | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `0x1.8p1` | no | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | A | A | A | R | R | R | A! 0x0000000000000000 | R | R | R | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `0X1P0` | no | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | A | A | A | R | R | R | A! 0x0000000000000000 | R | R | R | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `0x10` | no | R | A | A | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | A | R | A | R | A! 0x0000000000000000 | R | R | R | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `-0x1p-1` | no | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | A | A | A | R | R | R | A! 0x8000000000000000 | R | R | R | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `0x.8p1` | no | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | A | A | A | R | R | R | A! 0x0000000000000000 | R | R | R | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `inf` | no | R | R | R | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | A | R | R | R | R | A | A | R | A | R | R | A | R | R | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | A | A |
| `-inf` | no | R | R | R | R | R | R | R | R | R | A | A | A | A | A | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | A | R | R | R | R | A | A | R | A | R | R | A | R | R | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | A | A |
| `+inf` | no | R | R | R | R | R | R | R | R | R | R | R | A | A | A | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | R | R | R | R | A | A | R | A | R | R | A | R | R | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | A | A |
| `Infinity` | no | R | A | A | R | R | A | A | A | A | A | A | R | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | R | R | A | R | A | R | A | A | A | R | A | R | R | A | A | A | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | A | R | A | A |
| `-Infinity` | no | R | A | A | R | R | A | A | A | A | A | A | R | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | R | R | A | R | A | R | A | A | A | R | A | R | R | A | A | A | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | A | R | A | A |
| `INF` | no | R | R | R | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | A | R | R | R | R | A | A | R | A | R | R | A | R | R | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | A | A |
| `infinity` | no | R | R | R | R | R | A | A | R | R | A | A | R | A | A | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | A | R | R | A | R | R | R | R | A | A | R | A | R | R | A | R | R | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | A | A |
| `∞` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `nan` | no | R | R | R | R | R | A | A | R | R | A | A | R | A | A | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | A | R | R | A | R | R | R | R | A | A | R | A | R | R | A | R | R | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | A | A |
| `NaN` | no | R | A | A | R | R | A | A | A | A | A | A | R | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | R | R | A | R | R | R | R | A | A | R | A | R | R | A | A | A | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | A | R | A | A |
| `-nan` | no | R | R | R | R | R | A | A | R | R | A | A | A | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | A | R | R | R | R | A | A | R | A | R | R | A | R | R | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | A | A |
| `NAN` | no | R | R | R | R | R | A | A | R | R | A | A | R | A | A | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | A | R | R | A | R | R | R | R | A | A | R | A | R | R | A | R | R | A | R | R | R | R | A | A | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | A | A |
| `nan(123)` | no | R | R | R | R | R | R | R | R | R | A? | A? | R | A? | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1_000` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A! 0x3ff0000000000000 | A | A | R | R | R | R | A | R | R | A | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `1_0.5` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A! 0x3ff0000000000000 | A | A | R | R | R | R | A | R | R | A | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `1.0_5` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A! 0x3ff0000000000000 | A | A | R | R | R | R | A | R | R | A | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `1e1_0` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A! 0x4024000000000000 | A | A | R | R | R | R | A | R | R | A | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A |
| `_1` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1_` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1__0` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| ` 1` | yes | A | A | A | A | A | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | R | R | A | A | A | A | A | A | A | A | A | A | A | A | A | A | R | R | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | R | R | A | A | A | A | A | R | R | R | R | A | A | A | A | A | A | R | R |
| `1 ` | yes | A | A | A | A | A | A | A | R | R | R | R | A | R | R | A | A | A | A | A | A | R | R | A | A | A | A | A | A | A | A | A | A | A | A | A | A | R | R | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | R | R | A | A | A | A | A | R | R | R | R | A | A | A | A | A | A | R | R |
| `\t1\n` | yes | A | A | A | A | A | A | A | R | R | R | R | A | R | R | A | A | A | A | A | A | R | R | A | A | A | A | A | A | A | A | A | A | A | A | A | A | R | R | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | R | R | A | A | A | A | A | R | R | R | R | A | A | A | A | A | A | R | R |
| ` 1` | no | R | A? | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | A? | A? | A? | R | R | R | R | A? | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1.5f` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1.5d` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1.5F` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1.5D` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A | A | R | R | R | R | A | A | A | A | A | A | R | R | R | R | R | R | R | R | R | A | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1.5L` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1.5m` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1,5` | no | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1,000.5` | no | R | R | R | R | R | A? | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1'000` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `٣` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | A? | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `１` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | A? | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1e５` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | A? | R | R | R | R | A? | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `−1` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1·5` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `0.` | no | A | A | A | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | A | R | A | A |
| `-0.` | no | A | A | A | R | R | A | A | A | A | A | A | A | A | A | R | R | R | R | R | R | A | A | R | A | A | R | R | R | R | A | A | A | A | A | A | A | A | A | A | A | A | R | A | R | A | A | A | R | A | A | R | A | R | R | A | R | R | A | R | A | A | R | R | R | R | R | A | A | A | A | R | R | R | A | A | R | A | A |
| `1E5` | yes | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A |
| `1e05` | yes | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A |
| `1.0e+0005` | yes | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A |
| `-0` | yes | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A! 0x0000000000000000 | A | A | A! 0x0000000000000000 | A! 0x00000000 | A! 0x0000000000000000 | A! 0x00000000 | A | A | A | A | A | A | A! 0x0000000000000000 | A | A | A! 0x0000000000000000 | A! 0x0000000000000000 | A | A! 0x0000000000000000 | A | A | A | A | A | A! 0x0000000000000000 | A | A | A! 0x0000000000000000 | A | A! 0x0000000000000000 | A! 0x0000000000000000 | A | A! 0x0000000000000000 | A! 0x0000000000000000 | A | A! 0x0000000000000000 | A | A | A | A | A | A | A! 0x0000000000000000 | A | A | A | A | A! 0x0000000000000000 | A! 0x0000000000000000 | A! 0x0000000000000000 | A | A! 0x0000000000000000 | A! 0x0000000000000000 | A | A |
| `1e-0` | yes | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A |
| `1E+2` | yes | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A |
| `0e0` | yes | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A |
| `-1.5E-3` | yes | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A | A |
| `\u00001` | no | A? | A? | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | R | R | R | R | A? | A? | A? | A? | A? | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1\u0000` | no | A? | A? | A? | R | R | A? | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | A? | A? | R | R | R | R | A? | A? | A? | A? | A? | A? | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R |
| `0b101` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | A? | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `0o17` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1/2` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `1e+-5` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | A? | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| `- 1` | no | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
