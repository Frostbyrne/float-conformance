#!/bin/sh
# harness/misc: Zig std, Lua/LuaJIT tonumber, PHP, Ruby, Perl, gawk, SQLite.
# Pinned (system toolchains; build fails if a version differs):
#   Zig 0.15.1 (~/.local/bin/zig) -- only compiled component
#   Lua 5.5.0 (lua), Lua 5.4.8 (lua5.4), LuaJIT 2.1.1785192264 (luajit)
#   PHP 8.5.8 (run with -n: no php.ini; precision=14, serialize_precision=-1 set explicitly)
#   Ruby 3.4.10 with default gem json 2.9.1
#   Perl 5.42.2 with core JSON::PP 4.16
#   GNU Awk 5.4.1
#   CPython 3.14.6 + SQLite 3.53.4 (stdlib sqlite3 module; also used for the gawk shim)
set -eu
cd "$(dirname "$0")"
D=$(pwd)
fail() { echo "build.sh: $*" >&2; exit 1; }
need() { # need <cmd> <expected substring> <version command...>
  c=$1; want=$2; shift 2
  p=$(command -v "$c") || fail "$c not found"
  got=$("$@" 2>&1 | head -1)
  case "$got" in *"$want"*) ;; *) fail "$c: need '$want', got '$got'";; esac
  echo "$p"
}
ZIG=$(need "${ZIG:-zig}" "0.15.1" "${ZIG:-zig}" version)
LUA55=$(need lua "Lua 5.5.0" lua -v)
LUA54=$(need lua5.4 "Lua 5.4.8" lua5.4 -v)
LUAJIT=$(need luajit "LuaJIT 2.1.1785192264" luajit -v)
PHP=$(need php "PHP 8.5.8 " php -n -v)
RUBY=$(need ruby "ruby 3.4.10" ruby -v)
[ "$(ruby -rjson -e 'print JSON::VERSION')" = "2.9.1" ] || fail "need ruby json 2.9.1"
PERL=$(need perl "v5.42.2" perl -e 'printf "v%vd\n", $^V')
[ "$(perl -MJSON::PP -e 'print $JSON::PP::VERSION')" = "4.16" ] || fail "need JSON::PP 4.16"
GAWK=$(need gawk "GNU Awk 5.4.1" gawk --version)
PY=$(need "${PYTHON:-python3.14}" "3.14.6 3.53.4" "${PYTHON:-python3.14}" -I -c 'import platform,sqlite3;print(platform.python_version(),sqlite3.sqlite_version)')

# Zig: single-threaded build, cache outside the project tree
export ZIG_GLOBAL_CACHE_DIR=${ZIG_GLOBAL_CACHE_DIR:-${TMPDIR:-/tmp}/fc-misc-zigcache}
export ZIG_LOCAL_CACHE_DIR=$ZIG_GLOBAL_CACHE_DIR
(cd zig && nice -n 19 taskset -c 0 "$ZIG" build-exe -O ReleaseSafe -fsingle-threaded -lc -femit-bin=zig-harness harness.zig)
rm -f zig/zig-harness.o

w() { printf '#!/bin/sh\n%s\n' "$2" > "$1"; chmod +x "$1"; }
w run-zig      "exec \"$D/zig/zig-harness\" \"\$@\""
w run-lua55    "exec $LUA55 \"$D/lua/harness.lua\" \"\$@\""
w run-lua54    "exec $LUA54 \"$D/lua/harness.lua\" \"\$@\""
w run-luajit   "exec $LUAJIT \"$D/lua/harness.lua\" \"\$@\""
w run-php      "exec $PHP -n -d precision=14 -d serialize_precision=-1 -d memory_limit=-1 \"$D/php/harness.php\" \"\$@\""
w run-ruby     "exec $RUBY --disable-gems \"$D/ruby/harness.rb\" \"\$@\""
w run-perl     "exec $PERL \"$D/perl/harness.pl\" \"\$@\""
w run-gawk     "GAWK=$GAWK exec $PY -I \"$D/awk/shim.py\" \"\$@\""
w run-sqlite   "exec $PY -I \"$D/sqlite/harness.py\" \"\$@\""
echo "built harness/misc"
