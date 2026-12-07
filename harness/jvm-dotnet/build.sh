#!/bin/sh
# Builds the JVM and .NET harnesses from PINNED versions. Single core, nice 19.
# JVM:
#   Temurin JRE 21.0.13.1+2 (x64 linux tarball, sha256 below) -> vendor/temurin21
#   System OpenJDK 8 JRE   /usr/lib/jvm/java-8-openjdk/jre (verified 1.8.0_502-b07; reported by `info`)
#   System OpenJDK 26      /usr/lib/jvm/java-26-openjdk   (verified 26.0.2; also provides javac)
#   Harness.java is compiled ONCE with `javac --release 8` so the same class files run on all JVMs.
#   Maven Central jars (sha256-pinned): jackson-databind 2.23.0, jackson-core 2.23.0,
#   jackson-annotations 2.23, gson 2.15.0.
# .NET:
#   System .NET SDK 10.0.301 / runtime Microsoft.NETCore.App 10.0.9 (System.Text.Json is inbox;
#   exact versions reported by `info`); Newtonsoft.Json [13.0.4] pinned in dotnet/harness.csproj and
#   dotnet/packages.lock.json (restore --locked-mode).
# Bulky downloads (Temurin, NuGet package cache) go to $FCJD_BULK (default: ./vendor). If set
# elsewhere (e.g. a tmpfs when /home is full) vendor/temurin21 is a symlink to it.
set -eu
D=$(cd "$(dirname "$0")" && pwd)
cd "$D"
BULK=${FCJD_BULK:-$D/vendor}
mkdir -p vendor build/java "$BULK"
JAVAC=${JAVAC:-/usr/lib/jvm/java-26-openjdk/bin/javac}
M=https://repo1.maven.org/maven2
fetch() { # url dest sha256
  if [ -f "$2" ] && echo "$3  $2" | sha256sum -c --status; then return 0; fi
  curl -sSfL -o "$2.part" "$1"
  echo "$3  $2.part" | sha256sum -c --status || { echo "sha256 mismatch: $1" >&2; rm -f "$2.part"; exit 1; }
  mv "$2.part" "$2"
}
fetch $M/com/fasterxml/jackson/core/jackson-databind/2.23.0/jackson-databind-2.23.0.jar vendor/jackson-databind-2.23.0.jar abd1edd2736c764da03fe6cb7a9de70d48dd0a198aed131604c564bff62f9cc1
fetch $M/com/fasterxml/jackson/core/jackson-core/2.23.0/jackson-core-2.23.0.jar vendor/jackson-core-2.23.0.jar 449798beb4c4ec26de9cc25b39ca2198036883fb905ca968cbef7136d19a25d9
fetch $M/com/fasterxml/jackson/core/jackson-annotations/2.23/jackson-annotations-2.23.jar vendor/jackson-annotations-2.23.jar e5b60c3088e0887b290ff9226394354589a1dad583743944b7f5538661056b4c
fetch $M/com/google/code/gson/gson/2.15.0/gson-2.15.0.jar vendor/gson-2.15.0.jar 96d3dd843dc2911de01cdabcd50064cb9e860353102a0a78c96fd833d396fc7d

if [ ! -x "$BULK/temurin21/bin/java" ]; then
  fetch 'https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2/OpenJDK21U-jre_x64_linux_hotspot_21.0.13.1_2.tar.gz' \
    "$BULK/temurin21-jre.tar.gz" 18f44fab9065217f3ba61d0eef8a7b5f3c3713aa7293001b0d4ac10ede3850f0
  rm -rf "$BULK/temurin21.tmp"; mkdir -p "$BULK/temurin21.tmp"
  tar -xzf "$BULK/temurin21-jre.tar.gz" -C "$BULK/temurin21.tmp" --strip-components=1
  rm -rf "$BULK/temurin21"; mv "$BULK/temurin21.tmp" "$BULK/temurin21"; rm -f "$BULK/temurin21-jre.tar.gz"
fi
if [ "$BULK" != "$D/vendor" ]; then rm -rf vendor/temurin21; ln -s "$BULK/temurin21" vendor/temurin21; fi

CP=vendor/jackson-databind-2.23.0.jar:vendor/jackson-core-2.23.0.jar:vendor/jackson-annotations-2.23.jar:vendor/gson-2.15.0.jar
nice -n 19 "$JAVAC" -J-XX:ActiveProcessorCount=1 -J-XX:+UseSerialGC --release 8 -Xlint:-options \
  -encoding UTF-8 -cp "$CP" -d build/java java/Harness.java

export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export NUGET_PACKAGES="$BULK/nuget"
nice -n 19 dotnet restore dotnet/harness.csproj --locked-mode --disable-build-servers -v:q
nice -n 19 dotnet publish dotnet/harness.csproj -c Release -o build/dotnet --no-restore \
  -m:1 --disable-build-servers -p:UseSharedCompilation=false -p:SelfContained=false -v:q -nologo
echo "built: build/java (Harness.class), build/dotnet/harness.dll"
