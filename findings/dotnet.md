# .NET (System.Private.CoreLib 10.0.9, System.Text.Json 10.0.9)

## 1. `double.ToString()` / `"R"` does not round-trip for some powers of two — KNOWN
**Status: KNOWN** — [dotnet/runtime#135582](https://github.com/dotnet/runtime/issues/135582) (closed);
fixed for 10.0 servicing by [#135614](https://github.com/dotnet/runtime/pull/135614) (milestone 10.0.14).
Our pinned runtime is 10.0.9, so it is still affected.

Affected impls: dotnet, dotnet-system-text-json, dotnet-newtonsoft-json (all format with the runtime's
shortest formatter). 3 PRINT_NOT_ROUNDTRIP in print64 each:

| bits | printed | parses back to | correct shortest |
|---|---|---|---|
| 0x3e60000000000000 (2^-25) | 2.980232238769531E-08 | 0x3e5fffffffffffff | 2.9802322387695312e-08 |
| 0x0410000000000000 (2^-958) | 4.104536801298376E-289 | 0x040fffffffffffff | 4.1045368012983762e-289 |
| 0x8410000000000000 | -4.104536801298376E-289 | 0x840fffffffffffff | -4.1045368012983762e-289 |

Reproducer (from the upstream issue, public API):

    double d = Math.ScaleB(1.0, -958);
    string r = d.ToString("R", CultureInfo.InvariantCulture);    // "4.104536801298376E-289"
    double.Parse(r, CultureInfo.InvariantCulture) == d            // false

Verified: `python3 -I findings/repro/verify.py print64 0x0410000000000000 4.104536801298376E-289` →
roundtrip False (parses to 0x040fffffffffffff); CPython repr gives 4.1045368012983762e-289.

## 2. System.Text.Json / `Utf8Parser`: exact ties at the digit-buffer limit round up — KNOWN (bug family)
**Status: KNOWN family** — [dotnet/runtime#134839](https://github.com/dotnet/runtime/issues/134839)
(entry UTF8PARSER-FLOAT-1: "exact ties round up instead of to even"), with an open fix PR
[#138242](https://github.com/dotnet/runtime/pull/138242) ("correct UTF-8 parsing's digit-boundary and
discarded-tail handling"). The upstream examples use trailing zeros after the decimal point; our
trigger is different (no zeros at all: exactly 112 significant digits for float, 767 for double), and
falls under the "digit-boundary" part of #138242. Worth adding as a regression test there.

Affected impl: dotnet-system-text-json (parse64 4, parse32 66 in the full run; see
`results/SUMMARY.md`). `double.Parse`/`float.Parse` are correct on the same inputs.

Reproducer: `findings/repro/system-text-json/` (Program.cs + cases.txt)

    cd findings/repro/system-text-json && nice -n 19 dotnet build -c Release -o /tmp/stj -m:1 && dotnet /tmp/stj/repro.dll

Output (.NET 10.0.9):

    float  JsonSerializer 0x007cbd63  Utf8Parser 0x007cbd63  float.Parse 0x007cbd62  (correct 0x007cbd62)
    double JsonSerializer 0x00167a0233375bc3  Utf8Parser 0x00167a0233375bc3  double.Parse 0x00167a0233375bc2  (correct 0x00167a0233375bc2, len 774)

float input: `11455539976387538177088194923862358362703117880826626040520244217645853997133986723611087654717266559600830078125e-150`
(an exact float32 tie, 112 significant digits). Verified with the oracle and glibc strtof (0x007cbd62).
