# Gson 2.15.0: float/Float deserialization rounds twice

**Status: NEW** (searched google/gson for "float double rounding", "float precision",
"FloatTypeAdapter"; no match). Present on master: `TypeAdapters.FloatAdapter.read` returns
`(float) in.nextDouble()`. 2.15.0 is the latest release.

Full run: java-gson parse32 4,964 PARSE_MISROUND (same count as numpy and Newtonsoft, which also round through double;
`Float.parseFloat` on the same JVM: 0).

Reproducer: `findings/repro/gson/Repro.java`

    java -cp harness/jvm-dotnet/vendor/gson-2.15.0.jar findings/repro/gson/Repro.java    # JDK 11+

    1.000000059604644775390625000000001    gson float 0x3f800000  float[] 0x3f800000  Float.parseFloat 0x3f800001  correct 0x3f800001
    7.038531e-26                           gson float 0x15ae43fe  float[] 0x15ae43fe  Float.parseFloat 0x15ae43fd  correct 0x15ae43fd

Verified with the oracle and glibc strtof. Gson does not promise correct rounding for float, so this
is a lower-severity candidate; the fix would be `Float.parseFloat(in.nextString())`-style parsing
for number tokens.

Documented / informational: `new Gson()` is lenient (accepts `+1`, `.5`, `01`, `NaN`, `Infinity`;
58 PARSE_ACCEPT_INVALID per op). Printing follows `Double.toString` (Java's at-least-2-digits rule).
