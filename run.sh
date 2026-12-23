#!/usr/bin/env bash
# One refresh: fetch what is new, rebuild, and replace the published files only if the build passed its checks.
# usage: run.sh CACHE_DIR OUT_DIR
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); cache=$1; out=$2
mkdir -p "$cache" "$out"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
python3 "$here/fetch.py" "$cache" 14
python3 "$here/build.py" "$cache" "$tmp"
# extra layers come from other agencies: if this step fails, the cloud map still goes out
python3 "$here/layers.py" "$cache" "$tmp" || echo "layers failed, publishing clouds only"
cp -r "$tmp"/. "$out"/
