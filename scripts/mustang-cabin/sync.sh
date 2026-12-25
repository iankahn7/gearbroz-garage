# artwork + metadata -> repo
D=/home/claude/gearbroz-garage/assets/cabin; mkdir -p $D; cd /home/claude/cabin
for f in leather_n perf_n perf_a plastic_n brush_n brush_r carpet_n carpet_a quilt_n quilt_a stitch grille_a dials ui; do cp tex/$f.webp $D/; done
cp cabin.json $D/cabin.json; du -sh $D
