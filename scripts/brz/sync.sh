cd /home/claude/brz; node pack_cab.mjs ${1:-.62} 2>&1 | grep -v Skipping | grep -E "^in|^out"; D=/home/claude/gearbroz-garage/assets/cabin-brz; python3 -c "import json,os;j=json.load(open('cabin.json'));j['views']=json.load(open('views.json')) if os.path.exists('views.json') else {};json.dump(j,open('$D/cabin.json','w'),separators=(',',':'))"
python3 - <<'P'
from PIL import Image
D='/home/claude/gearbroz-garage/assets/cabin-brz/'
Image.open('/tmp/brz_ui.png').save(D+'ui.webp',quality=88,method=4); Image.open('/tmp/suede_a.png').convert('RGB').save(D+'suede_a.webp',quality=82)
P
ls -la $D /home/claude/gearbroz-garage/assets/brz-cabin.glb
