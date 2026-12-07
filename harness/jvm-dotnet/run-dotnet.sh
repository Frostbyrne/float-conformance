#!/bin/sh
# run-dotnet.sh <dotnet|dotnet-stj|dotnet-newtonsoft>
D=$(cd "$(dirname "$0")" && pwd)
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_PROCESSOR_COUNT=1 DOTNET_gcServer=0 DOTNET_GCgen0size=0x4000000
exec dotnet "$D/build/dotnet/harness.dll" "$@"
