# Reproducers

Each directory uses only the public API of one library, pinned to the version tested.
Build single-core under `nice -n 19`. Expected values were checked with `verify.py`
(exact oracle + CPython float() / glibc strtof).

| dir | library | command (from the project root) |
|---|---|---|
| go-strconv | Go strconv (KNOWN golang/go#82118) | `cd findings/repro/go-strconv && GOFLAGS=-mod=mod nice -n 19 go run -p 1 .` |
| goccy-go-json | goccy/go-json v0.12.0 | `cd findings/repro/goccy-go-json && GOFLAGS=-mod=mod nice -n 19 go run -p 1 .` |
| jsoniter | json-iterator/go v1.1.12 | `cd findings/repro/jsoniter && GOFLAGS=-mod=mod nice -n 19 go run -p 1 .` |
| serde_json | serde_json 1.0.157 | `cd findings/repro/serde_json && CARGO_TARGET_DIR=/tmp/sj nice -n 19 cargo run -q -j1 --release` |
| lexical-core | lexical-core 1.0.6 | `cd findings/repro/lexical-core && CARGO_TARGET_DIR=/tmp/lex nice -n 19 cargo run -q -j1 --release` |
| rapidjson | RapidJSON 297637bc0a | `c++ -O2 -I harness/c-json/vendor/rapidjson/include findings/repro/rapidjson/repro.cpp -o /tmp/rj && /tmp/rj` |
| yyjson | yyjson 0.13.0 | `cc -O2 -I harness/c-json/vendor/yyjson/src findings/repro/yyjson/repro.c harness/c-json/vendor/yyjson/src/yyjson.c -o /tmp/yy && /tmp/yy` |
| sajson | sajson 68fe32ed6b | `c++ -std=c++17 -O2 -I harness/c-json/vendor/sajson/include findings/repro/sajson/repro.cpp -o /tmp/sj && /tmp/sj` |
| system-text-json | .NET 10.0.9 Utf8Parser / System.Text.Json | `cd findings/repro/system-text-json && nice -n 19 dotnet build -c Release -o /tmp/stj -m:1 && dotnet /tmp/stj/repro.dll` |
| newtonsoft-json | Newtonsoft.Json 13.0.4 | `cd findings/repro/newtonsoft-json && nice -n 19 dotnet build -c Release -o /tmp/nj -m:1 && dotnet /tmp/nj/repro.dll` |
| gson | Gson 2.15.0 | `java -cp harness/jvm-dotnet/vendor/gson-2.15.0.jar findings/repro/gson/Repro.java` (JDK 11+) |
| numpy | numpy 2.5.5 | `harness/js-py/venv/bin/python -I findings/repro/numpy/repro.py` |
| ruby | Ruby 3.4.10 | `ruby findings/repro/ruby/repro.rb` |
| php | PHP 8.5.8 | `php -n findings/repro/php/repro.php` |

`verify.py`: `python3 -I findings/repro/verify.py parse64|parse32 STRING` or
`python3 -I findings/repro/verify.py print64|print32 0xBITS TEXT` (arguments starting with `@`
are Python expressions, for long strings).
