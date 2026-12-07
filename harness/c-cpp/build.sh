#!/bin/sh
# Builds ./harness (one binary, impl selected by argv[1]) from PINNED sources.
#   fast_float        v9.0.0  7b546290044a3ad1f44ca7a36f42356048cc4f57
#   double-conversion v3.4.0  9dd6227ee3e29807183e56877f0282aeb40b8b1e
#   ryu               master  4c0618b0e44f7ef027ebae05d2cc7812048f7c8f (last tag v2.0 is 2020; master pinned)
#   dragonbox         1.1.3   3053a74ac81099591a12a55341a203d9688fbb92
#   {fmt}             12.2.1  208219daff58f2a7438f6931cc2ddc358acf33ef
#   glibc + libstdc++: system toolchain; versions reported at runtime by `info`
#   (built/verified with GCC 16.2.1 20260810, glibc 2.44).
# Single core, nice 19. Sources go to ./deps (git fetch by exact SHA).
set -eu
cd "$(dirname "$0")"
CXX=${CXX:-g++}
CC=${CC:-gcc}
mkdir -p deps obj

fetch() { # dir url sha
  d=deps/$1
  if [ -d "$d/.git" ] && [ "$(git -C "$d" rev-parse HEAD)" = "$3" ]; then return 0; fi
  rm -rf "$d"; mkdir -p "$d"
  git -C "$d" init -q
  git -C "$d" remote add origin "$2"
  git -C "$d" fetch -q --depth 1 origin "$3"
  git -C "$d" -c advice.detachedHead=false checkout -q FETCH_HEAD
  [ "$(git -C "$d" rev-parse HEAD)" = "$3" ] || { echo "SHA mismatch for $1" >&2; exit 1; }
}
FF_SHA=7b546290044a3ad1f44ca7a36f42356048cc4f57
DC_SHA=9dd6227ee3e29807183e56877f0282aeb40b8b1e
RYU_SHA=4c0618b0e44f7ef027ebae05d2cc7812048f7c8f
DB_SHA=3053a74ac81099591a12a55341a203d9688fbb92
FMT_SHA=208219daff58f2a7438f6931cc2ddc358acf33ef
fetch fast_float https://github.com/fastfloat/fast_float.git $FF_SHA
fetch double-conversion https://github.com/google/double-conversion.git $DC_SHA
fetch ryu https://github.com/ulfjack/ryu.git $RYU_SHA
fetch dragonbox https://github.com/jk-jeon/dragonbox.git $DB_SHA
fetch fmt https://github.com/fmtlib/fmt.git $FMT_SHA

OPT="-O2 -fno-fast-math -ffp-contract=off"
N="nice -n 19"
for f in deps/double-conversion/double-conversion/*.cc; do
  $N $CXX -std=c++17 $OPT -Ideps/double-conversion -c "$f" -o obj/dc_$(basename "$f" .cc).o
done
for f in d2s f2s s2d s2f; do
  $N $CC -std=c99 $OPT -Ideps/ryu -c deps/ryu/ryu/$f.c -o obj/ryu_$f.o
done
$N $CXX -std=c++17 $OPT -Ideps/dragonbox/include -Ideps/dragonbox/source \
  -c deps/dragonbox/source/dragonbox_to_chars.cpp -o obj/dragonbox_to_chars.o
$N $CXX -std=c++20 $OPT -Wall \
  -Ideps/fast_float/include -Ideps/double-conversion -Ideps/ryu \
  -Ideps/dragonbox/include -Ideps/fmt/include -DFMT_HEADER_ONLY \
  -DFF_VER='"v9.0.0 '$FF_SHA'"' -DDC_VER='"v3.4.0 '$DC_SHA'"' \
  -DRYU_VER='"master '$RYU_SHA'"' -DDB_VER='"1.1.3 '$DB_SHA'"' -DFMT_VER='"12.2.1 '$FMT_SHA'"' \
  -c harness.cpp -o obj/harness.o
$N $CXX -o harness obj/*.o
echo "built c-cpp harness"
