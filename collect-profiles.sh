#!/usr/bin/env bash

set -uo pipefail

mkdir -p data/raw/profiles data/raw/users data/parsed/profiles

fetch() {
  local url="$1"
  local destination="$2"
  local status

  [[ -s "$destination" ]] && return 0

  sleep 5

  status=$(curl -sSL \
    --max-time 30 \
    -w '%{http_code}' \
    -o "${destination}.tmp" \
    "$url") || return 1

  case "$status" in
  200)
    mv "${destination}.tmp" "$destination"
    ;;
  429)
    echo "Rate limit reached. Resume later." >&2
    exit 1
    ;;
  *)
    echo "HTTP $status: $url" >&2
    rm -f "${destination}.tmp"
    return 1
    ;;
  esac
}

while read -r id; do
  api="data/raw/users/${id}.json"
  html="data/raw/profiles/${id}.html"
  output="data/parsed/profiles/${id}.json"

  [[ -s "$output" ]] && continue

  fetch "https://dev.to/api/users/${id}" "$api" || continue

  username=$(jq -er '.username' "$api") || continue

  echo "Collecting $id: $username"

  fetch "https://dev.to/${username}" "$html" || continue

  if python3 profile_parser.py "$html" >"${output}.tmp"; then
    mv "${output}.tmp" "$output"
  else
    echo "Parser failed: $username" >&2
    rm -f "${output}.tmp"
  fi

done <authors.txt
