# OpenJDK 8 (1.8.0_502): two long-fixed upstream bugs still present in JDK 8

Both are fixed in later JDKs (Temurin 21 and OpenJDK 26 are clean on the same corpus).

## 1. `Double.toString` / `Float.toString` not shortest — KNOWN
[JDK-4511638](https://bugs.openjdk.org/browse/JDK-4511638), fixed in JDK 19 (Raffaello Giulietti's
algorithm). Example: `Double.toString(1e23)` → `9.999999999999999E22`. Full run: print64 457
NOT_SHORTEST, print32 2,731 NOT_SHORTEST and 8 NOT_CLOSEST (e.g. 0x6a389277 → `5.5783502E25`,
closest is `5.5783503e25`). All round-trip.

## 2. Leading fraction zeros plus a large exponent overflow to Infinity — KNOWN
[JDK-8043740](https://bugs.openjdk.org/browse/JDK-8043740) ("Doubles with large exponents overflow to
Infinity incorrectly"), fixed in JDK 9. Example: `Double.parseDouble("0." + "0"*400 + "1e401")` →
Infinity (correct 1.0). 4 PARSE_MISROUND each in parse64/parse32.
