#!/bin/bash
# one command: solids -> raw models + data -> packed files in the site
set -e; cd "$(dirname "$0")"; export PYTHONPATH=.; D=/home/claude/gearbroz-garage/assets/mechanic; mkdir -p $D
for c in ${@:-mustang brz}; do python3 export.py $c; node pack.mjs out/$c-raw.glb $D/$c.glb; node pack.mjs out/$c-raw.glb $D/$c-lite.glb .45 .006; node pack.mjs out/$c-car-raw.glb $D/$c-car.glb .8 .003; cp out/$c.json $D/$c.json; done; ls -la $D
