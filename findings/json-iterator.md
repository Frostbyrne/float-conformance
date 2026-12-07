# json-iterator/go v1.1.12 (ConfigDefault): float32 fast path misrounds

**Status: NEW** (no matching issue; #86 is about ConfigFastest writing). The repository's last
commit is 2022-09-15 (`71ac16282d`), so v1.1.12 is also master.

When a float32 number is followed by more input (e.g. it is an array element or object member),
`ReadFloat32` takes a fast path that misrounds inputs just below a float32 halfway point; the same
text at the end of the input goes through `strconv` and is correct.

## Reproducer
`findings/repro/jsoniter/main.go`

    cd findings/repro/jsoniter && GOFLAGS=-mod=mod nice -n 19 go run -p 1 .

    136352542719.99999     jsoniter float32 0x51fdf9f5 err=<nil> | jsoniter []float32 0x51fdf9f6 err=<nil> | encoding/json 0x51fdf9f5 err=<nil>
    1099511595007.99999    jsoniter float32 0x537fffff err=<nil> | jsoniter []float32 0x53800000 err=<nil> | encoding/json 0x537fffff err=<nil>
    35184371040255.99999   jsoniter float32 0x55ffffff err=<nil> | jsoniter []float32 0x56000000 err=<nil> | encoding/json 0x55ffffff err=<nil>

29 such corpus inputs (halfway32 class, 18-21 characters) beyond the shared Go >800-digit bug.
Also accepts `+1` (PARSE_ACCEPT_INVALID, lenient grammar).

## Verification
`verify.py parse32 136352542719.99999` → oracle 0x51fdf9f5, glibc strtof 0x51fdf9f5.
