#!/bin/bash
# Builds nestbox-demo.zip: the folder to copy onto each card's boot partition.
#   bash src/demo/bundle.sh OUT.zip
set -eu
out=$(realpath -m "${1:?usage: bash src/demo/bundle.sh OUT.zip}")
repo=$(cd "$(dirname "$0")/../.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
d=$tmp/nestbox-demo
mkdir -p "$d"
cp "$repo"/src/demo/{install.sh,final-demo,nestbox-boot,demo.conf,README.txt} "$d/"
cp "$repo"/src/demo/nestbox-{relay,join,cmdlisten}.service "$d/"
cp "$repo"/src/{nestrelay,relayprobe,speedcheck,cmdlisten} "$d/"
rm -f "$out"
(cd "$tmp" && zip -q -X -r "$out" nestbox-demo)
echo "Wrote $out:"
unzip -l "$out" | tail -n +4 | head -n -2
