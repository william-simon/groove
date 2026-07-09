#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
MVN_BIN=${MVN:-}
MAVEN_REPO=${MAVEN_REPO:-"$ROOT_DIR/.m2/repository"}
CHEERPJ_JAVA_RELEASE=${CHEERPJ_JAVA_RELEASE:-17}

if [[ -z "$MVN_BIN" ]]; then
  if [[ -x "$ROOT_DIR/.mamba-groove/bin/mvn" ]]; then
    MVN_BIN="$ROOT_DIR/.mamba-groove/bin/mvn"
  else
    MVN_BIN=mvn
  fi
fi

VERSION=$(<"$ROOT_DIR/src/main/resources/nl/utwente/groove/resource/version/GROOVE_VERSION")

install_local_jar() {
  local pom_file=$1
  local jar_file=$2
  local sources_file=$3

  "$MVN_BIN" -B install:install-file \
    -Dmaven.repo.local="$MAVEN_REPO" \
    -DpomFile="$ROOT_DIR/$pom_file" \
    -Dfile="$ROOT_DIR/$jar_file" \
    -Dsources="$ROOT_DIR/$sources_file"
}

install_local_jar lib/pom/gnuprolog.pom lib/gnuprologjava-0.2.6.jar lib/src/gnuprologjava-0.2.6-src.zip
install_local_jar lib/pom/groove-gxl.pom lib/groove-gxl-3.0.jar lib/src/groove-gxl-3.0-sources.jar
install_local_jar lib/pom/ltl2buchi.pom lib/ltl2buchi-2010.12.jar lib/src/ltl2buchi-2010.12.zip
install_local_jar lib/pom/osxadapter.pom lib/osxadapter-2.0.jar lib/src/osxadapter-2.0-src.zip

"$MVN_BIN" -B -Dmaven.repo.local="$MAVEN_REPO" -Dmaven.javadoc.skip=true -Dmaven.compiler.release="$CHEERPJ_JAVA_RELEASE" -Drevision="$VERSION" -f "$ROOT_DIR/pom.xml" clean install
"$MVN_BIN" -B -Dmaven.repo.local="$MAVEN_REPO" -Dmaven.javadoc.skip=true -Drevision="$VERSION" -f "$ROOT_DIR/release/pom.xml" clean package

"$ROOT_DIR/cheerp-host/prepare-pages.sh" "$@"
