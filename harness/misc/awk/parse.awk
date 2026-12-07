# Reads one hex-encoded byte string per line; decodes it; splits it (so the field is a
# POSIX "strnum" candidate, exactly like an input field), and if gawk considers it numeric,
# prints the double with %a (glibc, exact).  Otherwise prints "E".
BEGIN {
    for (i = 0; i < 256; i++) H[sprintf("%02x", i)] = sprintf("%c", i)
}
{
    s = ""
    n = length($0)
    for (i = 1; i < n; i += 2) s = s H[substr($0, i, 2)]
    m = split(s, a, /\001\002\003NEVER\003\002\001/)
    if (m == 1 && typeof(a[1]) == "strnum") {
        x = a[1] * 1   # not "+ 0": -0 + 0 == +0
        printf "%a\n", x
    } else {
        print "E"
    }
}
