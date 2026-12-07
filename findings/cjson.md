# cJSON 1.7.19: printed doubles do not round-trip

**Status: KNOWN** — [DaveGamble/cJSON#838](https://github.com/DaveGamble/cJSON/issues/838) (open):
"Regression on double precision in print_number()" (DBL_MAX printed as 1.79769313486232e+308).
Related: #524, #152.

`print_number` formats with `%1.15g`, reads the result back, and accepts it if it is within a
relative epsilon instead of requiring an exact match; only otherwise does it use `%1.17g`.
Full run: print64 4,798 PRINT_NOT_ROUNDTRIP and 10,168 PRINT_NOT_SHORTEST out of 32,429.

Examples (verified with `verify.py print64`):

| bits | cJSON prints | parses back to |
|---|---|---|
| 0x7fefffffffffffff (DBL_MAX) | 1.79769313486232e+308 | +inf |
| 0x4340000000000000 | 9.00719925474099e+15 | 0x433ffffffffffffe |
| 0x1027c4d1c386bbc4 | 7.65492713388169e-231 | 0x1027c4d1c386bbc3 |

Reproducer (public API): `cJSON_PrintUnformatted(cJSON_CreateNumber(1.7976931348623157e308))`
→ `1.79769313486232e+308`.

Informational: accepts `1.`, `01`, trailing garbage after the value (`1]x`), parses `1e400` to inf,
prints inf as `null` and -0.0 as `0`.
