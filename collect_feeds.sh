#!/usr/bin/env bash

set -euo pipefail

mkdir -p data/raw/feeds

timestamp=$(date -u +%Y%m%dT%H%M%SZ)

for feed in discover curated latest latest_less_filtered; do
  file="data/raw/feeds/${timestamp}_${feed}"

  echo "Collecting $feed"

  curl -fsSL --max-time 30 \
    "https://dev.to/$feed" \
    -o "${file}.html.tmp"

  mv "${file}.html.tmp" "${file}.html"

  python3 parser.py "${file}.html" >"${file}.json.tmp"
  mv "${file}.json.tmp" "${file}.json"

  sleep 5
done
