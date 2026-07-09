# CheerpJ GitHub Pages Host

This directory contains a static CheerpJ host for loading the GROOVE Simulator with
the browser tutorial sections under `tutorial/sections`.

## Build

From the repository root:

```sh
cheerp-host/build-pages.sh
```

The script installs the bundled local Maven jars, builds the GROOVE release with
Javadocs skipped, and writes the deployable static site to `cheerp-host/dist/`.
The browser artifact is compiled with `CHEERPJ_JAVA_RELEASE=17` by default
because CheerpJ 4.3 supports Java 8, 11, and 17 bytecode.

If a compatible release already exists under `release/target/groove-*`, prepare
only the static artifact with:

```sh
cheerp-host/prepare-pages.sh
```

To reuse a specific release directory:

```sh
RELEASE_DIR=release/target/groove-7_5_2 cheerp-host/prepare-pages.sh
```

## Serve Locally

```sh
cheerp-host/serve-pages.sh
```

Then open <http://localhost:8080/>.

CheerpJ requires HTTP byte-range requests for jar loading, so this uses the
included range-capable Python server rather than `python3 -m http.server`.

The host computes CheerpJ virtual paths from the current page URL, so the same
files work at `/` for local serving and under a GitHub Pages project path such as
`/groove/`.

Every section under `tutorial/sections` must contain one `SECTION.md` file and
one `.gps` grammar directory. The build packages each grammar as a zip, and
`groove-app/sections/manifest.json` drives the section menu. The browser entry
point loads grammars through GROOVE's URL/zip path because CheerpJ's `/app`
filesystem is suitable for jars but does not expose hosted directories as native
Java `File` directories.
