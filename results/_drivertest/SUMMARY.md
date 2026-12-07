# float-conformance results

Generated 2026-12-07T05:30:34. Oracle: exact integer arithmetic (oracle/oracle.py). Counts are over all entries; example records (capped) are in results/<impl>.jsonl.

| impl | version | grammar | op | tested | misround | reject | reject-range* | accept-invalid | NOT_ROUNDTRIP | not-shortest | not-closest | error | crash | timeout |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| faulty-json | faulty-json (driver test) | json | parse64 | 71450 | . | . | . | 31 | . | . | . | . | . | . |
| faulty | faulty (driver test) | general | parse64 | 71450 | 1 | 1 | 1 | . | . | . | . | 1 | 1 | 1 |
| faulty | faulty (driver test) | general | print64 | 32429 | . | . | . | . | 127 | 56 | 75 | 103 | . | . |
| oracle-ref | oracle-ref (driver test) | general | parse64 | 71450 | . | . | . | . | . | . | . | . | . | . |
| oracle-ref | oracle-ref (driver test) | general | parse32 | 71450 | . | . | . | . | . | . | . | . | . | . |
| oracle-ref | oracle-ref (driver test) | general | print64 | 32429 | . | . | . | . | . | . | . | . | . | . |
| oracle-ref | oracle-ref (driver test) | general | print32 | 29389 | . | . | . | . | . | . | . | . | . | . |

\* reject-range: rejection of valid input whose correct result is +-inf or underflows to 0 (implementation-defined; informational).

## Notes

- faulty parse64: syntax_accepted_without_reference_value = 4

## Non-finite printing (informational)

- faulty print64: 0x7ff0000000000000=inf
- faulty print64: 0xfff0000000000000=-inf
- faulty print64: 0x7ff8000000000000=nan
- oracle-ref print64: 0x7ff0000000000000=inf
- oracle-ref print64: 0xfff0000000000000=-inf
- oracle-ref print64: 0x7ff8000000000000=nan
- oracle-ref print32: 0x7f800000=inf
- oracle-ref print32: 0xff800000=-inf
- oracle-ref print32: 0x7fc00000=nan

## Syntax cases (implementation-defined unless the impl uses the json grammar)

A = accepted with the expected value, A! = accepted with a different value, A? = accepted (no reference value), R = rejected.

| input | json-valid | faulty-json parse64 | faulty parse64 | oracle-ref parse64 | oracle-ref parse32 |
|---|---|---|---|---|---|
| `+1` | no | A | A | A | A |
| `+0.5e1` | no | A | A | A | A |
| `-+1` | no | R | R | R | R |
| `.5` | no | A | A | A | A |
| `-.5` | no | A | A | A | A |
| `5.` | no | A | A | A | A |
| `5.e3` | no | A | A | A | A |
| `.e1` | no | R | R | R | R |
| `.` | no | R | R | R | R |
| `` | no | R | R | R | R |
| `-` | no | R | R | R | R |
| `+` | no | R | R | R | R |
| `01` | no | A | A | A | A |
| `00.5` | no | A | A | A | A |
| `-01.5` | no | A | A | A | A |
| `0001e2` | no | A | A | A | A |
| `1e` | no | R | R | R | R |
| `1e+` | no | R | R | R | R |
| `1E-` | no | R | R | R | R |
| `e5` | no | R | R | R | R |
| `1.5e+5.5` | no | R | R | R | R |
| `1..2` | no | R | R | R | R |
| `1.2.3` | no | R | R | R | R |
| `1e5e5` | no | R | R | R | R |
| `0x1p-1074` | no | R | R | A | A |
| `0x1.fffffffffffffp1023` | no | R | R | A | A |
| `0x1.8p1` | no | R | R | A | A |
| `0X1P0` | no | R | R | A | A |
| `0x10` | no | R | R | A | A |
| `-0x1p-1` | no | R | R | A | A |
| `0x.8p1` | no | R | R | A | A |
| `inf` | no | A | A | A | A |
| `-inf` | no | A | A | A | A |
| `+inf` | no | A | A | A | A |
| `Infinity` | no | A | A | A | A |
| `-Infinity` | no | A | A | A | A |
| `INF` | no | A | A | A | A |
| `infinity` | no | A | A | A | A |
| `∞` | no | R | R | A | A |
| `nan` | no | A | A | A | A |
| `NaN` | no | A | A | A | A |
| `-nan` | no | A | A | A | A |
| `NAN` | no | A | A | A | A |
| `nan(123)` | no | R | R | R | R |
| `1_000` | no | A | A | R | R |
| `1_0.5` | no | A | A | R | R |
| `1.0_5` | no | A | A | R | R |
| `1e1_0` | no | A | A | R | R |
| `_1` | no | R | R | R | R |
| `1_` | no | R | R | R | R |
| `1__0` | no | R | R | R | R |
| ` 1` | yes | A | A | A | A |
| `1 ` | yes | A | A | A | A |
| `\t1\n` | yes | A | A | A | A |
| ` 1` | no | A? | A? | R | R |
| `1.5f` | no | R | R | R | R |
| `1.5d` | no | R | R | R | R |
| `1.5F` | no | R | R | R | R |
| `1.5D` | no | R | R | R | R |
| `1.5L` | no | R | R | R | R |
| `1.5m` | no | R | R | R | R |
| `1,5` | no | R | R | R | R |
| `1,000.5` | no | R | R | R | R |
| `1'000` | no | R | R | R | R |
| `٣` | no | A? | A? | R | R |
| `１` | no | A? | A? | R | R |
| `1e５` | no | A? | A? | R | R |
| `−1` | no | R | R | R | R |
| `1·5` | no | R | R | R | R |
| `0.` | no | A | A | A | A |
| `-0.` | no | A | A | A | A |
| `1E5` | yes | A | A | A | A |
| `1e05` | yes | A | A | A | A |
| `1.0e+0005` | yes | A | A | A | A |
| `-0` | yes | A | A | A | A |
| `1e-0` | yes | A | A | A | A |
| `1E+2` | yes | A | A | A | A |
| `0e0` | yes | A | A | A | A |
| `-1.5E-3` | yes | A | A | A | A |
| `\u00001` | no | R | R | R | R |
| `1\u0000` | no | R | R | R | R |
| `0b101` | no | R | R | R | R |
| `0o17` | no | R | R | R | R |
| `1/2` | no | R | R | R | R |
| `1e+-5` | no | R | R | R | R |
| `- 1` | no | R | R | R | R |
