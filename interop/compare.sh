#!/bin/sh
# Compares with comrak on random texts: interop/compare.sh [seed] [how many] [how many to show]
set -eu
cd "$(dirname "$0")"

seed="${1:-1}"
count="${2:-20000}"
show="${3:-0}"
mkdir -p out
(cd ../bench/rust && cargo build --release --quiet)
binx build compare.bx -o out/compare

for kind in all marks lists links html; do
  words=12
  if [ "$kind" = all ]; then
    python3 make_texts.py "$seed" "$count" $words out/texts.txt
  else
    python3 make_texts.py "$seed" "$count" $words out/texts.txt "$kind"
  fi
  for flavor in commonmark github; do
    ../bench/rust/target/release/markdownbench "$flavor" out/texts.txt out/comrak.txt
    printf '%s ' "$kind"
    out/compare "$flavor" out/texts.txt out/comrak.txt "$show"
  done
done
