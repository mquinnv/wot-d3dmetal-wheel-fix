#!/bin/sh
# Builds dist/mquinnv.d3dmetal_wheel_fix_<version>.wotmod.
# The game runs Python 2.7 and loads only compiled .pyc files, so the source is
# compiled in a python:2.7 container (needs Docker).
set -eu
cd "$(dirname "$0")"

version=$(sed -n 's:.*<version>\(.*\)</version>.*:\1:p' meta.xml)
[ -n "$version" ] || { echo "no <version> in meta.xml" >&2; exit 1; }
name="mquinnv.d3dmetal_wheel_fix_${version}.wotmod"
mod_dir="res/scripts/client/gui/mods"

stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/$mod_dir"
cp meta.xml "$stage/"

docker run --rm -v "$PWD/src:/src:ro" -v "$stage/$mod_dir:/out" python:2.7-slim \
    python -c "import py_compile; py_compile.compile('/src/mod_d3dmetal_wheel_fix.py', cfile='/out/mod_d3dmetal_wheel_fix.pyc', dfile='scripts/client/gui/mods/mod_d3dmetal_wheel_fix.py', doraise=True)"

mkdir -p dist
rm -f "dist/$name"
# The game needs an uncompressed ("stored") zip with explicit directory entries.
(cd "$stage" && zip -0 -X -q -r "$OLDPWD/dist/$name" meta.xml res)
unzip -l "dist/$name"
echo "built dist/$name"
