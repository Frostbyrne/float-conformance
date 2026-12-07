# Newtonsoft.Json 13.0.4: float deserialization rounds twice

**Status: NEW** (searched JamesNK/Newtonsoft.Json for "float rounding double", "double rounding",
"single precision wrong"; no match). 13.0.4 is the latest release.

`JsonConvert.DeserializeObject<float>` / `float[]` read the number as a double and convert.
Full run: parse32 4,964 PARSE_MISROUND (`float.Parse` on the same runtime: 0).

Reproducer: `findings/repro/newtonsoft-json/` (Program.cs, repro.csproj pinning `[13.0.4]`)

    cd findings/repro/newtonsoft-json && nice -n 19 dotnet build -c Release -o /tmp/nj -m:1 && dotnet /tmp/nj/repro.dll

    1.000000059604644775390625000000001    Newtonsoft float 0x3f800000  float[] 0x3f800000  float.Parse 0x3f800001  correct 0x3f800001
    7.038531e-26                           Newtonsoft float 0x15ae43fe  float[] 0x15ae43fe  float.Parse 0x15ae43fd  correct 0x15ae43fd

Verified with the oracle and glibc strtof.

Also: print64 inherits the KNOWN .NET 10.0.9 power-of-two round-trip bug (see dotnet.md).
Documented / informational: accepts non-JSON numbers by default (`.5`, `1.`, `01`, octal `010` → 8,
hex `0x10`, `NaN`, `Infinity`): 46 PARSE_ACCEPT_INVALID per op.
