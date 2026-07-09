#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
OUTPUT_DIR=${1:-"$ROOT_DIR/cheerp-host/dist"}
VERSION=$(<"$ROOT_DIR/src/main/resources/nl/utwente/groove/resource/version/GROOVE_VERSION")
RELEASE_DIR=${RELEASE_DIR:-"$ROOT_DIR/release/target/groove-${VERSION//./_}"}
SECTION_DIR="$ROOT_DIR/tutorial/sections"
WORK_DIR=

cleanup() {
  if [[ -n "$WORK_DIR" ]]; then
    rm -rf "$WORK_DIR"
  fi
}
trap cleanup EXIT

if [[ ! -d "$RELEASE_DIR" ]]; then
  RELEASE_ZIP="$ROOT_DIR/release/target/groove-${VERSION//./_}-bin.zip"
  if [[ ! -f "$RELEASE_ZIP" ]]; then
    printf 'Missing release directory: %s\nRun cheerp-host/build-pages.sh first.\n' "$RELEASE_DIR" >&2
    exit 1
  fi

  WORK_DIR=$(mktemp -d)
  unzip -q "$RELEASE_ZIP" -d "$WORK_DIR"
  RELEASE_DIR="$WORK_DIR/groove-${VERSION//./_}"
fi

if [[ ! -f "$RELEASE_DIR/bin/Simulator.jar" ]]; then
  printf 'Missing Simulator.jar in %s/bin\n' "$RELEASE_DIR" >&2
  exit 1
fi

if [[ ! -d "$SECTION_DIR" ]]; then
  printf 'Missing tutorial sections directory: %s\n' "$SECTION_DIR" >&2
  exit 1
fi

rm -rf "$OUTPUT_DIR"
install -d \
  "$OUTPUT_DIR/groove-app/bin" \
  "$OUTPUT_DIR/groove-app/lib" \
  "$OUTPUT_DIR/groove-app/sections"

cp "$ROOT_DIR/cheerp-host/index.html" "$OUTPUT_DIR/index.html"
cp "$ROOT_DIR/cheerp-host/app.js" "$OUTPUT_DIR/app.js"
cp "$ROOT_DIR/cheerp-host/styles.css" "$OUTPUT_DIR/styles.css"
touch "$OUTPUT_DIR/.nojekyll"

cp "$RELEASE_DIR/bin/Simulator.jar" "$OUTPUT_DIR/groove-app/bin/Simulator.jar"
cp "$RELEASE_DIR"/lib/*.jar "$OUTPUT_DIR/groove-app/lib/"
python3 "$ROOT_DIR/cheerp-host/generate_sections.py" \
  "$SECTION_DIR" \
  "$OUTPUT_DIR/groove-app/sections"

{
  printf '{\n  "libJars": [\n'
  find "$OUTPUT_DIR/groove-app/lib" -maxdepth 1 -type f -name '*.jar' -printf '%f\n' \
    | sort \
    | awk '{ printf "%s    \"%s\"", (NR == 1 ? "" : ",\n"), $0 }'
  printf '\n  ]\n}\n'
} > "$OUTPUT_DIR/groove-app/classpath.json"

printf 'Prepared CheerpJ Pages artifact at %s\n' "$OUTPUT_DIR"
