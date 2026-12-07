# goccy/go-json v0.12.0: float32 decoding rounds twice and rejects values that round to MaxFloat32

**Status: NEW** (no matching issue; searched "float32", "float32 rounding", "float32 overflow",
"MaxFloat32"). Still present on master (`476d0bbccc`, 2026-11-05): `internal/decoder/float.go`
parses with `strconv.ParseFloat(s, 64)`, converts to float32, and checks the range on the float64
value (`overflowsFloat32`).

Two defects, both on `float32` targets (`encoding/json`, which uses `ParseFloat(s, 32)`, is correct):
1. **Double rounding** (decimal → float64 → float32): wrong by 1 ulp near float32 halfway points.
2. **Valid input rejected**: any value above MaxFloat32 as a float64 but that rounds to MaxFloat32
   as a float32 is a type error — including `3.4028235e38`, the shortest representation of
   MaxFloat32 that Go itself prints (`strconv.FormatFloat(math.MaxFloat32, 'g', -1, 32)`).

(Also inherits the KNOWN Go >800-digit bug, see go-strconv.md.)

## Reproducer
`findings/repro/goccy-go-json/main.go`

    cd findings/repro/goccy-go-json && GOFLAGS=-mod=mod nice -n 19 go run -p 1 .

    1.00000005960464477550   goccy: 0x3f800000 err=<nil> | encoding/json: 0x3f800001 err=<nil>
    7.038531e-26             goccy: 0x15ae43fe err=<nil> | encoding/json: 0x15ae43fd err=<nil>
    3.4028235677973366e38    goccy: 0x00000000 err=json: cannot unmarshal number 3.4028235677973366e38 into Go value of type float32 | encoding/json: 0x7f7fffff err=<nil>

Full run: parse32 5,120 PARSE_MISROUND (vs 370 for encoding/json, all of which are the Go
>800-digit bug) and 22 PARSE_REJECT (e.g. `3.4028235e38`).

## Verification
`verify.py parse32` on each input: oracle and glibc strtof give 0x3f800001, 0x15ae43fd, 0x7f7fffff.
