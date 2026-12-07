# PHP 8.5.8 (`Zend/zend_strtod.c`): decimal exponent clamped at 19999

**Status: NEW** (searched php/php-src for "19999 exponent", "zend_strtod exponent",
"float string exponent wrong long"; no match). Present on master (`Zend/zend_strtod.c`, the
`if (L > 19999) e = 19999; /* safe for 16 bit ints */` block from David Gay's strtod).

An exponent whose magnitude exceeds 19999 is replaced by ±19999 before the mantissa length is
taken into account, so a long mantissa whose exponent cancels it converts to the wrong value.
Esoteric (needs > 20000 digits), low severity, but the result is wrong by a factor of 10 or more
rather than by 1 ulp. Affects `(float)`, `floatval`, numeric strings and `json_decode`.

Reproducer: `findings/repro/php/repro.php`

    php -n findings/repro/php/repro.php

    float(10)      # "1" . 20000 zeros . "e-20000"   (correct 1)
    float(0.01)    # "0." . 20000 zeros . "1e20001"  (correct 1)
    float(10)      # json_decode of the first        (correct 1)
    float(1)       # control with 19999 zeros / e-19999

Verified: oracle and CPython float() give 1.0. glibc, fast_float, Go, Java, .NET, Rust are correct.
Full run: php-float 2, php-json 2 PARSE_MISROUND (plus `-0` → +0 for php-json, integer path).
