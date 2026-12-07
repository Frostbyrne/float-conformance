#!/bin/sh
# run-jvm.sh <jdk8|temurin21|openjdk26> <java|jackson|jackson-fast|gson>
D=$(cd "$(dirname "$0")" && pwd)
case "$1" in
  jdk8) J=/usr/lib/jvm/java-8-openjdk/jre/bin/java ;;
  temurin21) J="$D/vendor/temurin21/bin/java" ;;
  openjdk26) J=/usr/lib/jvm/java-26-openjdk/bin/java ;;
  *) echo "unknown jvm $1" >&2; exit 2 ;;
esac
CP="$D/build/java:$D/vendor/jackson-databind-2.23.0.jar:$D/vendor/jackson-core-2.23.0.jar:$D/vendor/jackson-annotations-2.23.jar:$D/vendor/gson-2.15.0.jar"
exec "$J" -XX:ActiveProcessorCount=1 -XX:+UseSerialGC -Xss16m -Xmx1g -cp "$CP" Harness "$2"
