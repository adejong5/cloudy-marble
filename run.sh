#!/usr/bin/env bash
# One refresh: fetch what is new, rebuild, and replace the published files only if the build passed its checks.
# usage: run.sh CACHE_DIR OUT_DIR
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); cache=$1; out=$2
mkdir -p "$cache" "$out"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
python3 "$here/fetch.py" "$cache" 14
python3 "$here/build.py" "$cache" "$tmp"
cp -r "$tmp"/. "$out"/
