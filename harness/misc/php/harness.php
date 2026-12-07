<?php
// float-conformance harness for PHP (run with: php -n -d precision=14 -d serialize_precision=-1).
// php-float: parse = is_numeric($s) ? (float)$s : reject (zend_strtod); print = var_export($x, true)
//            (uses serialize_precision=-1 -> shortest round-trip; PHP's plain (string)$x uses precision=14
//            and is NOT round-trip, so it is not what we test).
// php-json:  parse = json_decode("[" . $s . "]"), int results converted with (float);
//            print = json_encode([$x]) with the brackets stripped.
$impl = $argv[1] ?? 'php-float';
function bits64($x) { return '0x' . bin2hex(pack('E', $x)); }
function unbits64($h) {
    if (!preg_match('/^0[xX][0-9a-fA-F]{16}$/', $h)) return null;
    return unpack('E', hex2bin(substr($h, 2)))[1];
}
$in = fopen('php://stdin', 'r');
while (($line = fgets($in)) !== false) {
    if (trim($line) === '') continue;
    try {
        $req = json_decode($line, true, 512, JSON_THROW_ON_ERROR);
        $op = $req['op'] ?? '';
        if ($op === 'info') {
            $resp = ['impl' => "$impl (PHP " . PHP_VERSION . ($impl === 'php-json' ? ' ext/json ' . phpversion('json') : '') . ')',
                     'ops' => ['parse64', 'print64'],
                     'grammar' => $impl === 'php-json' ? 'json' : 'general'];
        } elseif ($op === 'parse64') {
            $r = [];
            foreach ($req['s'] as $s) {
                try {
                    if ($impl === 'php-json') {
                        $v = json_decode('[' . $s . ']', false, 512, JSON_THROW_ON_ERROR);
                        if (!is_array($v) || count($v) !== 1) { $r[] = 'err:not a single value'; continue; }
                        $v = $v[0];
                        if (is_int($v)) $v = (float)$v;
                        if (!is_float($v)) { $r[] = 'err:not a number (' . gettype($v) . ')'; continue; }
                        $r[] = bits64($v);
                    } else {
                        if (!is_string($s) || !is_numeric($s)) { $r[] = 'err:not numeric'; continue; }
                        $r[] = bits64((float)$s);
                    }
                } catch (Throwable $e) { $r[] = 'err:' . get_class($e) . ': ' . $e->getMessage(); }
            }
            $resp = ['r' => $r];
        } elseif ($op === 'print64') {
            $r = [];
            foreach ($req['b'] as $b) {
                try {
                    $x = unbits64($b);
                    if ($x === null) { $r[] = 'err:bad bits'; continue; }
                    if ($impl === 'php-json') {
                        $t = json_encode([$x], JSON_THROW_ON_ERROR);
                        $r[] = substr($t, 1, -1);
                    } else {
                        $r[] = var_export($x, true);
                    }
                } catch (Throwable $e) { $r[] = 'err:' . get_class($e) . ': ' . $e->getMessage(); }
            }
            $resp = ['r' => $r];
        } else {
            $resp = ['error' => 'unsupported op'];
        }
    } catch (Throwable $e) {
        $resp = ['error' => 'bad request: ' . $e->getMessage()];
    }
    echo json_encode($resp, JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE), "\n";
    fflush(STDOUT);
}
