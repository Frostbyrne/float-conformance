#!/bin/sh
# C/C++ JSON library harness. Every library is fetched at a PINNED git commit SHA
# (verified after checkout) into ./vendor, then compiled into ONE binary ./cjson-harness
# that serves one implementation selected by argv[1] (see impls.json).
# Single core, low priority: nice -n 19, make -j1.
set -eu
cd "$(dirname "$0")"
HERE=$(pwd)
V=$HERE/vendor
mkdir -p "$V"

# name  repo  commit-sha  (tag, for humans)
PINS='
rapidjson Tencent/rapidjson 297637bc0a0f00dc504dbc1a47ebdaa577f8ae19 master
nlohmann nlohmann/json 55f93686c01528224f448c19128836e7df245f72 v3.12.0
simdjson simdjson/simdjson e1aec421bdbb6c0c177ba2c7c8ebb353faa11f5b v5.4.1
yyjson ibireme/yyjson 6447536015f3d600f3d65323b10976103b337ca7 0.13.0
cjson DaveGamble/cJSON c859b25da02955fef659d658b8f324b5cde87be3 v1.7.19
jansson akheron/jansson dbb5fb3636e155fccfce4cd215de752779bd6971 v2.15.1
json-c json-c/json-c aa716cd8d663c976b99b0f30f102ee1d8ef63146 json-c-0.19-20260627
sajson chadaustin/sajson 68fe32ed6bcb5ac026671d6eadac9024a21c8b05 master
'

echo "$PINS" | while read -r name repo sha tag; do
  [ -n "$name" ] || continue
  d=$V/$name
  if [ -d "$d/.git" ] && [ "$(git -C "$d" rev-parse HEAD)" = "$sha" ]; then continue; fi
  rm -rf "$d"; mkdir -p "$d"
  git -C "$d" init -q
  git -C "$d" remote add origin "https://github.com/$repo.git"
  git -C "$d" fetch -q --depth 1 origin "$sha"
  git -C "$d" -c advice.detachedHead=false checkout -q FETCH_HEAD
  got=$(git -C "$d" rev-parse HEAD)
  [ "$got" = "$sha" ] || { echo "SHA mismatch for $name: $got != $sha" >&2; exit 1; }
  echo "fetched $name $tag $sha"
done

B=$HERE/build
mkdir -p "$B"
N="nice -n 19"
CC=${CC:-gcc}
CXX=${CXX:-g++}
OPT="-O2 -fno-fast-math"

# jansson (cmake, static)
if [ ! -f "$B/jansson/lib/libjansson.a" ]; then
  $N cmake -S "$V/jansson" -B "$B/jansson-b" -DCMAKE_BUILD_TYPE=Release \
    -DJANSSON_BUILD_DOCS=OFF -DJANSSON_WITHOUT_TESTS=ON -DJANSSON_EXAMPLES=OFF \
    -DJANSSON_BUILD_SHARED_LIBS=OFF -DCMAKE_INSTALL_PREFIX="$B/jansson" \
    -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_POLICY_VERSION_MINIMUM=3.5 >/dev/null
  $N cmake --build "$B/jansson-b" -j1 >/dev/null
  $N cmake --install "$B/jansson-b" >/dev/null
fi

# json-c (cmake, static)
if [ ! -f "$B/json-c/lib/libjson-c.a" ]; then
  $N cmake -S "$V/json-c" -B "$B/json-c-b" -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=OFF -DBUILD_STATIC_LIBS=ON -DBUILD_TESTING=OFF \
    -DBUILD_APPS=OFF -DDISABLE_EXTRA_LIBS=ON -DCMAKE_INSTALL_PREFIX="$B/json-c" \
    -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_POLICY_VERSION_MINIMUM=3.5 >/dev/null
  $N cmake --build "$B/json-c-b" -j1 >/dev/null
  $N cmake --install "$B/json-c-b" >/dev/null
fi

# single-file C libraries
$N $CC $OPT -c "$V/cjson/cJSON.c" -o "$B/cJSON.o"
$N $CC $OPT -c "$V/yyjson/src/yyjson.c" -o "$B/yyjson.o"
$N $CC $OPT -I"$B/json-c/include" -c jsonc_impl.c -o "$B/jsonc_impl.o"
# json-c and jansson both export json_object_get: partially link json-c + glue into one
# object and keep only the glue symbols global.
ld -r -o "$B/jsonc_all.o" "$B/jsonc_impl.o" --whole-archive "$B/json-c/lib/libjson-c.a" --no-whole-archive
objcopy --keep-global-symbol=jc_parse_c --keep-global-symbol=jc_print_c \
  --keep-global-symbol=jc_version_c "$B/jsonc_all.o" "$B/jsonc_local.o"
# simdjson amalgamation (default runtime dispatch)
[ -f "$B/simdjson.o" ] || $N $CXX -std=c++20 $OPT -c "$V/simdjson/singleheader/simdjson.cpp" -o "$B/simdjson.o"

$N $CXX -std=c++20 $OPT -Wall -Wno-unused-function \
  -I"$V/rapidjson/include" -I"$V/nlohmann/single_include" \
  -I"$V/simdjson/singleheader" -I"$V/yyjson/src" -I"$V/cjson" \
  -I"$B/jansson/include" -I"$V/sajson/include" \
  -DPIN_RAPIDJSON='"297637bc0a0f00dc504dbc1a47ebdaa577f8ae19"' \
  -DPIN_SAJSON='"68fe32ed6bcb5ac026671d6eadac9024a21c8b05"' \
  harness.cpp "$B/cJSON.o" "$B/yyjson.o" "$B/simdjson.o" "$B/jsonc_local.o" \
  "$B/jansson/lib/libjansson.a" -lpthread -lm \
  -o cjson-harness
echo "built $HERE/cjson-harness"
