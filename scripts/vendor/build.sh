#!/bin/sh
# Rebuilds assets/vendor: three.js r170 plus one file with the add-ons the garage uses.
# If a module starts using another three/addons file, add it to addons.js AND to the import map in garage.html.
set -e; here=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -d); cd "$t"; npm init -y >/dev/null; npm i three@0.170.0 esbuild >/dev/null; cp "$here/addons.js" .
cp node_modules/three/build/three.module.min.js "$here/../../assets/vendor/three-0.170.0.min.js"
npx esbuild addons.js --bundle --minify --format=esm --external:three --legal-comments=inline --outfile="$here/../../assets/vendor/three-addons-0.170.0.min.js"
