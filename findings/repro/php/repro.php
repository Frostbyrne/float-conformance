<?php
// PHP (Zend/zend_strtod.c, David Gay's strtod): decimal exponents larger than
// 19999 in magnitude are clamped to 19999, so a long mantissa whose exponent
// cancels it is converted wrongly. Affects (float) casts, floatval, is_numeric
// strings and json_decode.
$a = "1" . str_repeat("0", 20000) . "e-20000";   // == 1
$b = "0." . str_repeat("0", 20000) . "1e20001";  // == 1
var_dump((float)$a, (float)$b, json_decode("[$a]")[0]);
$c = "1" . str_repeat("0", 19999) . "e-19999";   // control: correct
var_dump((float)$c);
echo PHP_VERSION, "\n";
