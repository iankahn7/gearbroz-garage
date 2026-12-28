#!/bin/bash
# build one car's bay end to end: ship.sh m|b [rays] [ratio]
set -e; cd /home/claude/eng; c=$1; n=$([ $c = m ] && echo mustang || echo brz); python3 labels.py $c >/dev/null; python3 bake.py $c ${2:-96} | grep -v "^   \|^joined" ; node pack_bay.mjs out/$c-raw.glb out/$c-bay.glb ${3:-.42} .0006 | tail -1
D=/home/claude/gearbroz-garage/assets/bay; cp out/$c-bay.glb $D/$n.glb; cp out/$c-meta.json $D/$n.json; cp out/$c-labels.webp $D/$n-labels.webp; ls -la $D | awk '{print $5,$9}'
